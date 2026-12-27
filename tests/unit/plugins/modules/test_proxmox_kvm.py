#
# Copyright (c) 2021, Ansible Project
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later


from unittest.mock import DEFAULT, MagicMock, patch

import pytest

proxmoxer = pytest.importorskip("proxmoxer")

from ansible_collections.community.internal_test_tools.tests.unit.plugins.modules.utils import (
    AnsibleExitJson,
    AnsibleFailJson,
    ModuleTestCase,
    set_module_args,
)

import ansible_collections.community.proxmox.plugins.module_utils.proxmox as proxmox_utils
from ansible_collections.community.proxmox.plugins.modules import proxmox_kvm


def test_build_agent_param(args, expected):
    from ansible_collections.community.proxmox.plugins.modules.proxmox_kvm import build_agent_param

    assert build_agent_param(*args) == expected


class TestProxmoxKvmModule(ModuleTestCase):
    def setUp(self):
        super().setUp()
        proxmox_utils.HAS_PROXMOXER = True
        self.module = proxmox_kvm
        self.connect_mock = self._start_patch(
            patch("ansible_collections.community.proxmox.plugins.module_utils.proxmox.ProxmoxAnsible._connect")
        )
        self.get_node_mock = self._start_patch(patch.object(proxmox_utils.ProxmoxAnsible, "get_node"))
        self.get_vm_mock = self._start_patch(patch.object(proxmox_utils.ProxmoxAnsible, "get_vm"))
        self.create_vm_mock = self._start_patch(patch.object(proxmox_kvm.ProxmoxKvmAnsible, "create_vm"))

    def _start_patch(self, patcher):
        # start() returns the mock, which has no stop(), so the patcher is what has to be stopped
        self.addCleanup(patcher.stop)
        return patcher.start()

    def test_module_fail_when_required_args_missing(self):
        with self.assertRaises(AnsibleFailJson), set_module_args({}):
            self.module.main()

    def test_module_exits_unchaged_when_provided_vmid_exists(self):
        with set_module_args(
            {
                "api_host": "host",
                "api_user": "user",
                "api_password": "password",
                "vmid": "100",
                "node": "pve",
            }
        ):
            self.get_vm_mock.return_value = [{"vmid": "100"}]
            with pytest.raises(AnsibleExitJson) as exc_info:
                self.module.main()

        assert self.get_vm_mock.call_count == 1
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["msg"] == "VM with vmid <100> already exists"

    def test_vm_created_when_vmid_not_exist_but_name_already_exist(self):
        with set_module_args(
            {
                "api_host": "host",
                "api_user": "user",
                "api_password": "password",
                "vmid": "100",
                "name": "existing.vm.local",
                "node": "pve",
            }
        ):
            self.get_vm_mock.return_value = None
            with pytest.raises(AnsibleExitJson) as exc_info:
                self.module.main()

        assert self.get_vm_mock.call_count == 1
        assert self.get_node_mock.call_count == 1
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "VM existing.vm.local with vmid 100 deployed"

    def test_vm_not_created_when_name_already_exist_and_vmid_not_set(self):
        with set_module_args(
            {
                "api_host": "host",
                "api_user": "user",
                "api_password": "password",
                "name": "existing.vm.local",
                "node": "pve",
            }
        ), patch.object(proxmox_utils.ProxmoxAnsible, "get_vmid") as get_vmid_mock:
            get_vmid_mock.return_value = {
                "vmid": 100,
                "name": "existing.vm.local",
            }
            with pytest.raises(AnsibleExitJson) as exc_info:
                self.module.main()

        assert get_vmid_mock.call_count == 1
        result = exc_info.value.args[0]
        assert result["changed"] is False

    def test_vm_created_when_name_doesnt_exist_and_vmid_not_set(self):
        with set_module_args(
            {
                "api_host": "host",
                "api_user": "user",
                "api_password": "password",
                "name": "existing.vm.local",
                "node": "pve",
            }
        ):
            self.get_vm_mock.return_value = None
            with patch.multiple(proxmox_utils.ProxmoxAnsible, get_vmid=DEFAULT, get_nextvmid=DEFAULT) as utils_mock:
                utils_mock["get_vmid"].return_value = None
                utils_mock["get_nextvmid"].return_value = 101
                with pytest.raises(AnsibleExitJson) as exc_info:
                    self.module.main()

        assert utils_mock["get_vmid"].call_count == 1
        assert utils_mock["get_nextvmid"].call_count == 1
        result = exc_info.value.args[0]
        assert result["changed"] is True
        assert result["msg"] == "VM existing.vm.local with vmid 101 deployed"

    def test_clone_returns_newid_when_target_vmid_already_exists(self):
        template_vmid = 100
        clone_vmid = 200
        with set_module_args(
            {
                "api_host": "host",
                "api_user": "user",
                "api_password": "password",
                "clone": "template.local",
                "name": "clone.local",
                "newid": clone_vmid,
                "node": "pve",
            }
        ), patch.object(proxmox_utils.ProxmoxAnsible, "get_vmid") as get_vmid_mock:
            get_vmid_mock.return_value = template_vmid
            self.get_vm_mock.return_value = {"vmid": clone_vmid, "name": "clone.local"}
            with pytest.raises(AnsibleExitJson) as exc_info:
                self.module.main()

        get_vmid_mock.assert_called_once_with("template.local", ignore_missing=True)
        result = exc_info.value.args[0]
        assert result["changed"] is False
        assert result["vmid"] == clone_vmid

    def test_parse_mac(self):
        assert proxmox_kvm.parse_mac("virtio=00:11:22:AA:BB:CC,bridge=vmbr0,firewall=1") == "00:11:22:AA:BB:CC"

    def test_parse_dev(self):
        assert proxmox_kvm.parse_dev("local-lvm:vm-1000-disk-0,format=qcow2") == "local-lvm:vm-1000-disk-0"
        assert proxmox_kvm.parse_dev("local-lvm:vm-101-disk-1,size=8G") == "local-lvm:vm-101-disk-1"
        assert proxmox_kvm.parse_dev("local-zfs:vm-1001-disk-0") == "local-zfs:vm-1001-disk-0"


@patch.object(proxmox_kvm.time, "sleep")
def test_wait_for_task_fails_as_soon_as_the_task_fails(mock_sleep):
    """A task that already stopped with an error must not be waited on until the timeout."""
    kvm = proxmox_kvm.ProxmoxKvmAnsible.__new__(proxmox_kvm.ProxmoxKvmAnsible)
    kvm.module = MagicMock()
    kvm.module.params = {"timeout": 300, "state": "present"}
    kvm.module.fail_json.side_effect = SystemExit
    kvm.proxmox_api = MagicMock()
    task = kvm.proxmox_api.nodes.return_value.tasks.return_value
    task.status.get.return_value = {"status": "stopped", "exitstatus": "clone failed: disk is locked"}
    task.log.get.return_value = [{"n": 1, "t": "create full clone of drive scsi0"}, {"n": 2, "t": "TASK ERROR"}]

    with pytest.raises(SystemExit):
        kvm.wait_for_task("pve", "UPID:pve:1")

    mock_sleep.assert_not_called()
    kvm.module.fail_json.assert_called_once_with(
        msg="Task UPID:pve:1 on node pve failed: clone failed: disk is locked. "
        "Last line in task log: [{'n': 2, 't': 'TASK ERROR'}]"
    )


@patch.object(proxmox_kvm.time, "sleep")
def test_wait_for_task_returns_true_when_the_task_succeeds(mock_sleep):
    kvm = proxmox_kvm.ProxmoxKvmAnsible.__new__(proxmox_kvm.ProxmoxKvmAnsible)
    kvm.module = MagicMock()
    kvm.module.params = {"timeout": 300, "state": "present"}
    kvm.proxmox_api = MagicMock()
    task = kvm.proxmox_api.nodes.return_value.tasks.return_value
    task.status.get.side_effect = [
        {"status": "running"},
        {"status": "running"},
        {"status": "stopped", "exitstatus": "OK"},
    ]

    assert kvm.wait_for_task("pve", "UPID:pve:1") is True
    kvm.module.fail_json.assert_not_called()


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (("1", None, None, None), "1"),
        ((None, None, None, None), None),
        (("1", "isa", None, None), "enabled=1,type=isa,freeze-fs-on-backup=1,fstrim_cloned_disks=0"),
        (("yes", None, False, True), "enabled=1,type=virtio,freeze-fs-on-backup=0,fstrim_cloned_disks=1"),
        (("0", "isa", True, True), "0"),
    ],
)
@pytest.mark.parametrize("description", ["Built by Ansible", None])
def test_clone_passes_description_to_the_api(description):
    kvm = proxmox_kvm.ProxmoxKvmAnsible.__new__(proxmox_kvm.ProxmoxKvmAnsible)
    kvm.module = MagicMock()
    kvm.module.params = {
        "api_user": "user@pve",
        "api_password": "password",
        "api_host": "host",
        "args": None,
        "skiplock": None,
        "clone": "template.local",
        "description": description,
        "format": None,
        "full": True,
        "pool": None,
        "snapname": None,
        "storage": None,
        "target": None,
    }
    kvm.proxmox_api = MagicMock()
    kvm.version = MagicMock(return_value=proxmox_kvm.LooseVersion("9.0"))
    kvm.wait_for_task = MagicMock(return_value=True)

    assert kvm.create_vm(100, 200, "pve", "clone.local", None, None, None, None, False, False) is True

    clone = kvm.proxmox_api.nodes.return_value.qemu.return_value.clone
    expected = {"newid": 200, "name": "clone.local", "full": 1}
    if description is not None:
        expected["description"] = description
    clone.post.assert_called_once_with(**expected)


def _kvm_for_template(vm_status):
    kvm = proxmox_kvm.ProxmoxKvmAnsible.__new__(proxmox_kvm.ProxmoxKvmAnsible)
    kvm.module = MagicMock()
    kvm.module.params = {"timeout": 30, "state": "template"}
    kvm.proxmox_api = MagicMock()
    qemu = kvm.proxmox_api.nodes.return_value.qemu.return_value
    qemu.status.current.get.return_value = {"status": vm_status}
    return kvm, qemu


def test_convert_to_template_waits_for_the_task():
    kvm, qemu = _kvm_for_template("stopped")
    qemu.template.post.return_value = "UPID:pve:template"

    with patch.object(kvm, "wait_for_task", return_value=True) as wait_for_task:
        assert kvm.convert_to_template({"vmid": 100, "node": "pve"}, timeout=30, force=False) is True

    wait_for_task.assert_called_once_with("pve", "UPID:pve:template")
    kvm.module.fail_json.assert_not_called()


def test_convert_to_template_fails_when_the_task_does_not_finish():
    kvm, qemu = _kvm_for_template("stopped")
    qemu.template.post.return_value = "UPID:pve:template"
    kvm.module.fail_json.side_effect = SystemExit

    with patch.object(kvm, "wait_for_task", return_value=False), pytest.raises(SystemExit):
        kvm.convert_to_template({"vmid": 100, "node": "pve"}, timeout=30, force=False)

    assert "converting VM to template" in kvm.module.fail_json.call_args[1]["msg"]


def test_convert_to_template_without_task_id():
    kvm, qemu = _kvm_for_template("stopped")
    qemu.template.post.return_value = None

    with patch.object(kvm, "wait_for_task") as wait_for_task:
        assert kvm.convert_to_template({"vmid": 100, "node": "pve"}, timeout=30, force=False) is True

    wait_for_task.assert_not_called()


def test_convert_to_template_stops_a_running_vm_when_forced():
    kvm, qemu = _kvm_for_template("running")
    qemu.template.post.return_value = "UPID:pve:template"
    vm = {"vmid": 100, "node": "pve"}

    with patch.object(kvm, "stop_vm", return_value=True) as stop_vm, patch.object(
        kvm, "wait_for_task", return_value=True
    ):
        assert kvm.convert_to_template(vm, timeout=30, force=True) is True

    stop_vm.assert_called_once_with(vm, force=True, timeout=30)
    kvm.module.fail_json.assert_not_called()
