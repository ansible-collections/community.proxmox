#
# Copyright (c) 2026, Jens Timmerman <github@caret.be>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later
import unittest
from unittest.mock import MagicMock, patch

from ansible.module_utils.basic import AnsibleModule
from ansible.module_utils.compat.version import LooseVersion

from ansible_collections.community.proxmox.plugins.module_utils.proxmox import ProxmoxAnsible
from ansible_collections.community.proxmox.plugins.modules import proxmox


class TestUpdateLxcCmode(unittest.TestCase):
    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_update_strips_cmode_default_sentinel(self, mock_module, mock_api, mock_version, mock_init):
        """cmode='default' must never be PUT to PVE (it rejects the literal value)."""
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        config = lxc_ansible.proxmox_api.nodes("node1").lxc(100).config
        config.get.return_value = {"hostname": "c1", "memory": "512", "cmode": "shell"}
        lxc_ansible.update_lxc_instance(100, "node1", cmode="default", memory="1024")
        put_kwargs = config.put.call_args[1]
        assert "cmode" not in put_kwargs
        assert put_kwargs["memory"] == "1024"

    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_update_keeps_explicit_cmode(self, mock_module, mock_api, mock_version, mock_init):
        """An explicit cmode must still pass through to PVE."""
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        config = lxc_ansible.proxmox_api.nodes("node1").lxc(100).config
        config.get.return_value = {"hostname": "c1", "memory": "512", "cmode": "shell"}
        lxc_ansible.update_lxc_instance(100, "node1", cmode="tty", memory="1024")
        put_kwargs = config.put.call_args[1]
        assert put_kwargs["cmode"] == "tty"


class TestLxcCpus(unittest.TestCase):
    """'cpus' is the CPU usage limit (cpulimit), not the scheduler weight (cpuunits)."""

    CREATE_ARGS = dict.fromkeys(("disk", "disk_volume", "mounts", "mount_volumes", "mount_devices"))

    def create_container(self, **kwargs):
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        lxc_ansible.VZ_TYPE = "lxc"
        with patch.object(lxc_ansible, "check_ostemplate"), patch.object(lxc_ansible, "handle_api_timeout"):
            lxc_ansible.create_lxc_instance(100, "node1", "local:vztmpl/t.tar.zst", 30, **self.CREATE_ARGS, **kwargs)
        return lxc_ansible.proxmox_api.nodes("node1").lxc.create.call_args[1]

    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_create_maps_cpus_to_cpulimit(self, mock_module, mock_api, mock_version, mock_init):
        create_kwargs = self.create_container(cpus=2)
        assert create_kwargs["cpulimit"] == 2  # noqa: PLR2004
        assert "cpuunits" not in create_kwargs
        assert "cpus" not in create_kwargs

    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_create_keeps_explicit_cpuunits(self, mock_module, mock_api, mock_version, mock_init):
        create_kwargs = self.create_container(cpus=2, cpuunits=200)
        assert create_kwargs["cpulimit"] == 2  # noqa: PLR2004
        assert create_kwargs["cpuunits"] == 200  # noqa: PLR2004

    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_update_maps_cpus_to_cpulimit(self, mock_module, mock_api, mock_version, mock_init):
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        lxc_ansible.VZ_TYPE = "lxc"
        config = lxc_ansible.proxmox_api.nodes("node1").lxc(100).config
        config.get.return_value = {"hostname": "c1"}
        lxc_ansible.update_lxc_instance(100, "node1", cpus=2)
        put_kwargs = config.put.call_args[1]
        assert put_kwargs["cpulimit"] == 2  # noqa: PLR2004
        assert "cpuunits" not in put_kwargs


class TestLxcResourceWithoutName(unittest.TestCase):
    """PVE leaves out 'name' in /cluster/resources for a container created in the last stats cycle."""

    NAMELESS_ROW = {"id": "lxc/100", "vmid": 100, "node": "node1", "type": "lxc"}

    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_lxc_present_without_update_reports_existing_by_vmid(self, mock_module, mock_api, mock_version, mock_init):
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        lxc_ansible.params = {"clone": None}
        lxc_ansible.module.exit_json.side_effect = SystemExit
        lxc_ansible.proxmox_api.cluster.resources.get.return_value = [dict(self.NAMELESS_ROW)]

        with self.assertRaises(SystemExit):
            lxc_ansible.lxc_present(100, None, None, update=False, force=False)

        lxc_ansible.module.exit_json.assert_called_once_with(changed=False, vmid=100, msg="VM 100 already exists.")

    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_lookup_by_hostname_skips_rows_without_name(self, mock_module, mock_api, mock_version, mock_init):
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        named = {"id": "lxc/101", "vmid": 101, "node": "node1", "type": "lxc", "name": "c1"}
        lxc_ansible.proxmox_api.cluster.resources.get.return_value = [dict(self.NAMELESS_ROW), named]

        assert lxc_ansible.get_lxc_resource_by_hostname("c1") == named

    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_lxc_started_without_name_uses_vmid(self, mock_module, mock_api, mock_version, mock_init):
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        lxc_ansible.module.exit_json.side_effect = SystemExit
        lxc_ansible.proxmox_api.cluster.resources.get.return_value = [dict(self.NAMELESS_ROW)]
        lxc_ansible.proxmox_api.nodes("node1").lxc(100).status.current.get.return_value = {"status": "running"}

        with self.assertRaises(SystemExit):
            lxc_ansible.lxc_started(100, None, None, timeout=30)

        lxc_ansible.module.exit_json.assert_called_once_with(changed=False, vmid=100, msg="VM 100 is already running.")


class TestRunValidatesNode(unittest.TestCase):
    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_run_rejects_node_with_mismatched_case(self, mock_module, mock_api, mock_version, mock_init):
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        lxc_ansible.params = {
            "state": "present",
            "node": "PVE4",
            "vmid": 999,
            "hostname": "test-lxc",
            "ostemplate": "local:vztmpl/debian-13-standard_13.1-2_amd64.tar.zst",
            "clone": None,
            "update": False,
            "force": False,
        }
        lxc_ansible.module.params = lxc_ansible.params
        lxc_ansible.module.fail_json.side_effect = SystemExit
        lxc_ansible.proxmox_api.nodes.get.return_value = [{"node": "pve4", "status": "online"}]

        with self.assertRaises(SystemExit):
            lxc_ansible.run()

        lxc_ansible.proxmox_api.nodes.assert_not_called()
        lxc_ansible.module.fail_json.assert_called_once()
        msg = lxc_ansible.module.fail_json.call_args[1]["msg"]
        assert "PVE4" in msg
        assert "pve4" in msg

    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_get_node_strict_lists_available_nodes(self, mock_module, mock_api, mock_version, mock_init):
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        lxc_ansible.module.fail_json.side_effect = SystemExit
        lxc_ansible.proxmox_api.nodes.get.return_value = [
            {"node": "pve4", "status": "online"},
            {"node": "pve5", "status": "online"},
        ]

        with self.assertRaises(SystemExit):
            lxc_ansible.get_node("PVE4", strict=True)

        lxc_ansible.module.fail_json.assert_called_once()
        msg = lxc_ansible.module.fail_json.call_args[1]["msg"]
        assert msg == "Node PVE4 does not exist in PVE cluster. Available nodes: pve4, pve5"

    @patch.object(ProxmoxAnsible, "__init__", return_value=None)
    @patch.object(ProxmoxAnsible, "version", return_value=LooseVersion("9.0"))
    @patch.object(ProxmoxAnsible, "proxmox_api", create=True)
    @patch.object(ProxmoxAnsible, "module", create=True)
    def test_get_node_strict_accepts_existing_node(self, mock_module, mock_api, mock_version, mock_init):
        lxc_ansible = proxmox.ProxmoxLxcAnsible(MagicMock(spec=AnsibleModule))
        lxc_ansible.proxmox_api.nodes.get.return_value = [{"node": "pve4", "status": "online"}]

        assert lxc_ansible.get_node("pve4", strict=True) == {"node": "pve4", "status": "online"}
        lxc_ansible.module.fail_json.assert_not_called()
