#
# Copyright (c) 2026, Jeffrey van Pelt (@Thulium-Drake) <jeff@vanpelt.one>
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
    proxmox_ceph_fs,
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

RAW_TASK = {"status": "stopped", "exitstatus": "OK"}

PGMAP_ACTIVE = {"num_pgs": 97, "pgs_by_state": [{"state_name": "active+clean", "count": 97}]}
PGMAP_PENDING = {
    "num_pgs": 98,
    "pgs_by_state": [{"state_name": "active+clean", "count": 97}, {"state_name": "creating", "count": 1}],
}
FSMAP_ACTIVE = {
    "fsmap": {"id": 13, "by_rank": [{"filesystem_id": 13, "rank": 0, "status": "up:active"}]},
    "pgmap": PGMAP_ACTIVE,
}
FSMAP_REPLAY = {
    "fsmap": {"id": 13, "by_rank": [{"filesystem_id": 13, "rank": 0, "status": "up:replay"}]},
    "pgmap": PGMAP_ACTIVE,
}
FSMAP_PG_PENDING = {
    "fsmap": {"id": 13, "by_rank": [{"filesystem_id": 13, "rank": 0, "status": "up:active"}]},
    "pgmap": PGMAP_PENDING,
}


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


class TestProxmoxCephFS(ModuleTestCase):
    def setUp(self):
        super().setUp()
        proxmox_utils.HAS_PROXMOXER = True
        self.module = proxmox_ceph_fs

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
        mock_obj.nodes.return_value.ceph.fs.get.return_value = []
        mock_obj.nodes.return_value.ceph.status.get.return_value = FSMAP_ACTIVE
        mock_obj.nodes.return_value.ceph.pool.get.return_value = []
        mock_obj.nodes.return_value.tasks.return_value.status.get.return_value = RAW_TASK

    def tearDown(self):
        self.connect_mock.stop()
        self.exit_json_patcher.stop()
        self.fail_json_patcher.stop()
        super().tearDown()

    def test_add_fs(self):
        with set_module_args(build_arg("present", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test added."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.post.assert_called_once_with(**{"add-storage": 0})

    def test_add_fs_with_pg_num(self):
        with set_module_args(build_arg("present", "test", pg_num=64)), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.nodes.return_value.ceph.fs.return_value.post.assert_called_once_with(
            **{"add-storage": 0, "pg_num": 64}
        )

    def test_add_fs_check_mode(self):
        with set_module_args(build_arg("present", "test", True)), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test would be added."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.post.assert_not_called()

    def test_add_fs_idempotent(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        with set_module_args(build_arg("present", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "CephFS test already exists."

    def test_add_fs_with_storage(self):
        self.mock_obj.storage.get.return_value = None
        args = build_arg("present", "test", add_storages=True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test added."
        self.mock_obj.storage.post.assert_called_once_with(
            storage="test", type="cephfs", **{"fs-name": "test"}, content="backup,iso,vztmpl"
        )

    def test_add_fs_with_existing_storage(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        args = build_arg("present", "test", add_storages=True)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "CephFS test already exists."
        self.mock_obj.storage.post.assert_not_called()

    def test_add_fs_waits_for_active_mds(self):
        self.mock_obj.nodes.return_value.ceph.status.get.side_effect = [FSMAP_REPLAY, FSMAP_ACTIVE]
        self.mock_obj.storage.get.return_value = None
        args = build_arg("present", "test", add_storages=True, api_timeout=10)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.storage.post.assert_called_once()

    def test_add_fs_waits_for_active_pgs(self):
        self.mock_obj.nodes.return_value.ceph.status.get.side_effect = [FSMAP_PG_PENDING, FSMAP_ACTIVE]
        self.mock_obj.storage.get.return_value = None
        args = build_arg("present", "test", add_storages=True, api_timeout=10)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.storage.post.assert_called_once()

    def test_add_fs_mds_wait_timeout(self):
        self.mock_obj.nodes.return_value.ceph.status.get.return_value = FSMAP_REPLAY
        self.mock_obj.storage.get.return_value = None
        args = build_arg("present", "test", add_storages=True, api_timeout=1)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert result["msg"] == "CephFS test did not become ready within 1 seconds."
        self.mock_obj.storage.post.assert_not_called()

    @patch.object(proxmox_ceph_fs, "sleep")
    def test_add_fs_storage_retries_after_activation_error(self, _sleep):
        self.mock_obj.storage.get.return_value = None
        self.mock_obj.storage.post.side_effect = [
            Exception("create storage failed: unable to activate storage 'test'"),
            None,
        ]
        args = build_arg("present", "test", add_storages=True, api_timeout=10)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert self.mock_obj.storage.post.call_count == 2  # noqa: PLR2004

    def test_add_fs_storage_poll_timeout(self):
        self.mock_obj.storage.get.return_value = None
        self.mock_obj.storage.post.side_effect = Exception("create storage failed: unable to activate storage 'test'")
        args = build_arg("present", "test", add_storages=True, api_timeout=1)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert result["msg"].startswith("Failed to add storage 'test': ")
        assert "unmount /mnt/pve/test" in result["msg"]
        assert self.mock_obj.storage.post.call_count == 2  # noqa: PLR2004

    def test_add_fs_storage_failure(self):
        self.mock_obj.storage.get.side_effect = Exception("storage 'test' does not exist")
        self.mock_obj.storage.post.side_effect = Exception("storage already defined")
        args = build_arg("present", "test", add_storages=True, api_timeout=1)
        with set_module_args(args), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert result["msg"].startswith("Failed to add storage 'test': storage already defined")
        assert "unmount /mnt/pve/test" in result["msg"]

    def test_del_fs(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        with set_module_args(build_arg("absent", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test deleted."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.delete.assert_called_once_with(**{"remove-pools": 1})
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_fs_removes_its_storage(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        with set_module_args(build_arg("absent", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.storage.return_value.delete.assert_called_once_with()

    def test_del_fs_keeps_foreign_storage(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "other"}
        with set_module_args(build_arg("absent", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_fs_storage_removal_failure(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        self.mock_obj.storage.return_value.delete.side_effect = Exception("storage is in use")
        with set_module_args(build_arg("absent", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert result["msg"] == "Failed to remove storage 'test': storage is in use"

    def test_del_fs_check_mode(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        with set_module_args(build_arg("absent", "test", True)), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "CephFS test would be deleted."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.delete.assert_not_called()
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_fs_not_present(self):
        with set_module_args(build_arg("absent", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "CephFS test not present."
        self.mock_obj.nodes.return_value.ceph.fs.return_value.delete.assert_not_called()
        self.mock_obj.storage.return_value.delete.assert_not_called()

    def test_del_fs_not_present_removes_leftovers(self):
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        self.mock_obj.nodes.return_value.ceph.pool.get.return_value = [
            {"pool_name": "test_data", "application_metadata": {"cephfs": {}}},
            {"pool_name": "test_metadata", "application_metadata": {"cephfs": {}}},
        ]
        with set_module_args(build_arg("absent", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Leftovers of CephFS test removed."
        self.mock_obj.storage.return_value.delete.assert_called_once_with()
        self.mock_obj.nodes.return_value.ceph.pool.assert_has_calls(
            [call("test_data"), call("test_metadata")], any_order=True
        )
        assert self.mock_obj.nodes.return_value.ceph.pool.return_value.delete.call_count == 2  # noqa: PLR2004

    def test_del_fs_not_present_keeps_foreign_pools(self):
        self.mock_obj.nodes.return_value.ceph.pool.get.return_value = [
            {"pool_name": "test_data", "application_metadata": {"rbd": {}}},
        ]
        with set_module_args(build_arg("absent", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "CephFS test not present."
        self.mock_obj.nodes.return_value.ceph.pool.return_value.delete.assert_not_called()

    def test_del_fs_not_present_check_mode_reports_leftovers(self):
        self.mock_obj.storage.get.return_value = {"type": "cephfs", "fs-name": "test"}
        self.mock_obj.nodes.return_value.ceph.pool.get.return_value = [
            {"pool_name": "test_metadata", "application_metadata": {"cephfs": {}}},
        ]
        with set_module_args(build_arg("absent", "test", True)), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "Leftovers of CephFS test would be removed."
        self.mock_obj.storage.return_value.delete.assert_not_called()
        self.mock_obj.nodes.return_value.ceph.pool.return_value.delete.assert_not_called()

    def test_del_fs_active_mds(self):
        self.mock_obj.nodes.return_value.ceph.fs.get.return_value = [{"name": "test"}]
        self.mock_obj.nodes.return_value.tasks.return_value.status.get.return_value = {
            "status": "stopped",
            "exitstatus": (
                "error with 'fs rm': mon_cmd failed - all MDS daemons must be inactive/failed "
                "before removing filesystem. See `ceph fs fail`."
            ),
        }
        with set_module_args(build_arg("absent", "test")), pytest.raises(SystemExit) as exc_info:
            proxmox_ceph_fs.main()
        result = exc_info.value.args[0]
        assert result["failed"] is True
        assert "ceph fs fail test" in result["msg"]
        self.mock_obj.storage.return_value.delete.assert_not_called()
