#
# Copyright (c) 2020, Tristan Le Guern <tleguern at bouledef.eu>
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)
# SPDX-License-Identifier: GPL-3.0-or-later


import traceback
from time import sleep

PROXMOXER_IMP_ERR = None
try:
    from proxmoxer import ProxmoxAPI
    from proxmoxer import __version__ as proxmoxer_version

    HAS_PROXMOXER = True
except ImportError:
    HAS_PROXMOXER = False
    PROXMOXER_IMP_ERR = traceback.format_exc()


from ansible.module_utils.basic import AnsibleModule, env_fallback, missing_required_lib
from ansible.module_utils.common.text.converters import to_native

from ansible_collections.community.proxmox.plugins.module_utils.version import LooseVersion


def proxmox_auth_argument_spec():
    """
    Returns the authentication argument specification for Proxmox API modules.

    Returns:
        dict[str, dict]: Parameter names mapped to their configuration dictionaries.
    """
    return dict(
        api_host=dict(type="str", fallback=(env_fallback, ["PROXMOX_HOST"])),
        api_port=dict(type="int", fallback=(env_fallback, ["PROXMOX_PORT"])),
        api_user=dict(type="str", default="root@pam", fallback=(env_fallback, ["PROXMOX_USER"])),
        api_password=dict(type="str", no_log=True, fallback=(env_fallback, ["PROXMOX_PASSWORD"])),
        api_otp=dict(type="str", no_log=True, fallback=(env_fallback, ["PROXMOX_OTP"])),
        api_token_id=dict(type="str", no_log=False, fallback=(env_fallback, ["PROXMOX_TOKEN_ID"])),
        api_token_secret=dict(type="str", no_log=True, fallback=(env_fallback, ["PROXMOX_TOKEN_SECRET"])),
        ca_path=dict(type="path", fallback=(env_fallback, ["PROXMOX_CA_PATH"])),
        validate_certs=dict(type="bool", default=True, fallback=(env_fallback, ["PROXMOX_VALIDATE_CERTS"])),
        api_timeout=dict(type="int", default=5, fallback=(env_fallback, ["PROXMOX_API_TIMEOUT"])),
    )


def create_proxmox_module(argument_spec, **kwargs):
    """
    Create an AnsibleModule with Proxmox auth arguments and constraints merged in.

    Args:
        argument_spec: Module-specific argument specification.
        **kwargs: Additional AnsibleModule options (e.g. supports_check_mode, mutually_exclusive, required_if).

    Returns:
        AnsibleModule: The configured module instance.
    """
    spec = {**proxmox_auth_argument_spec(), **argument_spec}
    supports_check_mode = kwargs.pop("supports_check_mode", True)

    for key, default in (("required_together", ("api_token_id", "api_token_secret")),):
        kwargs[key] = [default] + list(kwargs.get(key, []))

    return AnsibleModule(argument_spec=spec, supports_check_mode=supports_check_mode, **kwargs)


def proxmox_to_ansible_bool(value):  # noqa: SIM210
    """Convert Proxmox representation of a boolean to be ansible-friendly.

    Args:
        value(int): The value which needs to be converted to a boolean.

    Returns:
        bool: True if value = `1`, False for everything else including non-integers.
    """
    return bool(isinstance(value, int) and value == 1)


def ansible_to_proxmox_bool(value):
    """
    Convert Ansible representation of a boolean to be proxmox-friendly.

    Returns:
        `None` when value is`None`, `1` for `True` and `0` for `False`
    """
    if value is None:
        return None

    if not isinstance(value, bool):
        raise ValueError(f"{value} must be of type bool not {type(value)}")

    return 1 if value else 0


def is_root_without_api_token(params):
    """Check if the `api_user` is `root@pam` without API token."""
    api_user = params.get("api_user")
    api_password = params.get("api_password")
    api_host = params.get("api_host")

    if api_user == "root@pam":
        # Either via API and password,
        if api_password is not None:
            return True

        # or directly via `local` backend.
        if api_host is None:
            return True

    return False


def compare_list_of_dicts(existing_list, new_list, uid, params_to_ignore=None):
    """Compare 2 list of dicts.

    Use case - for firewall rules we will be getting a list of rules from user.
    We want to filter out which rules needs to be updated and which rules are completely new and needs to be created

    :param existing_list: Existing values example - list of existing rules
    :param new_list: New values example - list of rules passed to module
    :param uid: unique identifier in dict. It should always be present in both lists - in case of firewall rules it's pos
    :param params_to_ignore:  list of params we want to ignore which are present in existing_list's dict.
                            In case of firewall rules we want to ignore ['digest', 'ipversion']

    Use case - for firewall rules we will be getting a list of rules from user.
    We want to filter out which rules needs to be updated and which rules are completely new and needs to be created.

    Args:
        existing_list(list): Existing values example - list of existing rules
        new_list(list): New values example - list of rules passed to module
        uid(str): unique identifier in dict.
            It should always be present in both lists - in case of firewall rules it's `pos`.
        params_to_ignore(list): list of params we want to ignore, which are present in existing_list's dict.
            In case of firewall rules we want to ignore `['digest', 'ipversion']`.

    Returns:
         tuple[list, list]: 2 lists: 1st is the list of items which are completely new and needs to be created
            2nd is a list of items which needs to be updated.
    """
    if params_to_ignore is None:
        params_to_ignore = list()
    items_to_update = []
    new_list = [{k: v for k, v in item.items() if v is not None and k not in params_to_ignore} for item in new_list]

    if existing_list is None:
        items_to_create = new_list
        items_to_update = list()
        return items_to_create, items_to_update

    existing_list = {x[uid]: x for x in existing_list}
    new_list = {x[uid]: x for x in new_list}

    common_uids = set(existing_list.keys()).intersection(set(new_list.keys()))
    missing_uids = set(new_list.keys()) - set(existing_list.keys())
    items_to_create = [new_list[uid] for uid in missing_uids]

    for c_uid in common_uids:
        # If new rule has a parameter that is not present in existing rule we need to update
        if set(new_list[c_uid].keys()) - set(existing_list[c_uid].keys()) != set():
            items_to_update.append(new_list[c_uid])
            continue

        # If existing rule param value doesn't match new rule param OR
        # If existing rule has a param that is not present in new rule except for params in params_to_ignore
        for existing_rule_param, existing_parm_value in existing_list[c_uid].items():
            if (
                existing_rule_param not in params_to_ignore
                and new_list[c_uid].get(existing_rule_param) != existing_parm_value
            ):
                items_to_update.append(new_list[c_uid])
                break

    return items_to_create, items_to_update


def task_exitstatus_ok(exitstatus) -> bool:
    """Whether a finished task succeeded, possibly with warnings.

    Proxmox VE ends a task that logged warnings with the exit status
    ``WARNINGS: <count>`` and does not treat it as an error.
    """
    exitstatus = to_native(exitstatus or "")
    return exitstatus == "OK" or exitstatus.startswith("WARNINGS")


def is_not_found_error(exception: Exception) -> bool:
    """Check if the exception is a not found error."""
    error_str = str(exception).lower()
    return (
        "does not exist" in error_str
        or "not found" in error_str
        or "no such" in error_str
        or "not defined" in error_str
    )


class ProxmoxAnsible:
    """Base class for Proxmox modules."""

    TASK_TIMED_OUT = "timeout expired"

    def __init__(self, module):
        if not HAS_PROXMOXER:
            module.fail_json(msg=missing_required_lib("proxmoxer"), exception=PROXMOXER_IMP_ERR)
        if proxmoxer_version < LooseVersion("2.3"):
            module.fail_json(f"Requires proxmoxer 2.3 or newer; found version {proxmoxer_version}")

        self.module = module
        self.proxmoxer_version = proxmoxer_version
        self.proxmox_api = self._connect()
        # Test token validity
        try:
            self.proxmox_api.version.get()
        except Exception as e:
            module.fail_json(msg=f"{e}", exception=traceback.format_exc())

    def _connect(self, fail_on_error=True):
        api_host = self.module.params["api_host"]
        api_port = self.module.params["api_port"]
        api_user = self.module.params["api_user"]
        api_password = self.module.params["api_password"]
        api_otp = self.module.params["api_otp"]
        api_token_id = self.module.params["api_token_id"]
        api_token_secret = self.module.params["api_token_secret"]
        # Only push the cert path as a string to proxmoxer, if validation is required
        # verify_ssl supports True, False or Path as values
        if self.module.params["ca_path"] and self.module.params["validate_certs"]:
            validate_certs = self.module.params["ca_path"]
        else:
            validate_certs = self.module.params["validate_certs"]
        api_timeout = self.module.params["api_timeout"]

        auth_args = {}

        if api_host:
            auth_args["backend"] = "https"

            api_host = [api_host]
            if api_port:
                auth_args["port"] = api_port

            if api_password:
                auth_args["user"] = api_user
                auth_args["password"] = api_password
            else:
                # Token authentication: parse api_token_id if it contains the user part
                if api_token_id and "!" in api_token_id:
                    # Format: username@realm!tokenid
                    auth_args["user"], auth_args["token_name"] = api_token_id.split("!", maxsplit=1)
                else:
                    # Format: tokenid (user provided separately)
                    auth_args["user"] = api_user
                    auth_args["token_name"] = api_token_id
                auth_args["token_value"] = api_token_secret

            auth_args["verify_ssl"] = validate_certs

            if api_otp:
                auth_args["otp"] = api_otp
        else:
            api_host = []
            auth_args["backend"] = "local"

        try:
            return ProxmoxAPI(*api_host, timeout=api_timeout, **auth_args)
        except Exception as e:
            if not fail_on_error:
                raise
            self.module.fail_json(msg=f"{e}", exception=traceback.format_exc())

    def version(self):
        """
        Queries the proxmox api for its current version.

        Returns:
            int: Major release of the Proxmox VE host.
        """
        try:
            apiversion = self.proxmox_api.version.get()
            return LooseVersion(apiversion["version"])
        except Exception as e:
            self.module.fail_json(msg=f"Unable to retrieve Proxmox VE version: {e}")

    def get_node(self, node, strict=False):
        """
        Filters all known PVE nodes for the given node name.

        Args:
            node(str): The name of the node.
            strict(bool): Fail if the node does not exist.

        Returns:
            dict | None: The node information provided by the api path GET /nodes.
        """
        try:
            all_nodes = self.proxmox_api.nodes.get()
            nodes = [n for n in all_nodes if n["node"] == node]
        except Exception as e:
            self.module.fail_json(msg=f"Unable to retrieve Proxmox VE node: {e}")
        if not nodes and strict:
            available_nodes = ", ".join(n["node"] for n in all_nodes) or "none"
            self.module.fail_json(msg=f"Node {node} does not exist in PVE cluster. Available nodes: {available_nodes}")
        return nodes[0] if nodes else None

    def get_nextvmid(self):
        """
        Queries the PVE api for the next vmid.

        Returns:
            int: The next vmid.
        """
        try:
            return self.proxmox_api.cluster.nextid.get()
        except Exception as e:
            self.module.fail_json(msg=f"Unable to retrieve next free vmid: {e}")

    def get_vmid(self, name, ignore_missing=False, choose_first_if_multiple=False):
        """
        Searches the PVE VMs for a VM with the given name.

        Args:
            name(str): The name to filter the api output to.
            ignore_missing (bool): Don't fail the task if no vm could be found.
            choose_first_if_multiple (bool): Don't fail the task if several names match.

        Returns:
            int | None : The matching vmid or None, when no name matched.
        """
        try:
            vms = [vm["vmid"] for vm in self.proxmox_api.cluster.resources.get(type="vm") if vm.get("name") == name]
        except Exception as e:
            self.module.fail_json(msg=f"Unable to retrieve list of VMs filtered by name {name}: {e}")

        if not vms:
            if ignore_missing:
                return None

            self.module.fail_json(msg=f"No VM with name {name} found")
        elif len(vms) > 1 and not choose_first_if_multiple:
            self.module.fail_json(msg=f"Multiple VMs with name {name} found, provide vmid instead")

        return vms[0]

    def get_vm(self, vmid, ignore_missing=False):
        """
        Retrieve VM information based on the given VMID.

        Args:
            vmid(int): VMID to query.
            ignore_missing: Skip failing the task if no VM was found.

        Returns:
            dict | None: VM attributes or None, if no VM was found.

        """
        try:
            vms = [vm for vm in self.proxmox_api.cluster.resources.get(type="vm") if vm["vmid"] == int(vmid)]
        except Exception as e:
            self.module.fail_json(msg=f"Unable to retrieve list of VMs filtered by vmid {vmid}: {e}")

        if vms:
            return vms[0]
        else:
            if ignore_missing:
                return None

            self.module.fail_json(msg=f"VM with vmid {vmid} does not exist in cluster")

    def api_task_ok(self, node, taskid):
        """
        Verify the success of a finished task.

        Args:
            node(str): Node, which task log should be queried.
            taskid(str): Unique task identifier.

        Returns:
            bool: Task status.

        """
        try:
            status = self.proxmox_api.nodes(node).tasks(taskid).status.get()
            return status["status"] == "stopped" and task_exitstatus_ok(status.get("exitstatus"))
        except Exception as e:
            self.module.fail_json(msg=f"Unable to retrieve API task ID from node {node}: {e}")

    def api_task_failed(self, node, taskid):
        """
        Verify the failure of a finished task.

        Args:
            node(str): Node, which task log should be queried.
            taskid(str): Unique task identifier.

        Returns:
            bool: Task status.

        """
        try:
            status = self.proxmox_api.nodes(node).tasks(taskid).status.get()
            return status["status"] == "stopped" and not task_exitstatus_ok(status.get("exitstatus"))
        except Exception as e:
            self.module.fail_json(msg=f"Unable to retrieve API task ID from node {node}: {e}")

    def api_task_complete(self, node_name, task_id, timeout):
        """
        Wait until the task stops or times out.

        Args:
            node_name(str): Proxmox node name where the task is running.
            task_id(str): ID of the running task.
            timeout(int): Timeout in seconds to wait for the task to complete.
                A zero timeout queries the task once without waiting between queries.

        Returns:
            tuple[bool, str]: Task completion status and `exitstatus` message when status=False.
        """
        while True:
            try:
                status = self.proxmox_api.nodes(node_name).tasks(task_id).status.get()
            except Exception as e:
                self.module.fail_json(msg=f"Unable to retrieve API task ID from node {node_name}: {e}")

            if status["status"] == "stopped":
                if task_exitstatus_ok(status.get("exitstatus")):
                    return True, None
                else:
                    return False, status["exitstatus"]
            else:
                timeout -= 1
                if timeout <= 0:
                    return False, ProxmoxAnsible.TASK_TIMED_OUT
                sleep(1)

    def upid_to_node(self, upid):
        """
        Extract the node name from a UPID.

        Args:
            upid(str): The UPID to convert to a node name.

        Returns:
            str: The node name.
        """
        parts = to_native(upid).split(":")
        if len(parts) >= 2 and parts[0] == "UPID":  # noqa: PLR2004
            return parts[1]

        self.module.fail_json(msg=f"Unexpected task id from Proxmox API: {upid}")

    def get_pool(self, poolid):
        """
        Retrieve pool information.

        Args:
            poolid(str): Name of the pool.

        Returns:
            dict: Pool information.
        """
        try:
            return self.proxmox_api.pools.get(poolid=poolid)[0]
        except Exception as e:
            self.module.fail_json(msg=f"Unable to retrieve pool {poolid} information: {e}")

    def get_storages(self, storagetype):
        """
        Retrieve storages information.

        Args:
            storagetype(str): Type of storages to filter to.

        Returns:
            list[dict]: List of configured storages.
        """
        try:
            return self.proxmox_api.storage.get(type=storagetype)
        except Exception as e:
            self.module.fail_json(msg=f"Unable to retrieve storages information with type {storagetype}: {e}")

    def get_storage_content(self, node, storage, content=None, vmid=None):
        """
        Retrieve a list of storage contents.

        Args:
            storage(str): Storage to check.
            node(str): Node to query.
            content(str): Limit the file list to the following content type.
            vmid(int): Limit the file list to this vmid.

        Returns:
            list[dict]: List of configured files.
        """
        try:
            return self.proxmox_api.nodes(node).storage(storage).content().get(content=content, vmid=vmid)
        except Exception as e:
            self.module.fail_json(msg=f"Unable to list content on {node}, {storage} for {content} and {vmid}: {e}")
