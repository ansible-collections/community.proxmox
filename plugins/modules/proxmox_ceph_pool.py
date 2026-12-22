#!/usr/bin/python
#
# Copyright (c) 2026, (@teslamania) <nicolas.vial@protonmail.com>
# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later


DOCUMENTATION = r"""
module: proxmox_ceph_pool
version_added: 2.0.0
short_description: Manage Ceph Pool.
description:
  - Add, edit or delete pool of a ceph cluster.
author: Vial Nicolas (@teslamania)
attributes:
  check_mode:
    support: full
  diff_mode:
    support: none

options:
    add_storages:
        description:
          - Add a storage entry backed by the pool (type C(rbd)) or by the
            CephFS (type C(cephfs)).
          - PVE's own pool API can only add an RBD storage, so the module
            creates the entry itself and picks the type from I(application).
          - Creating a CephFS entry waits for the filesystem to get an active
            MDS, otherwise Proxmox VE cannot mount it. Creating the entry can
            also fail while Proxmox VE activates it, so the module polls for
            the entry until I(api_timeout) is exhausted and succeeds as soon
            as it appears.
        required: false
        type: bool
    application:
        description:
          - The Ceph pool application type.
          - With V(cephfs) the task creates a CephFS named I(name) instead of a
            pool. PVE names its backing pools C(<name>_data) and
            C(<name>_metadata), and refuses to create the filesystem while
            either of those pools already exists.
        required: false
        type: str
        choices: ["rbd", "cephfs", "rgw"]
        default: rbd
    crush_rule:
        description: The rule to use for mapping object placement in the cluster.
        required: false
        type: str
    min_size:
        description: Minimum number of replicas per object.
        required: false
        type: int
    name:
        description: The name of the pool. It must be unique.
        required: true
        type: str
    node:
        description: The cluster node name.
        required: true
        type: str
    pg_autoscale_mode:
        description: The automatic placement groups scaling mode of the pool.
        required: false
        type: str
        choices: ["on", "off", "warn"]
    pg_num:
        description: Number of placement groups.
        required: false
        type: int
    pg_num_min:
        description: Minimal number of placement groups.
        required: false
        type: int
    state:
        description:
          - Indicate whether the Ceph pool or CephFS should be present (created
            if missing) or absent (deleted if it exists).
          - C(state=absent) also removes a storage entry named I(name) that
            references the pool or filesystem, and for a CephFS the
            C(<name>_data) and C(<name>_metadata) backing pools. If the pool or
            filesystem is already gone, these leftovers are still removed,
            where a backing pool is only touched if it carries the CephFS
            application.
          - Deleting a CephFS requires all of its MDS daemons to be stopped or
            the filesystem to be marked as failed. If Proxmox VE refuses the
            deletion with an active-MDS error, stop the MDS daemons or run
            C(ceph fs fail <name>) first.
        required: true
        choices: ['present', 'absent']
        type: str
    size:
        description: Number of replicas per object.
        required: false
        type: int
    timeout:
        description: Timeout for operations.
        default: 5
        required: false
        type: int
    target_size:
        description: The estimated target size of the pool for the placement groups autoscaler.
        required: false
        type: str
    target_size_ratio:
        description: The estimated target ratio of the pool for the placement groups autoscaler.
        required: false
        type: float

extends_documentation_fragment:
  - community.proxmox.proxmox.actiongroup_proxmox
  - community.proxmox.proxmox.documentation
  - community.proxmox.attributes
  - community.proxmox.attributes.info_module
"""


EXAMPLES = r"""
- name: Add a ceph pool
  community.proxmox.proxmox_ceph_pool:
    api_host: proxmox
    api_user: root@pam
    api_password: secret
    node: proxmox
    name: ceph-pool
    application: rbd
    state: present

- name: Add a ceph pool and storage
  community.proxmox.proxmox_ceph_pool:
    api_host: proxmox
    api_user: root@pam
    api_password: secret
    node: proxmox
    name: ceph-pool
    state: present
    add_storages: true

- name: Delete a ceph pool
  community.proxmox.proxmox_ceph_pool:
    api_host: proxmox
    api_user: root@pam
    api_password: secret
    node: proxmox
    name: ceph-pool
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
    ansible_to_proxmox_bool,
    create_proxmox_module,
    is_not_found_error,
)


def module_args():
    return dict(
        add_storages=dict(type="bool"),
        application=dict(type="str", choices=["rbd", "cephfs", "rgw"], default="rbd"),
        crush_rule=dict(type="str"),
        min_size=dict(type="int"),
        name=dict(type="str", required=True),
        node=dict(type="str", required=True),
        pg_autoscale_mode=dict(type="str", choices=["on", "off", "warn"]),
        pg_num=dict(type="int"),
        pg_num_min=dict(type="int"),
        size=dict(type="int"),
        timeout=dict(type="int", default=5),
        target_size=dict(type="str"),
        target_size_ratio=dict(type="float"),
        state=dict(choices=["present", "absent"], required=True),
    )


class ProxmoxCephPoolAnsible(ProxmoxAnsible):
    def __init__(self, module):
        super().__init__(module)
        self.params = module.params

    def get_params(self):
        params_list = [
            "add_storages",
            "application",
            "crush_rule",
            "node",
            "name",
            "min_size",
            "pg_autoscale_mode",
            "pg_num",
            "pg_num_min",
            "size",
            "target_size",
            "target_size_ratio",
        ]
        params = {
            k: ansible_to_proxmox_bool(v) if isinstance(v, bool) else v
            for k, v in self.params.items()
            if v is not None and k in params_list
        }
        return params

    def is_equal(self, params, current):
        for k, v in params.items():
            if k in ("add_storages", "node", "name"):
                continue
            if k == "application":
                app_metadata = current.get("application_metadata") or {}
                if v not in app_metadata:
                    return False
                continue
            if v != current.get(k):
                return False
        return True

    def check_pool(self, node, name):
        pools = self.proxmox_api.nodes(node).ceph.pool.get()
        return any(pool["pool_name"] == name for pool in pools)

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

    def wait_for_fs(self, node, name):
        """Wait until the CephFS has an active MDS, required to mount it."""
        deadline = monotonic() + max(self.module.params["api_timeout"], 1)
        while not self.fs_has_active_mds(self.proxmox_api.nodes(node).ceph.status.get(), name):
            if monotonic() >= deadline:
                self.module.fail_json(
                    msg=f"CephFS {name} did not get an active MDS within {self.module.params['api_timeout']} seconds."
                )
            sleep(1)

    def ensure_storage(self, node, name, application):
        """Create the storage entry PVE itself would add for this pool."""
        if application not in ("rbd", "cephfs"):
            return False  # there is no storage type for the rgw application
        if self.check_storage(name):
            return False
        if self.module.check_mode:
            return True
        if application == "rbd":
            # same values as $add_storage in PVE/API2/Ceph/Pool.pm
            params = {"type": "rbd", "pool": name, "krbd": 0, "content": "images,rootdir"}
        else:
            # same values as the CephFS storage in PVE/API2/Ceph/FS.pm
            params = {"type": "cephfs", "fs-name": name, "content": "backup,iso,vztmpl"}
        if application == "cephfs":
            # PVE mounts the filesystem when creating the storage entry. Wait
            # for an active MDS, otherwise the activation fails.
            self.wait_for_fs(node, name)

        # PVE can take a while to activate the new entry, so POST once and poll
        # for the entry.
        last_error = None
        try:
            self.proxmox_api.storage.post(storage=name, **params)
        except Exception as e:
            last_error = e
        else:
            return True

        deadline = monotonic() + max(self.module.params["api_timeout"], 1)
        while not self.check_storage(name):
            if monotonic() >= deadline:
                self.module.fail_json(msg=f"Failed to add storage '{name}': {last_error}")
            sleep(1)
        return True

    def remove_storage(self, name, storage_type, match):
        """Remove the storage entry named after the Ceph resource, if it is ours."""
        if not self.get_managed_storage(name, storage_type, match):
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
                # Normalize keys so is_equal matches seamlessly
                pool["name"] = pool.get("pool_name")
                if "crush_rule_name" in pool:
                    pool["crush_rule"] = pool["crush_rule_name"]
                return pool
        return {}

    def add_fs(self, node, name, add_storages):
        if self.check_fs(node, name):
            changed = self.ensure_storage(node, name, "cephfs") if add_storages else False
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
            self.ensure_storage(node, name, "cephfs")
        self.module.exit_json(changed=True, msg=f"CephFS {name} added.")

    def add_pool(self):
        node = self.params["node"]
        name = self.params["name"]
        application = self.params["application"]
        add_storages = self.params.get("add_storages")
        self.get_node(node, strict=True)

        # A CephFS cannot be created while <name>_data or <name>_metadata
        # exists, so a cephfs entry must not be created as a plain pool first;
        # PVE's CephFS endpoint creates both backing pools itself.
        if application == "cephfs":
            self.add_fs(node, name, add_storages)
            return

        pool_params = self.get_params()
        # PVE can only add an RBD storage here, and only for newly created
        # pools; the storage entry is handled below instead.
        pool_params.pop("add_storages", None)

        if self.check_pool(node, name):
            pool_current = self.get_pool(node, name)
            if self.is_equal(pool_params, pool_current):
                changed = False
                msg = f"Ceph pool {name} already exists."
                if add_storages and self.ensure_storage(node, name, application):
                    changed = True
                    msg = f"Storage for Ceph pool {name} added."
                self.module.exit_json(changed=changed, msg=msg)
            else:
                if self.module.check_mode:
                    self.module.exit_json(changed=True, msg=f"Ceph pool {name} would be updated.")
                current_task_id = self.proxmox_api.nodes(node).ceph.pool(name).put(**pool_params)
                task_success, fail_reason = self.api_task_complete(node, current_task_id, self.module.params["timeout"])
                if not task_success:
                    self.module.fail_json(msg=f"Error occurred on task execution: {fail_reason}")
                changed = True
                msg = f"Ceph pool {name} updated."
        elif self.module.check_mode:
            self.module.exit_json(changed=True, msg=f"Ceph pool {name} would be added.")
        else:
            current_task_id = self.proxmox_api.nodes(node).ceph.pool.create(**pool_params)
            task_success, fail_reason = self.api_task_complete(node, current_task_id, self.module.params["timeout"])
            if not task_success:
                self.module.fail_json(msg=f"Error occurred on task execution: {fail_reason}")
            changed = True
            msg = f"Ceph pool {name} added."

        if add_storages:
            self.ensure_storage(node, name, application)
        self.module.exit_json(changed=changed, msg=msg)

    def del_fs(self, node, name):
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
            self.remove_storage(name, "cephfs", "fs-name")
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
        self.remove_storage(name, "cephfs", "fs-name")
        self.module.exit_json(changed=True, msg=f"CephFS {name} deleted.")

    def del_pool(self):
        node = self.params["node"]
        name = self.params["name"]
        self.get_node(node)

        if self.params["application"] == "cephfs":
            self.del_fs(node, name)
            return

        if self.check_pool(node, name):
            if self.module.check_mode:
                self.module.exit_json(changed=True, msg=f"Ceph pool {name} would be deleted.")
            current_task_id = self.proxmox_api.nodes(node).ceph.pool(name).delete()
            task_success, fail_reason = self.api_task_complete(node, current_task_id, self.module.params["timeout"])
            if not task_success:
                self.module.fail_json(msg=f"Error occurred on task execution: {fail_reason}")
            # Remove the storage entry the module creates for the pool. Other
            # rbd entries may point at the same pool and are left alone.
            self.remove_storage(name, "rbd", "pool")
            self.module.exit_json(changed=True, msg=f"Ceph pool {name} deleted.")
        else:
            if self.get_managed_storage(name, "rbd", "pool"):
                if self.module.check_mode:
                    self.module.exit_json(changed=True, msg=f"Storage for Ceph pool {name} would be removed.")
                self.remove_storage(name, "rbd", "pool")
                self.module.exit_json(changed=True, msg=f"Storage for Ceph pool {name} removed.")
            self.module.exit_json(changed=False, msg=f"Ceph pool {name} not present.")


def main():
    module = create_proxmox_module(module_args())
    proxmox = ProxmoxCephPoolAnsible(module)
    state = module.params["state"]

    if state == "present":
        try:
            proxmox.add_pool()
        except Exception as e:
            module.fail_json(msg=f"Adding ceph pool failed with exception: {to_native(e)}")

    elif state == "absent":
        try:
            proxmox.del_pool()
        except Exception as e:
            module.fail_json(msg=f"Deleting ceph pool failed with exception: {to_native(e)}")


if __name__ == "__main__":
    main()
