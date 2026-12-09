#
# Copyright (c) 2025, Ansible Project
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later


from unittest.mock import MagicMock, call, patch

import pytest

from ansible_collections.community.proxmox.plugins.module_utils.proxmox import (
    ProxmoxAnsible,
    compare_list_of_dicts,
    task_exitstatus_ok,
)

EXISTING_RULES = [
    {"pos": 0, "type": "out", "action": "ACCEPT", "source": "1.1.1.1", "log": "nolog", "digest": "abc"},
    {"pos": 1, "type": "in", "action": "DROP", "source": "2.2.2.2", "digest": "abc"},
]


def test_compare_list_of_dicts_queues_item_with_multiple_changed_params_once():
    """An item is queued once for update, no matter how many of its params differ."""
    new_list = [{"pos": 0, "type": "out", "action": "ACCEPT", "source": "9.9.9.9", "log": "info"}]

    items_to_create, items_to_update = compare_list_of_dicts(
        existing_list=EXISTING_RULES, new_list=new_list, uid="pos", params_to_ignore=["digest"]
    )

    assert items_to_create == []
    assert [item["pos"] for item in items_to_update] == [0]


def test_compare_list_of_dicts_queues_item_with_added_param_once():
    """An item with an additional param is queued once and an identical item is not queued."""
    new_list = [
        {"pos": 0, "type": "out", "action": "ACCEPT", "source": "1.1.1.1", "log": "nolog", "comment": "added"},
        {"pos": 1, "type": "in", "action": "DROP", "source": "2.2.2.2"},
    ]

    items_to_create, items_to_update = compare_list_of_dicts(
        existing_list=EXISTING_RULES, new_list=new_list, uid="pos", params_to_ignore=["digest"]
    )

    assert items_to_create == []
    # Only the item with the added param is queued, the identical one is left alone
    assert [item["pos"] for item in items_to_update] == [0]


@pytest.mark.parametrize(
    ("exitstatus", "expected"),
    [
        ("OK", True),
        ("WARNINGS: 1", True),
        ("WARNINGS: 12", True),
        ("job errors", False),
        ("unexpected status", False),
        ("", False),
        (None, False),
    ],
)
def test_task_exitstatus_ok(exitstatus, expected):
    """OK and WARNINGS: <count> are successful exit statuses, anything else is an error."""
    assert task_exitstatus_ok(exitstatus) is expected


def _proxmox_with_task_status(status):
    proxmox = ProxmoxAnsible.__new__(ProxmoxAnsible)
    proxmox.module = MagicMock()
    proxmox.proxmox_api = MagicMock()
    proxmox.proxmox_api.nodes.return_value.tasks.return_value.status.get.return_value = status
    return proxmox


def test_task_with_warnings_is_ok_and_not_failed():
    """A task that ended with warnings counts as a success in every task helper."""
    proxmox = _proxmox_with_task_status({"status": "stopped", "exitstatus": "WARNINGS: 2"})

    assert proxmox.api_task_ok("pve", "UPID:pve:1") is True
    assert proxmox.api_task_failed("pve", "UPID:pve:1") is False
    assert proxmox.api_task_complete("pve", "UPID:pve:1", 1) == (True, None)


def test_task_with_error_is_failed():
    """A task that ended with an error counts as a failure in every task helper."""
    proxmox = _proxmox_with_task_status({"status": "stopped", "exitstatus": "command failed"})

    assert proxmox.api_task_ok("pve", "UPID:pve:1") is False
    assert proxmox.api_task_failed("pve", "UPID:pve:1") is True
    assert proxmox.api_task_complete("pve", "UPID:pve:1", 1) == (False, "command failed")


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        ({"status": "stopped", "exitstatus": "OK"}, (True, None)),
        ({"status": "stopped", "exitstatus": "WARNINGS: 2"}, (True, None)),
        ({"status": "stopped", "exitstatus": "command failed"}, (False, "command failed")),
        ({"status": "running"}, (False, ProxmoxAnsible.TASK_TIMED_OUT)),
    ],
)
def test_api_task_complete_zero_timeout(status, expected):
    """Check the task once even with zero timeout, without sleeping."""
    proxmox = _proxmox_with_task_status(status)
    get = proxmox.proxmox_api.nodes.return_value.tasks.return_value.status.get

    with patch("ansible_collections.community.proxmox.plugins.module_utils.proxmox.sleep") as sleep:
        assert proxmox.api_task_complete("pve", "UPID:pve:1", 0) == expected

    get.assert_called_once_with()
    sleep.assert_not_called()
    proxmox.module.fail_json.assert_not_called()


@pytest.mark.parametrize("timeout", [0, 1, 3])
def test_api_task_complete_query_error(timeout):
    """Report a status query error rather than masking it as a timeout."""
    proxmox = _proxmox_with_task_status({})
    get = proxmox.proxmox_api.nodes.return_value.tasks.return_value.status.get
    get.side_effect = ConnectionError("synthetic transport error")
    proxmox.module.fail_json.side_effect = RuntimeError("fail_json")

    with patch("ansible_collections.community.proxmox.plugins.module_utils.proxmox.sleep") as sleep, pytest.raises(
        RuntimeError, match="fail_json"
    ):
        proxmox.api_task_complete("pve", "UPID:pve:1", timeout)

    get.assert_called_once_with()
    sleep.assert_not_called()
    proxmox.module.fail_json.assert_called_once_with(
        msg="Unable to retrieve API task ID from node pve: synthetic transport error"
    )


@pytest.mark.parametrize(
    ("timeout", "states", "expected", "sleeps"),
    [
        (1, [{"status": "running"}], (False, ProxmoxAnsible.TASK_TIMED_OUT), 0),
        (2, [{"status": "running"}, {"status": "stopped", "exitstatus": "OK"}], (True, None), 1),
        (
            2,
            [{"status": "running"}, {"status": "stopped", "exitstatus": "command failed"}],
            (False, "command failed"),
            1,
        ),
        (3, [{"status": "running"}] * 3, (False, ProxmoxAnsible.TASK_TIMED_OUT), 2),
    ],
)
def test_api_task_complete_positive_timeout(timeout, states, expected, sleeps):
    """Preserve the existing polling budget and terminal task results."""
    proxmox = _proxmox_with_task_status({})
    get = proxmox.proxmox_api.nodes.return_value.tasks.return_value.status.get
    get.side_effect = states

    with patch("ansible_collections.community.proxmox.plugins.module_utils.proxmox.sleep") as sleep:
        assert proxmox.api_task_complete("pve", "UPID:pve:1", timeout) == expected

    assert get.call_count == len(states)
    assert sleep.call_args_list == [call(1)] * sleeps
    proxmox.module.fail_json.assert_not_called()
