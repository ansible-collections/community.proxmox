#!/usr/bin/python
#
# Copyright (c) 2026, Jeffrey van Pelt (@Thulium-Drake) <jeff@vanpelt.one>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later


DOCUMENTATION = r"""
module: proxmox_ceph_fs
version_added: 2.2.0
short_description: Manage CephFS.
description:
  - Create or delete a Ceph filesystem of a ceph cluster.
author: Jeffrey van Pelt (@Thulium-Drake)
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none

options:
    add_storages:
        description:
          - Add a storage entry backed by the CephFS (type C(cephfs)).
          - Before creating the entry, the module waits until the filesystem
            has an active MDS and all placement groups are active, otherwise
            Proxmox VE cannot mount it. If Proxmox VE fails to activate the
            entry, the module retries until I(api_timeout) is exhausted.
        required: false
        type: bool
    name:
        description:
          - The name of the CephFS. It must be unique.
          - Proxmox VE names the backing pools C(<name>_data) and
            C(<name>_metadata).
        required: true
        type: str
    node:
        description: The cluster node name.
        required: true
        type: str
    pg_num:
        description:
          - Number of placement groups for the backing data pool.
          - The metadata pool uses a quarter of this value.
        required: false
        type: int
    state:
        description:
          - Indicate whether the CephFS should be present (created if missing)
            or absent (deleted if it exists).
          - C(state=absent) also removes a storage entry named I(name) that
            references the filesystem and the C(<name>_data) and
            C(<name>_metadata) backing pools, including leftovers of an
            earlier deletion.
          - Deleting a CephFS requires all of its MDS daemons to be stopped or
            the filesystem to be marked as failed. If Proxmox VE refuses the
            deletion with an active-MDS error, stop the MDS daemons or run
            C(ceph fs fail <name>) first.
          - Unmount an active CephFS storage before deleting it; Proxmox VE
            keeps the mount when the storage entry is removed.
        required: true
        choices: ['present', 'absent']
        type: str
    timeout:
        description: Timeout for operations.
        default: 5
        required: false
        type: int

extends_documentation_fragment:
  - community.proxmox.proxmox.actiongroup_proxmox
  - community.proxmox.proxmox.documentation
  - community.proxmox.attributes
  - community.proxmox.attributes.info_module
"""


EXAMPLES = r"""
- name: Add a ceph filesystem
  community.proxmox.proxmox_ceph_fs:
    api_host: proxmox
    api_user: root@pam
    api_password: secret
    node: proxmox
    name: cephfs
    state: present

- name: Add a ceph filesystem and storage
  community.proxmox.proxmox_ceph_fs:
    api_host: proxmox
    api_user: root@pam
    api_password: secret
    node: proxmox
    name: cephfs
    state: present
    add_storages: true

- name: Delete a ceph filesystem
  community.proxmox.proxmox_ceph_fs:
    api_host: proxmox
    api_user: root@pam
    api_password: secret
    node: proxmox
    name: cephfs
    state: absent
"""

RETURN = r"""
msg:
    description: The output message that the module generates.
    type: str
    returned: always
"""

from time import monotonic, sleep

from ansible.module_utils.common.text.converters import to_native

from ansible_collections.community.proxmox.plugins.module_utils.proxmox import (
    ProxmoxAnsible,
    create_proxmox_module,
    is_not_found_error,
)

STORAGE_RETRY_INTERVAL = 5


def module_args():
    return dict(
        add_storages=dict(type="bool"),
        name=dict(type="str", required=True),
        node=dict(type="str", required=True),
        pg_num=dict(type="int"),
        timeout=dict(type="int", default=5),
        state=dict(choices=["present", "absent"], required=True),
    )


class ProxmoxCephFSAnsible(ProxmoxAnsible):
    def __init__(self, module):
        super().__init__(module)
        self.params = module.params

    def check_fs(self, node, name):
        fss = self.proxmox_api.nodes(node).ceph.fs.get()
        return any(fs["name"] == name for fs in fss)

    def get_storage(self, name):
        try:
            return self.proxmox_api.storage.get(name)
        except Exception as e:
            if is_not_found_error(e):
                return None
            raise

    def get_managed_storage(self, name, storage_type, match):
        """Return the storage entry the module creates, or None."""
        storage = self.get_storage(name)
        if storage and storage.get("type") == storage_type and storage.get(match) == name:
            return storage
        return None

    def check_storage(self, name):
        return self.get_storage(name) is not None

    @staticmethod
    def fs_has_active_mds(status, name):
        """Check the output of the Ceph status command for an active MDS."""
        fsmap = (status or {}).get("fsmap") or {}
        active_ids = {
            rank.get("filesystem_id", rank.get("fscid"))
            for rank in (fsmap.get("by_rank") or [])
            if rank.get("rank", -1) >= 0 and str(rank.get("status", rank.get("state", ""))).startswith("up:active")
        }
        if not active_ids:
            return False
        # Some Ceph versions include the filesystems with their name; the
        # status command only emits the id of each filesystem, so use that.
        filesystems = fsmap.get("filesystems") or []
        if filesystems:
            fs_ids = {
                fs.get("id", fs.get("fscid")) for fs in filesystems if (fs.get("mdsmap") or {}).get("fs_name") == name
            }
            return bool(active_ids & fs_ids)
        return fsmap.get("id") in active_ids

    @staticmethod
    def fs_is_ready(status, name):
        """Check that the CephFS has an active MDS and all PGs are active."""
        if not ProxmoxCephFSAnsible.fs_has_active_mds(status, name):
            return False
        pgmap = (status or {}).get("pgmap") or {}
        pgs_by_state = pgmap.get("pgs_by_state")
        if pgs_by_state is not None:
            return all(not pg.get("count") or str(pg.get("state_name", "")).startswith("active") for pg in pgs_by_state)
        num_pgs = pgmap.get("num_pgs")
        num_active = pgmap.get("num_pg_active")
        if num_pgs is None or num_active is None:
            return True
        return num_active >= num_pgs

    def wait_for_fs(self, node, name):
        """Wait until the CephFS is ready to be mounted."""
        deadline = monotonic() + max(self.module.params["api_timeout"], 1)
        while not self.fs_is_ready(self.proxmox_api.nodes(node).ceph.status.get(), name):
            if monotonic() >= deadline:
                self.module.fail_json(
                    msg=f"CephFS {name} did not become ready within {self.module.params['api_timeout']} seconds."
                )
            sleep(1)

    def ensure_storage(self, node, name):
        """Create the CephFS storage entry PVE itself would add."""
        if self.check_storage(name):
            return False
        if self.module.check_mode:
            return True
        # same values as the CephFS storage in PVE/API2/Ceph/FS.pm
        params = {"type": "cephfs", "fs-name": name, "content": "backup,iso,vztmpl"}

        # PVE mounts the filesystem when creating the storage entry. Wait for
        # an active MDS, otherwise the activation fails.
        self.wait_for_fs(node, name)

        # PVE removes the entry again when it cannot activate it, so poll for
        # the entry and retry the creation until api_timeout is exhausted.
        deadline = monotonic() + max(self.module.params["api_timeout"], 1)
        last_error = None
        while True:
            if self.check_storage(name):
                return True
            try:
                self.proxmox_api.storage.post(storage=name, **params)
                return True
            except Exception as e:
                last_error = e
                if self.check_storage(name):
                    return True
            if monotonic() >= deadline:
                self.module.fail_json(
                    msg=(
                        f"Failed to add storage '{name}': {last_error}. "
                        f"If the mount is stale, unmount /mnt/pve/{name} and re-run."
                    )
                )
            sleep(min(STORAGE_RETRY_INTERVAL, max(deadline - monotonic(), 0)))

    def remove_storage(self, name):
        """Remove the storage entry named after the CephFS, if it is ours."""
        if not self.get_managed_storage(name, "cephfs", "fs-name"):
            return False
        try:
            self.proxmox_api.storage(name).delete()
        except Exception as e:
            self.module.fail_json(msg=f"Failed to remove storage '{name}': {e}")
        return True

    def is_cephfs_pool(self, node, name):
        pool = self.get_pool(node, name)
        return "cephfs" in (pool.get("application_metadata") or {})

    def delete_pool(self, node, name):
        current_task_id = self.proxmox_api.nodes(node).ceph.pool(name).delete()
        task_success, fail_reason = self.api_task_complete(node, current_task_id, self.module.params["timeout"])
        if not task_success:
            self.module.fail_json(msg=f"Error occurred on task execution: {fail_reason}")

    def get_pool(self, node, name):
        pools = self.proxmox_api.nodes(node).ceph.pool.get()
        for pool in pools:
            if pool.get("pool_name") == name:
                return pool
        return {}

    def add_fs(self, node, name, add_storages):
        self.get_node(node, strict=True)

        if self.check_fs(node, name):
            changed = self.ensure_storage(node, name) if add_storages else False
            msg = f"CephFS {name} already exists."
            if changed:
                msg = f"Storage for CephFS {name} added."
            self.module.exit_json(changed=changed, msg=msg)

        if self.module.check_mode:
            self.module.exit_json(changed=True, msg=f"CephFS {name} would be added.")

        fs_params = {"add-storage": 0}
        if self.params.get("pg_num") is not None:
            fs_params["pg_num"] = self.params["pg_num"]
        current_task_id = self.proxmox_api.nodes(node).ceph.fs(name).post(**fs_params)
        task_success, fail_reason = self.api_task_complete(node, current_task_id, self.module.params["timeout"])
        if not task_success:
            self.module.fail_json(msg=f"Error occurred on task execution: {fail_reason}")

        if add_storages:
            self.ensure_storage(node, name)
        self.module.exit_json(changed=True, msg=f"CephFS {name} added.")

    def del_fs(self, node, name):
        self.get_node(node)

        if not self.check_fs(node, name):
            # Clean up leftovers of an earlier deletion: the module's storage
            # entry and the backing pools marked with the CephFS application.
            orphan_pools = [
                pool_name for pool_name in (f"{name}_data", f"{name}_metadata") if self.is_cephfs_pool(node, pool_name)
            ]
            if not self.get_managed_storage(name, "cephfs", "fs-name") and not orphan_pools:
                self.module.exit_json(changed=False, msg=f"CephFS {name} not present.")
            if self.module.check_mode:
                self.module.exit_json(changed=True, msg=f"Leftovers of CephFS {name} would be removed.")
            self.remove_storage(name)
            for pool_name in orphan_pools:
                self.delete_pool(node, pool_name)
            self.module.exit_json(changed=True, msg=f"Leftovers of CephFS {name} removed.")
        if self.module.check_mode:
            self.module.exit_json(changed=True, msg=f"CephFS {name} would be deleted.")

        current_task_id = self.proxmox_api.nodes(node).ceph.fs(name).delete(**{"remove-pools": 1})
        task_success, fail_reason = self.api_task_complete(node, current_task_id, self.module.params["timeout"])
        if not task_success:
            if "mds daemons must be inactive" in (fail_reason or "").lower():
                self.module.fail_json(
                    msg=(
                        f"CephFS {name} still has active MDS daemons. Stop its MDS daemons "
                        f"(pveceph stop --service mds.<id>, standbys first) or run `ceph fs fail {name}`, "
                        "then re-run; the storage entry and backing pools were not removed."
                    )
                )
            self.module.fail_json(msg=f"Error occurred on task execution: {fail_reason}")

        # Remove the storage entry the module creates for the filesystem. Other
        # cephfs entries may point at the same filesystem and are left alone.
        self.remove_storage(name)
        self.module.exit_json(changed=True, msg=f"CephFS {name} deleted.")


def main():
    module = create_proxmox_module(module_args())
    proxmox = ProxmoxCephFSAnsible(module)
    node = module.params["node"]
    name = module.params["name"]
    state = module.params["state"]

    if state == "present":
        try:
            proxmox.add_fs(node, name, module.params.get("add_storages"))
        except Exception as e:
            module.fail_json(msg=f"Adding CephFS failed with exception: {to_native(e)}")

    elif state == "absent":
        try:
            proxmox.del_fs(node, name)
        except Exception as e:
            module.fail_json(msg=f"Deleting CephFS failed with exception: {to_native(e)}")


if __name__ == "__main__":
    main()
