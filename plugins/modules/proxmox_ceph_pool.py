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
          - Add a storage entry backed by the pool (type C(rbd)).
          - The module creates the entry itself, so a missing entry is also
            added to an existing pool. Creating the entry can fail while
            Proxmox VE activates it; the module polls for the entry until
            I(api_timeout) is exhausted and succeeds as soon as it appears.
        required: false
        type: bool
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
          - Indicate whether the Ceph pool should be present (created if
            missing) or absent (deleted if it exists).
          - C(state=absent) also removes a storage entry named I(name) that
            references the pool, including leftovers of an earlier deletion.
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
            if v != current.get(k):
                return False
        return True

    def check_pool(self, node, name):
        pools = self.proxmox_api.nodes(node).ceph.pool.get()
        return any(pool["pool_name"] == name for pool in pools)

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

    def ensure_storage(self, name):
        """Create the RBD storage entry PVE itself would add for the pool."""
        if self.check_storage(name):
            return False
        if self.module.check_mode:
            return True
        # same values as $add_storage in PVE/API2/Ceph/Pool.pm
        params = {"type": "rbd", "pool": name, "krbd": 0, "content": "images,rootdir"}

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
        """Remove the storage entry named after the Ceph pool, if it is ours."""
        if not self.get_managed_storage(name, storage_type, match):
            return False
        try:
            self.proxmox_api.storage(name).delete()
        except Exception as e:
            self.module.fail_json(msg=f"Failed to remove storage '{name}': {e}")
        return True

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

    def add_pool(self):
        node = self.params["node"]
        name = self.params["name"]
        add_storages = self.params.get("add_storages")
        self.get_node(node, strict=True)

        pool_params = self.get_params()
        # PVE's pool API only adds a storage for a new pool, the entry is
        # handled below instead.
        pool_params.pop("add_storages", None)

        if self.check_pool(node, name):
            pool_current = self.get_pool(node, name)
            if self.is_equal(pool_params, pool_current):
                changed = False
                msg = f"Ceph pool {name} already exists."
                if add_storages and self.ensure_storage(name):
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
            self.ensure_storage(name)
        self.module.exit_json(changed=changed, msg=msg)

    def del_pool(self):
        node = self.params["node"]
        name = self.params["name"]
        self.get_node(node)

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
