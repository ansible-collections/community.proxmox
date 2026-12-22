#
# Copyright (c) 2026, teslamania <nicolas.vial@protonmail.com>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later


from unittest.mock import Mock, call, patch

import pytest
from ansible_collections.community.internal_test_tools.tests.unit.plugins.modules.utils import (
    ModuleTestCase,
    set_module_args,
)

import ansible_collections.community.proxmox.plugins.module_utils.proxmox as proxmox_utils
from ansible_collections.community.proxmox.plugins.modules import (
    proxmox_ceph_pool,
)

proxmoxer = pytest.importorskip("proxmoxer")

RAW_NODES_GET = [
    {
        "status": "online",
        "ssl_fingerprint": "",
        "id": "node/srv-proxmox-02",
        "type": "node",
        "level": "",
        "disk": 9213120512,
        "maxdisk": 15517192192,
        "node": "srv-proxmox-02",
        "uptime": 87,
        "cpu": 0.0182131429977849,
        "mem": 1748975616,
        "maxcpu": 4,
        "maxmem": 2063151104,
    },
    {
        "level": "",
        "disk": 10775777280,
        "maxdisk": 15517192192,
        "status": "online",
        "ssl_fingerprint": "",
        "id": "node/srv-proxmox-01",
        "type": "node",
        "mem": 1741160448,
        "maxmem": 2063151104,
        "maxcpu": 4,
        "node": "srv-proxmox-01",
        "uptime": 96,
        "cpu": 0.0615460364352536,
    },
    {
        "maxcpu": 4,
        "maxmem": 2063151104,
        "mem": 1529425920,
        "node": "srv-proxmox-03",
        "cpu": 0.0157248157248157,
        "uptime": 87,
        "disk": 9196486656,
        "maxdisk": 15517192192,
        "level": "",
        "ssl_fingerprint": "",
        "type": "node",
        "id": "node/srv-proxmox-03",
        "status": "online",
    },
]

RAW_POOL = [
    {
        "pg_num": 128,
        "bytes_used": 0,
        "crush_rule": "0",
        "pool_name": "test",
        "min_size": 2,
        "pool": "20",
        "target_size_ratio": None,
        "application_metadata": {"rbd": {}},
        "pg_autoscale_mode": "warn",
        "size": 3,
        "autoscale_status": {
            "pg_num_target": 128,
            "raw_used": 0,
            "bulk": False,
            "effective_target_ratio": 0,
            "raw_used_rate": 3,
            "bias": 1,
            "pool_name": "test",
            "target_bytes": 0,
            "pg_num_final": 32,
            "pg_num_ideal": 0,
            "subtree_capacity": 51527024640,
            "pg_autoscale_mode": "warn",
            "would_adjust": False,
            "crush_root_id": -1,
            "capacity_ratio": 0,
            "actual_capacity_ratio": 0,
            "pool_id": 20,
            "target_ratio": 0,
            "actual_raw_used": 0,
            "logical_used": 0,
        },
        "type": "replicated",
        "percent_used": 0,
        "pg_num_final": 32,
        "crush_rule_name": "replicated_rule",
        "target_size": None,
        "pg_num_min": None,
    }
]

RAW_POOL_TEST = {
    "id": 20,
    "pgp_num": 128,
    "min_size": 2,
    "hashpspool": "1",
    "name": "test",
    "nodelete": "0",
    "fast_read": "0",
    "pg_num": 128,
    "crush_rule": "replicated_rule",
    "use_gmt_hitset": "1",
    "size": 3,
    "target_size": None,
    "pg_num_min": None,
    "nodeep-scrub": "0",
    "nopgchange": "0",
    "nosizechange": "0",
    "pg_autoscale_mode": "warn",
    "target_size_ratio": None,
    "write_fadvise_dontneed": "0",
    "noscrub": "0",
}

RAW_TASK = {"status": "stopped", "exitstatus": "OK"}


def exit_json(*args, **kwargs):
    """function to patch over exit_json;
    package return data into an exception"""
    if "changed" not in kwargs:
        kwargs["changed"] = False
    raise SystemExit(kwargs)


def fail_json(*args, **kwargs):
    """function to patch over fail_json;
    package return data into an exception"""
    kwargs["failed"] = True
    raise SystemExit(kwargs)


def build_arg(state, name, check=False, **extra):
    args = {
        "api_user": "root@pam",
        "api_password": "secret",
        "api_host": "192.168.1.21",
        "node": "srv-proxmox-01",
        "name": name,
        "state": state,
    }
    if check:
        args["_ansible_check_mode"] = True
    args.update(extra)
    return args


class TestProxmoxCephPool(ModuleTestCase):
    def setUp(self):
        super().setUp()
        proxmox_utils.HAS_PROXMOXER = True
        self.module = proxmox_ceph_pool

        self.fail_json_patcher = patch(
            "ansible.module_utils.basic.AnsibleModule.fail_json", new=Mock(side_effect=fail_json)
        )
        self.exit_json_patcher = patch("ansible.module_utils.basic.AnsibleModule.exit_json", new=exit_json)

        self.fail_json_mock = self.fail_json_patcher.start()
        self.exit_json_patcher.start()

        self.connect_mock = patch(
            "ansible_collections.community.proxmox.plugins.module_utils.proxmox.ProxmoxAnsible._connect",
        ).start()

        mock_obj = self.connect_mock.return_value
        self.mock_obj = mock_obj
        mock_obj.nodes.get.return_value = RAW_NODES_GET
        mock_obj.nodes.return_value.ceph.pool.get.return_value = RAW_POOL
        mock_obj.nodes.return_value.ceph.fs.get.return_value = []
        mock_obj.nodes.return_value.ceph.status.get.return_value = {
            "fsmap": {"id": 1, "by_rank": [{"filesystem_id": 1, "rank": 0, "status": "up:active"}]}
        }
        mock_obj.nodes.return_value.ceph.pool.return_value.status.get.return_value = RAW_POOL_TEST
        mock_obj.nodes.return_value.tasks.return_value.status.get.return_value = RAW_TASK

    def tearDown(self):
        self.connect_mock.stop()
        self.exit_json_patcher.stop()
        self.fail_json_patcher.stop()
        super().tearDown()

    def test_add_pool_check_mode(self):
        with set_module_args(build_arg("present", "test2", True)), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Ceph pool test2 would be added."

    def test_add_pool(self):
        with set_module_args(build_arg("present", "test2")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Ceph pool test2 added."

    def test_add_pool_idempotent(self):
        with set_module_args(build_arg("present", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "Ceph pool test already exists."

    def test_edit_pool_check_mode(self):
        args = build_arg("present", "test", True)
        args["pg_autoscale_mode"] = "off"
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Ceph pool test would be updated."

    def test_edit_pool(self):
        args = build_arg("present", "test")
        args["pg_autoscale_mode"] = "off"
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Ceph pool test updated."

    def test_del_pool_check_mode(self):
        args = build_arg("absent", "test", True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Ceph pool test would be deleted."
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_pool(self):
        args = build_arg("absent", "test")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Ceph pool test deleted."
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_pool_removes_its_storage(self):
        self.mock_obj.storage.get.return_value = {"type": "rbd", "pool": "test"}
        args = build_arg("absent", "test")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.storage.return_value.delete.assert_called_once_with()

    def test_del_pool_keeps_foreign_storage(self):
        self.mock_obj.storage.get.return_value = {"type": "rbd", "pool": "other"}
        args = build_arg("absent", "test")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_pool_not_present(self):
        args = build_arg("absent", "test2")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "Ceph pool test2 not present."
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_pool_not_present_removes_leftover_storage(self):
        self.mock_obj.storage.get.return_value = {"type": "rbd", "pool": "test2"}
        args = build_arg("absent", "test2")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Storage for Ceph pool test2 removed."
        self.mock_obj.storage.return_value.delete.assert_called_once_with()

    def test_del_pool_not_present_removes_leftover_storage_check_mode(self):
        self.mock_obj.storage.get.return_value = {"type": "rbd", "pool": "test2"}
        args = build_arg("absent", "test2", True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Storage for Ceph pool test2 would be removed."
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def storage_missing(self):
        self.mock_obj.storage.get.side_effect = Exception("storage 'test' does not exist")

    def test_add_cephfs(self):
        args = build_arg("present", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test added."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.post.assert_called_once_with(**{"add-storage": 0})

    def test_add_cephfs_with_pg_num(self):
        args = build_arg("present", "test", application="cephfs", pg_num=64)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.nodes.return_value.ceph.fs.return_value.post.assert_called_once_with(
            **{"add-storage": 0, "pg_num": 64}
        )

    def test_add_cephfs_check_mode(self):
        args = build_arg("present", "test", True, application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test would be added."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.post.assert_not_called()

    def test_add_cephfs_idempotent(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        args = build_arg("present", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "CephFS test already exists."

    def test_add_cephfs_with_storage(self):
        self.storage_missing()
        args = build_arg("present", "test", application="cephfs", add_storages=True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test added."
        self.mock_obj.storage.post.assert_called_once_with(
            storage="test", type="cephfs", **{"fs-name": "test"}, content="backup,iso,vztmpl"
        )

    def test_add_cephfs_with_existing_storage(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"storage": "test"}
        args = build_arg("present", "test", application="cephfs", add_storages=True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "CephFS test already exists."
        self.mock_obj.storage.post.assert_not_called()

    def test_add_cephfs_check_mode_reports_missing_storage(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.storage_missing()
        args = build_arg("present", "test", True, application="cephfs", add_storages=True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Storage for CephFS test added."
        self.mock_obj.storage.post.assert_not_called()

    def test_add_cephfs_waits_for_active_mds(self):
        self.mock_obj.nodes.return_value.ceph.status.get.side_effect = [
            {"fsmap": {"id": 1, "by_rank": [{"filesystem_id": 1, "rank": 0, "status": "up:replay"}]}},
            {"fsmap": {"id": 1, "by_rank": [{"filesystem_id": 1, "rank": 0, "status": "up:active"}]}},
        ]
        self.mock_obj.storage.get.return_value = None
        args = build_arg("present", "test", application="cephfs", add_storages=True, api_timeout=10)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.storage.post.assert_called_once()

    def test_add_cephfs_mds_wait_timeout(self):
        self.mock_obj.storage.get.return_value = None
        self.mock_obj.nodes.return_value.ceph.status.get.return_value = {
            "fsmap": {"id": 1, "by_rank": [{"filesystem_id": 1, "rank": 0, "status": "up:replay"}]}
        }
        args = build_arg("present", "test", application="cephfs", add_storages=True, api_timeout=1)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert result["msg"] == "CephFS test did not get an active MDS within 1 seconds."
        self.mock_obj.storage.post.assert_not_called()

    def test_add_cephfs_storage_polls_after_error(self):
        self.mock_obj.storage.get.side_effect = [None, None, {"type": "cephfs", "fs-name": "test"}]
        self.mock_obj.storage.post.side_effect = Exception("create storage failed: unable to activate storage 'test'")
        args = build_arg("present", "test", application="cephfs", add_storages=True, api_timeout=10)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert self.mock_obj.storage.post.call_count == 1

    def test_add_cephfs_storage_poll_timeout(self):
        self.mock_obj.storage.get.return_value = None
        self.mock_obj.storage.post.side_effect = Exception("create storage failed: unable to activate storage 'test'")
        args = build_arg("present", "test", application="cephfs", add_storages=True, api_timeout=1)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert result["msg"].startswith("Failed to add storage 'test': ")
        assert self.mock_obj.storage.post.call_count == 1

    def test_add_cephfs_storage_failure(self):
        self.mock_obj.storage.get.side_effect = Exception("storage 'test' does not exist")
        self.mock_obj.storage.post.side_effect = Exception("storage already defined")
        args = build_arg("present", "test", application="cephfs", add_storages=True, api_timeout=1)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert result["msg"] == "Failed to add storage 'test': storage already defined"

    def test_add_pool_with_missing_storage(self):
        self.storage_missing()
        args = build_arg("present", "test", add_storages=True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Storage for Ceph pool test added."
        self.mock_obj.storage.post.assert_called_once_with(
            storage="test", type="rbd", pool="test", krbd=0, content="images,rootdir"
        )

    def test_add_pool_with_existing_storage(self):
        self.mock_obj.storage.get.return_value = {"storage": "test"}
        args = build_arg("present", "test", add_storages=True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "Ceph pool test already exists."
        self.mock_obj.storage.post.assert_not_called()

    def test_add_pool_check_mode_does_not_add_storage(self):
        self.storage_missing()
        args = build_arg("present", "test", True, add_storages=True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Storage for Ceph pool test added."
        self.mock_obj.storage.post.assert_not_called()

    def test_add_pool_rgw_has_no_storage(self):
        args = build_arg("present", "test2", application="rgw", add_storages=True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Ceph pool test2 added."
        self.mock_obj.storage.post.assert_not_called()

    def test_del_cephfs(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        args = build_arg("absent", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test deleted."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.delete.assert_called_once_with(**{"remove-pools": 1})
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_cephfs_removes_its_storage(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        args = build_arg("absent", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.storage.return_value.delete.assert_called_once_with()

    def test_del_cephfs_keeps_foreign_storage(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "other"}
        args = build_arg("absent", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_cephfs_storage_removal_failure(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        self.mock_obj.storage.return_value.delete.side_effect = Exception("storage is in use")
        args = build_arg("absent", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert result["msg"] == "Failed to remove storage 'test': storage is in use"

    def test_del_cephfs_active_mds(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.nodes.return_value.tasks.return_value.status.get.return_value = {
            "status": "stopped",
            "exitstatus": (
                "error with 'fs rm': mon_cmd failed - all MDS daemons must be inactive/failed "
                "before removing filesystem. See `ceph fs fail`."
            ),
        }
        args = build_arg("absent", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert "ceph fs fail test" in result["msg"]
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_cephfs_check_mode(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        args = build_arg("absent", "test", True, application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test would be deleted."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.delete.assert_not_called()
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_cephfs_not_present(self):
        args = build_arg("absent", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "CephFS test not present."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.delete.assert_not_called()
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_cephfs_not_present_removes_leftovers(self):
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        self.mock_obj.nodes.return_value.ceph.pool.get.return_value = [
            {"pool_name": "test_data", "application_metadata": {"cephfs": {}}},
            {"pool_name": "test_metadata", "application_metadata": {"cephfs": {}}},
        ]
        args = build_arg("absent", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Leftovers of CephFS test removed."
        self.mock_obj.storage.return_value.delete.assert_called_once_with()
        self.mock_obj.nodes.return_value.ceph.pool.assert_has_calls(
            [call("test_data"), call("test_metadata")], any_order=True
        )
        assert self.mock_obj.nodes.return_value.ceph.pool.return_value.delete.call_count == 2  # noqa: PLR2004

    def test_del_cephfs_not_present_keeps_foreign_pools(self):
        self.mock_obj.nodes.return_value.ceph.pool.get.return_value = [
            {"pool_name": "test_data", "application_metadata": {"rbd": {}}},
        ]
        args = build_arg("absent", "test", application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "CephFS test not present."
        self.mock_obj.nodes.return_value.ceph.pool.return_value.delete.assert_not_called()

    def test_del_cephfs_not_present_check_mode_reports_leftovers(self):
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        self.mock_obj.nodes.return_value.ceph.pool.get.return_value = [
            {"pool_name": "test_metadata", "application_metadata": {"cephfs": {}}},
        ]
        args = build_arg("absent", "test", True, application="cephfs")
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_pool.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Leftovers of CephFS test would be removed."
        self.mock_obj.storage.return_value.delete.assert_not_called()
        self.mock_obj.nodes.return_value.ceph.pool.return_value.delete.assert_not_called()
