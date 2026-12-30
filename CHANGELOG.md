# Community Proxmox Collection Release Notes

**Topics**

- <a href="#v2-2-0">v2\.2\.0</a>
    - <a href="#release-summary">Release Summary</a>
    - <a href="#minor-changes">Minor Changes</a>
    - <a href="#bugfixes">Bugfixes</a>
    - <a href="#new-modules">New Modules</a>
- <a href="#v2-1-0">v2\.1\.0</a>
    - <a href="#release-summary-1">Release Summary</a>
    - <a href="#minor-changes-1">Minor Changes</a>
    - <a href="#deprecated-features">Deprecated Features</a>
    - <a href="#bugfixes-1">Bugfixes</a>
    - <a href="#new-modules-1">New Modules</a>
- <a href="#v2-0-0">v2\.0\.0</a>
    - <a href="#release-summary-2">Release Summary</a>
    - <a href="#minor-changes-2">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide">Breaking Changes / Porting Guide</a>
    - <a href="#bugfixes-2">Bugfixes</a>
    - <a href="#new-plugins">New Plugins</a>
        - <a href="#connection">Connection</a>
    - <a href="#new-modules-2">New Modules</a>
- <a href="#v1-6-0">v1\.6\.0</a>
    - <a href="#release-summary-3">Release Summary</a>
    - <a href="#major-changes">Major Changes</a>
    - <a href="#minor-changes-3">Minor Changes</a>
    - <a href="#deprecated-features-1">Deprecated Features</a>
    - <a href="#bugfixes-3">Bugfixes</a>
    - <a href="#new-modules-3">New Modules</a>
- <a href="#v1-5-0">v1\.5\.0</a>
    - <a href="#release-summary-4">Release Summary</a>
    - <a href="#minor-changes-4">Minor Changes</a>
    - <a href="#bugfixes-4">Bugfixes</a>
    - <a href="#new-modules-4">New Modules</a>
- <a href="#v1-4-0">v1\.4\.0</a>
    - <a href="#release-summary-5">Release Summary</a>
    - <a href="#minor-changes-5">Minor Changes</a>
    - <a href="#bugfixes-5">Bugfixes</a>
    - <a href="#new-modules-5">New Modules</a>
- <a href="#v1-3-0">v1\.3\.0</a>
    - <a href="#release-summary-6">Release Summary</a>
    - <a href="#minor-changes-6">Minor Changes</a>
    - <a href="#bugfixes-6">Bugfixes</a>
    - <a href="#new-modules-6">New Modules</a>
- <a href="#v1-2-0">v1\.2\.0</a>
    - <a href="#release-summary-7">Release Summary</a>
    - <a href="#minor-changes-7">Minor Changes</a>
    - <a href="#new-modules-7">New Modules</a>
- <a href="#v1-1-0">v1\.1\.0</a>
    - <a href="#release-summary-8">Release Summary</a>
    - <a href="#minor-changes-8">Minor Changes</a>
    - <a href="#bugfixes-7">Bugfixes</a>
    - <a href="#new-modules-8">New Modules</a>
- <a href="#v1-0-1">v1\.0\.1</a>
    - <a href="#release-summary-9">Release Summary</a>
    - <a href="#minor-changes-9">Minor Changes</a>
- <a href="#v1-0-0">v1\.0\.0</a>
    - <a href="#release-summary-10">Release Summary</a>
    - <a href="#minor-changes-10">Minor Changes</a>
    - <a href="#breaking-changes--porting-guide-1">Breaking Changes / Porting Guide</a>
    - <a href="#bugfixes-8">Bugfixes</a>
    - <a href="#new-modules-9">New Modules</a>
- <a href="#v0-1-0">v0\.1\.0</a>
    - <a href="#release-summary-11">Release Summary</a>

<a id="v2-2-0"></a>
## v2\.2\.0

<a id="release-summary"></a>
### Release Summary

This is the minor release of the <code>community\.proxmox</code> collection\.
This changelog contains all changes to the modules and plugins in this collection
that have been made after the previous release\.

<a id="minor-changes"></a>
### Minor Changes

* proxmox\_ceph\_init \- add a module to initialize a Ceph cluster through the PVE API\.
* proxmox\_cluster \- add the <code>timeout</code> option\. It sets the time in seconds that the module waits for the cluster create or join task \([https\://github\.com/ansible\-collections/community\.proxmox/issues/196](https\://github\.com/ansible\-collections/community\.proxmox/issues/196)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/544](https\://github\.com/ansible\-collections/community\.proxmox/pull/544)\)\.
* proxmox\_domain \- add <code>ldap\_group\_dn</code> parameter \(alias <code>ad\_group\_dn</code>\) to set the LDAP base domain name for group sync \([https\://github\.com/ansible\-collections/community\.proxmox/pull/558](https\://github\.com/ansible\-collections/community\.proxmox/pull/558)\)\.
* proxmox\_kvm \- add <code>agent\_type</code>\, <code>agent\_freeze\_fs</code> and <code>agent\_fstrim\_cloned\_disks</code> options to control the QEMU Guest Agent\. When used\, defaults are <code>type\=virtio</code>\, <code>freeze\-fs\-on\-backup\=1</code> and <code>fstrim\_cloned\_disks\=0</code>\.
* proxmox\_pct\_remote connection plugin \- ask the SSH server for the <code>none</code> authentication method when there is no key\, agent key or password to offer\, instead of failing with <code>No authentication methods available</code>\; servers that admit a client by its network identity\, such as Tailscale SSH\, accept it \([https\://github\.com/ansible\-collections/community\.proxmox/issues/212](https\://github\.com/ansible\-collections/community\.proxmox/issues/212)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/542](https\://github\.com/ansible\-collections/community\.proxmox/pull/542)\)\.
* proxmox\_pct\_remote connection plugin \- support pipelining\, enabled with the <code>pipelining</code> setting \(<code>ANSIBLE\_PIPELINING</code>\, <code>ansible\_pipelining</code>\)\, which runs each module with a single <code>pct exec</code> instead of several\. Commands that receive data on stdin run without a PTY\, as with <code>ansible\.builtin\.ssh</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/548](https\://github\.com/ansible\-collections/community\.proxmox/issues/548)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/549](https\://github\.com/ansible\-collections/community\.proxmox/pull/549)\)\.

<a id="bugfixes"></a>
### Bugfixes

* proxmox \- do not fail with <code>KeyError\: \'name\'</code> when the <code>/cluster/resources</code> entry of a container has no <code>name</code> yet\, which happens for containers created in the last Proxmox VE stats cycle \([https\://github\.com/ansible\-collections/community\.proxmox/issues/510](https\://github\.com/ansible\-collections/community\.proxmox/issues/510)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/551](https\://github\.com/ansible\-collections/community\.proxmox/pull/551)\)\.
* proxmox \- keep the current MAC address of a network interface on update when <code>netif</code> does not set <code>hwaddr</code>\, instead of letting PVE generate a new one \([https\://github\.com/ansible\-collections/community\.proxmox/issues/192](https\://github\.com/ansible\-collections/community\.proxmox/issues/192)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/562](https\://github\.com/ansible\-collections/community\.proxmox/pull/562)\)\.
* proxmox \- serialize LXC tags as a semicolon\-separated string when creating a container \([https\://github\.com/ansible\-collections/community\.proxmox/issues/584](https\://github\.com/ansible\-collections/community\.proxmox/issues/584)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/585](https\://github\.com/ansible\-collections/community\.proxmox/pull/585)\)\.
* proxmox \- set <code>cpulimit</code> instead of <code>cpuunits</code> from the <code>cpus</code> option when creating an LXC container\, as is already done on update\. New containers created with <code>cpus</code> now get a CPU limit and keep the default CPU weight\. Existing containers are not changed and may still have a very low <code>cpuunits</code> value \([https\://github\.com/ansible\-collections/community\.proxmox/issues/418](https\://github\.com/ansible\-collections/community\.proxmox/issues/418)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/603](https\://github\.com/ansible\-collections/community\.proxmox/pull/603)\)\.
* proxmox \- validate a supplied <code>node</code> against the cluster nodes before making per\-node API calls\. An invalid or wrongly cased node name now fails with a message listing the available nodes instead of a misleading TLS certificate verification error \([https\://github\.com/ansible\-collections/community\.proxmox/issues/489](https\://github\.com/ansible\-collections/community\.proxmox/issues/489)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/592](https\://github\.com/ansible\-collections/community\.proxmox/pull/592)\)\.
* proxmox \- with <code>state\=present</code>\, <code>force\=true</code>\, and <code>ostemplate</code>\, fail before the existing container is removed if <code>disk</code>\, <code>disk\_volume</code>\, <code>mounts</code>\, or <code>mount\_volumes</code> names a volume of that container\. Proxmox VE deletes the volume with the container\, so the new container cannot use it \([https\://github\.com/ansible\-collections/community\.proxmox/issues/178](https\://github\.com/ansible\-collections/community\.proxmox/issues/178)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/575](https\://github\.com/ansible\-collections/community\.proxmox/pull/575)\)\.
* proxmox \- with <code>state\=present</code>\, <code>force\=true</code>\, and <code>ostemplate</code>\, remove an existing container before the module creates it again\. Before\, the module failed with <code>CT \<vmid\> already exists</code>\, because Proxmox VE uses <code>force</code> only to restore a backup \([https\://github\.com/ansible\-collections/community\.proxmox/issues/178](https\://github\.com/ansible\-collections/community\.proxmox/issues/178)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/545](https\://github\.com/ansible\-collections/community\.proxmox/pull/545)\)\.
* proxmox \- with <code>state\=stopped</code> and <code>force\=true</code>\, unmount a mounted container on its Proxmox VE node instead of passing the container hostname as the node name\, and do not try to shut down the container after unmounting it \([https\://github\.com/ansible\-collections/community\.proxmox/pull/552](https\://github\.com/ansible\-collections/community\.proxmox/pull/552)\)\.
* proxmox\_backup \- with <code>wait\=true</code>\, treat a backup task that ended with <code>WARNINGS\: \<count\></code> as successful instead of waiting for it until <code>wait\_timeout</code> and failing\.
* proxmox\_backup\_schedule \- skip backup jobs that select all guests or a pool when removing a guest from every job\, instead of failing with <code>KeyError \'vmid\'</code>\; adding a guest to or removing it from such a job by <code>backup\_id</code> now fails with a clear message\.
* proxmox\_ceph\_pool\, proxmox\_disk \- query Proxmox task status once when the timeout is zero instead of raising a TypeError \([https\://github\.com/ansible\-collections/community\.proxmox/pull/590](https\://github\.com/ansible\-collections/community\.proxmox/pull/590)\)\.
* proxmox\_ceph\_pool\, proxmox\_disk\, proxmox\_acme\_account\, proxmox\_acme\_certificate \- treat a task that ended with <code>WARNINGS\: \<count\></code> as successful\, as Proxmox VE does\, instead of failing the module\.
* proxmox\_cluster \- wait for the cluster create or join task to finish\, and fail if the task fails\. Before\, the module reported a change when the API accepted the request\, also if the task failed later \([https\://github\.com/ansible\-collections/community\.proxmox/issues/196](https\://github\.com/ansible\-collections/community\.proxmox/issues/196)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/544](https\://github\.com/ansible\-collections/community\.proxmox/pull/544)\)\.
* proxmox\_cluster\_ha\_rules \- pass the <code>affinity</code> option to the Proxmox API for rules of type <code>node\-affinity</code>\. Previously it was silently ignored\, so <code>affinity\=negative</code> created or kept a positive node affinity rule\, which pins the HA resources to the given nodes instead of keeping them away from them \([https\://github\.com/ansible\-collections/community\.proxmox/issues/556](https\://github\.com/ansible\-collections/community\.proxmox/issues/556)\)\.
* proxmox\_kvm \- fail as soon as a Proxmox VE task \(for example a clone\) stops with an error\, instead of waiting until <code>timeout</code> and reporting a timeout \([https\://github\.com/ansible\-collections/community\.proxmox/issues/540](https\://github\.com/ansible\-collections/community\.proxmox/issues/540)\)\.
* proxmox\_kvm \- pass <code>description</code> to the Proxmox VE API when cloning a VM\, instead of silently dropping it \([https\://github\.com/ansible\-collections/community\.proxmox/issues/572](https\://github\.com/ansible\-collections/community\.proxmox/issues/572)\)\.
* proxmox\_kvm \- wait for the template conversion task to finish for <code>state\=template</code>\, so that the next task does not see a VM that is still being converted\, and stop a running VM with <code>force\=true</code> instead of failing with <code>\'ProxmoxKvmAnsible\' object has no attribute \'stop\_instance\'</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/410](https\://github\.com/ansible\-collections/community\.proxmox/issues/410)\)\.
* proxmox\_node \- fix Wake\-on\-LAN via <em class="title-reference">power\_state</em> option always failing \([https\://github\.com/ansible\-collections/community\.proxmox/pull/582](https\://github\.com/ansible\-collections/community\.proxmox/pull/582)\)\.
* proxmox\_pct\_remote connection plugin \- run the whole command in a shell inside the container\. Before\, shell syntax such as <code>\;</code>\, <code>\&\&</code> or <code>\|</code> in a command \(for example a <code>raw</code> task without <code>executable</code>\) was parsed by the shell on the Proxmox node\, so everything after the first command ran on the node instead of in the container \([https\://github\.com/ansible\-collections/community\.proxmox/issues/583](https\://github\.com/ansible\-collections/community\.proxmox/issues/583)\)\.
* proxmox\_snap \- report <code>changed\=true</code> in check mode when a snapshot would be created or removed\, instead of <code>changed\=false</code> with a \"would be created\" or \"would be removed\" message\.
* proxmox\_storage \- do not report a change with <code>update\=true</code> when the API returns <code>content</code> or <code>nodes</code> in a different order than the task lists them\.
* proxmox\_storage \- in check mode\, build the <code>after</code> side of the diff from the current storage with the pending update applied\, so properties set by Proxmox \(such as <code>shared</code> on NFS storages\) are no longer shown as removed\, and a storage that would be deleted shows as <code>None</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/586](https\://github\.com/ansible\-collections/community\.proxmox/issues/586)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/587](https\://github\.com/ansible\-collections/community\.proxmox/pull/587)\)\.
* proxmox\_tasks\_info \- do not set <code>failed\=true</code> on tasks that ended with <code>WARNINGS\: \<count\></code>\.
* proxmox\_template \- store an uploaded file under the name given in <code>template</code> instead of always using the file name of <code>src</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/507](https\://github\.com/ansible\-collections/community\.proxmox/issues/507)\)\.
* proxmox\_user \- avoid early exit before handling user\'s password \([https\://github\.com/ansible\-collections/community\.proxmox/pull/516](https\://github\.com/ansible\-collections/community\.proxmox/pull/516)\)\.
* proxmox\_user \- compare <code>groups</code> regardless of order\, so a user whose groups are listed in another order than the API returns them is no longer updated and reported as changed on every run\.
* proxmox\_user \- do not delete the API tokens of an existing user when the <code>tokens</code> option is not set\. Use <code>tokens</code> with an empty list to remove all tokens \([https\://github\.com/ansible\-collections/community\.proxmox/issues/594](https\://github\.com/ansible\-collections/community\.proxmox/issues/594)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/595](https\://github\.com/ansible\-collections/community\.proxmox/pull/595)\)\.
* proxmox\_vm\_info \- return the network information of running guests again when <code>network\=true</code> is used without <code>config</code>\; since 2\.1\.0 it was only returned together with the configuration \([https\://github\.com/ansible\-collections/community\.proxmox/issues/560](https\://github\.com/ansible\-collections/community\.proxmox/issues/560)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/563](https\://github\.com/ansible\-collections/community\.proxmox/pull/563)\)\.

<a id="new-modules"></a>
### New Modules

* community\.proxmox\.proxmox\_ceph\_init \- Initialize a Ceph cluster on a Proxmox VE node\.

<a id="v2-1-0"></a>
## v2\.1\.0

<a id="release-summary-1"></a>
### Release Summary

See [https\://github\.com/ansible\-collections/community\.proxmox/blob/main/CHANGELOG\.rst](https\://github\.com/ansible\-collections/community\.proxmox/blob/main/CHANGELOG\.rst) for all changes\.

<a id="minor-changes-1"></a>
### Minor Changes

* inventory \- allow to customize generated ansible\_hostname \([https\://github\.com/ansible\-collections/community\.proxmox/pull/471](https\://github\.com/ansible\-collections/community\.proxmox/pull/471)\)\.
* inventory plugin \- add api\_timeout option for Proxmox API requests and keep hosts in inventory when optional LXC/QEMU fact gathering fails \([https\://github\.com/ansible\-collections/community\.proxmox/pull/257](https\://github\.com/ansible\-collections/community\.proxmox/pull/257)\)\.
* inventory plugin \- add exclude\_vms option \([https\://github\.com/ansible\-collections/community\.proxmox/pull/257](https\://github\.com/ansible\-collections/community\.proxmox/pull/257)\)\.
* inventory plugin \- add facts\_concurrency option for concurrent LXC/QEMU fact gathering \([https\://github\.com/ansible\-collections/community\.proxmox/pull/257](https\://github\.com/ansible\-collections/community\.proxmox/pull/257)\)\.
* inventory plugin \- fetch QEMU and LXC inventory records from /api2/json/cluster/resources\?type\=vm instead of querying every online node \([https\://github\.com/ansible\-collections/community\.proxmox/pull/257](https\://github\.com/ansible\-collections/community\.proxmox/pull/257)\)\.
* inventory plugin \- fetch nodes from /api2/json/cluster/status instead of /api2/json/nodes \([https\://github\.com/ansible\-collections/community\.proxmox/pull/257](https\://github\.com/ansible\-collections/community\.proxmox/pull/257)\)\.
* proxmox \- add <code>mount\_devices</code> option to allow mounting passthrough devices for LXC containers\. Note that Proxmox currently requires [root\@pam](mailto\:root\@pam) password login to manage passthrough devices \([https\://github\.com/ansible\-collections/community\.proxmox/pull/506](https\://github\.com/ansible\-collections/community\.proxmox/pull/506)\)\.
* proxmox \- make <code>api\_host</code> optional to support <code>local</code> backend \([https\://github\.com/ansible\-collections/community\.proxmox/pull/349](https\://github\.com/ansible\-collections/community\.proxmox/pull/349)\)\.
* proxmox \- make <code>api\_user</code> optional and default to <code>root\@pam</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/349](https\://github\.com/ansible\-collections/community\.proxmox/pull/349)\)\.
* proxmox \- use <code>local</code> backend if no <code>api\_host</code> is specified \([https\://github\.com/ansible\-collections/community\.proxmox/pull/349](https\://github\.com/ansible\-collections/community\.proxmox/pull/349)\)\.
* proxmox\_ceph\_pool \- add <code>application</code> parameter to configure Ceph pool profile \(<code>rbd</code>\, <code>cephfs</code>\, <code>rgw</code>\)\, defaulting to <code>rbd</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/523](https\://github\.com/ansible\-collections/community\.proxmox/issues/523)\)\.
* proxmox\_cluster \- add support for optional <code>nodeid</code> parameter during cluster creation and join operations\.
* proxmox\_cluster\_firewall \- rename to proxmox\_cluster\_firewall\_options \([https\://github\.com/ansible\-collections/community\.proxmox/issues/450](https\://github\.com/ansible\-collections/community\.proxmox/issues/450)\)\.
* proxmox\_domain \- add <code>openid\_audiences</code> parameter introduced in Proxmox VE 9\.2 \([https\://github\.com/ansible\-collections/community\.proxmox/pull/437](https\://github\.com/ansible\-collections/community\.proxmox/pull/437)\)\.
* proxmox\_kvm \- add <code>allow\_ksm</code> parameter to control the Proxmox VE <code>allow\-ksm</code> QEMU option\.
* proxmox\_nic \- increase max queues to 64 \([https\://github\.com/ansible\-collections/community\.proxmox/pull/468](https\://github\.com/ansible\-collections/community\.proxmox/pull/468)\)\.
* proxmox\_node\_firewall \- rename to proxmox\_node\_firewall\_options \([https\://github\.com/ansible\-collections/community\.proxmox/issues/450](https\://github\.com/ansible\-collections/community\.proxmox/issues/450)\)\.
* proxmox\_node\_firewall\_info \- rename to proxmox\_node\_firewall\_options\_info \([https\://github\.com/ansible\-collections/community\.proxmox/issues/450](https\://github\.com/ansible\-collections/community\.proxmox/issues/450)\)\.
* proxmox\_pct\_remote connection plugin \- the <code>password</code> and <code>token\_secret</code> options are now marked as <code>secret\=true</code> for ansible\-core 2\.22\+\'s secret masking \([https\://github\.com/ansible\-collections/community\.proxmox/pull/535](https\://github\.com/ansible\-collections/community\.proxmox/pull/535)\)\.
* proxmox\_pct\_remote connection plugin \- the <code>password</code> option is now marked as <code>secret\=true</code> for ansible\-core 2\.22\+\'s secret masking \([https\://github\.com/ansible\-collections/community\.proxmox/pull/535](https\://github\.com/ansible\-collections/community\.proxmox/pull/535)\)\.
* proxmox\_pool\_member \- add <code>allow\_move</code> parameter to allow adding a guest even if already in another pool \([https\://github\.com/ansible\-collections/community\.proxmox/pull/467](https\://github\.com/ansible\-collections/community\.proxmox/pull/467)\)\.
* proxmox\_qemu\_api \- adds extra debug logging \(exceptions\) when trying to connect to guest agent \([https\://github\.com/ansible\-collections/community\.proxmox/pull/460](https\://github\.com/ansible\-collections/community\.proxmox/pull/460)\)\.
* proxmox\_qemu\_api connection plugin \- the <code>api\_password</code> and <code>api\_token\_secret</code> options are now marked as <code>secret\=true</code> for ansible\-core 2\.22\+\'s secret masking \([https\://github\.com/ansible\-collections/community\.proxmox/pull/535](https\://github\.com/ansible\-collections/community\.proxmox/pull/535)\)\.
* proxmox\_storage \- add  common storage properties <code>shared</code>\, <code>prune\_backups</code>\, <code>format</code> and <code>preallocation</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/476](https\://github\.com/ansible\-collections/community\.proxmox/pull/476)\)\.
* proxmox\_storage \- add diff mode functionality \([https\://github\.com/ansible\-collections/community\.proxmox/pull/476](https\://github\.com/ansible\-collections/community\.proxmox/pull/476)\)\.
* proxmox\_storage \- add support for <code>btrfs</code>\, <code>esxi</code>\, <code>iscsidirect</code> and <code>zfs</code> storage types \([https\://github\.com/ansible\-collections/community\.proxmox/pull/476](https\://github\.com/ansible\-collections/community\.proxmox/pull/476)\)\.
* proxmox\_storage \- add support for <code>lvm</code> and  <code>lvm\-thin</code> storage types \([https\://github\.com/ansible\-collections/community\.proxmox/issues/158](https\://github\.com/ansible\-collections/community\.proxmox/issues/158)\)\.
* proxmox\_storage \- add update functionality \([https\://github\.com/ansible\-collections/community\.proxmox/pull/476](https\://github\.com/ansible\-collections/community\.proxmox/pull/476)\)\.

<a id="deprecated-features"></a>
### Deprecated Features

* proxmox\_cluster\_firewall \- add deprecation notice for <code>proxmox\_cluster\_firewall</code> module\. This module will be renamed to <code>proxmox\_cluster\_firewall\_options</code> in 3\.0\.0\.
* proxmox\_cluster\_firewall\_security\_group \- the default of <code>purge\_omitted\_rule\_fields</code> will change from <code>false</code> to <code>true</code> in community\.proxmox 3\.0\.0\. With <code>true</code>\, optional rule fields that are omitted from a <code>rules</code> entry are removed from the existing rule\. Set <code>purge\_omitted\_rule\_fields\=false</code> to keep preserving omitted rule fields in 3\.0\.0 \([https\://github\.com/ansible\-collections/community\.proxmox/issues/278](https\://github\.com/ansible\-collections/community\.proxmox/issues/278)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/527](https\://github\.com/ansible\-collections/community\.proxmox/pull/527)\)\.
* proxmox\_node\_firewall \- add deprecation notice for <code>proxmox\_node\_firewall</code> module\. This module will be renamed to <code>proxmox\_node\_firewall\_options</code> in 3\.0\.0\.
* proxmox\_node\_firewall\_info \- add deprecation notice for <code>proxmox\_node\_firewall\_info</code> module\. This module will be renamed to <code>proxmox\_node\_firewall\_options\_info</code> in 3\.0\.0\.

<a id="bugfixes-1"></a>
### Bugfixes

* All modules \- support both API token authentication formats\: <code>api\_token\_id\: username\@realm\!tokenid</code> \(recommended\) and <code>api\_user\: username\@realm</code> with <code>api\_token\_id\: tokenid</code>\. Previously\, the documented format with embedded user in the token ID was not working \([https\://github\.com/ansible\-collections/community\.proxmox/issues/475](https\://github\.com/ansible\-collections/community\.proxmox/issues/475)\)\.
* proxmox \- delegate <code>mount\_devices\[\]\.mode</code> validation to the Proxmox API\, allowing the API\-required four\-digit octal format such as <code>0666</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/533](https\://github\.com/ansible\-collections/community\.proxmox/issues/533)\)\.
* proxmox \- do not send <code>cmode</code> on LXC container update when it is set to the <code>default</code> sentinel value \(PVE rejects the literal value\, same as was already handled on instance creation\)\.
* proxmox \- fix default value for <code>cmode</code> parameter \([https\://github\.com/ansible\-collections/community\.proxmox/pull/440](https\://github\.com/ansible\-collections/community\.proxmox/pull/440)\)\.
* proxmox \- omit path parameters from LXC configuration update payloads and serialize tags as a semicolon\-separated string\, fixing updates with the local backend \([https\://github\.com/ansible\-collections/community\.proxmox/issues/513](https\://github\.com/ansible\-collections/community\.proxmox/issues/513)\)\.
* proxmox inventory \- fetch pool members via the <code>GET /pools\?poolid\=\<id\></code> query form instead of the deprecated <code>GET /pools/\{poolid\}</code> path form\, which returned a 501 error and aborted inventory parsing for nested pool IDs \(poolid containing a slash\, e\.g\. <code>parent/child</code>\) introduced in Proxmox VE 8\.1 \([https\://github\.com/ansible\-collections/community\.proxmox/issues/472](https\://github\.com/ansible\-collections/community\.proxmox/issues/472)\)\.
* proxmox inventory \- pass <code>verify</code> explicitly on HTTP requests so <code>validate\_certs\: false</code> is honored when <code>REQUESTS\_CA\_BUNDLE</code> is set \(regression when only <code>session\.verify</code> was used\) \([https\://github\.com/ansible\-collections/community\.proxmox/pull/491](https\://github\.com/ansible\-collections/community\.proxmox/pull/491)\)\.
* proxmox\_ceph\_pool \- change <em class="title-reference">target\_size\_ratio</em> parameter type from <em class="title-reference">int</em> to <em class="title-reference">float</em> to match Ceph and Proxmox VE API schema \([https\://github\.com/ansible\-collections/community\.proxmox/issues/524](https\://github\.com/ansible\-collections/community\.proxmox/issues/524)\)\.
* proxmox\_cluster\_firewall\_security\_group \- a rule entry with <code>iface</code> set to an empty string no longer fails to update an existing rule \([https\://github\.com/ansible\-collections/community\.proxmox/pull/537](https\://github\.com/ansible\-collections/community\.proxmox/pull/537)\)\.
* proxmox\_disk module \- Ensure proper update handling of disks with an incomplete value set within proxmoxs configuration layer\. In particular freshly imported  disks from ESX\. \([https\://github\.com/ansible\-collections/community\.proxmox/pull/531](https\://github\.com/ansible\-collections/community\.proxmox/pull/531)\)
* proxmox\_domain \- ignore immutable fields \(<code>type</code> and <code>username\-claim</code>\) when updating existing realms \([https\://github\.com/ansible\-collections/community\.proxmox/issues/448](https\://github\.com/ansible\-collections/community\.proxmox/issues/448)\)\.
* proxmox\_firewall \- fail on ipset entries that combine an IPv4 address with the IPv6 host prefix <code>/128</code> instead of silently treating them as the plain IPv4 address\. Proxmox rejects such entries as well \([https\://github\.com/ansible\-collections/community\.proxmox/pull/530](https\://github\.com/ansible\-collections/community\.proxmox/pull/530)\)\.
* proxmox\_firewall \- fix updating a rule when more than one field differs\, which queued the rule multiple times and failed \([https\://github\.com/ansible\-collections/community\.proxmox/pull/493](https\://github\.com/ansible\-collections/community\.proxmox/pull/493)\)\.
* proxmox\_firewall \- keep the prefix of IPv6 <code>/32</code> networks such as <code>2001\:db8\:\:/32</code> in ipsets instead of normalizing them to the single address <code>2001\:db8\:\:/128</code>\. This also fixes <code>state\=absent</code> not removing such a network from an ipset \([https\://github\.com/ansible\-collections/community\.proxmox/pull/530](https\://github\.com/ansible\-collections/community\.proxmox/pull/530)\)\.
* proxmox\_firewall \- omit unsupported \"pos\" API parameter \([https\://github\.com/ansible\-collections/community\.proxmox/issues/485](https\://github\.com/ansible\-collections/community\.proxmox/issues/485)\)\.
* proxmox\_firewall\_info \- skip aliases and ipsets API calls for firewall for node\, vnet and group \([https\://github\.com/ansible\-collections/community\.proxmox/pull/485](https\://github\.com/ansible\-collections/community\.proxmox/pull/485)\)\.
* proxmox\_node\_firewall\_options \- apply <code>state\=disabled</code> on a node whose <code>host\.fw</code> does not set <code>enable</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/511](https\://github\.com/ansible\-collections/community\.proxmox/issues/511)\)\.
* proxmox\_node\_firewall\_options\_info \- report <code>enabled</code> as <code>true</code> for a node whose <code>host\.fw</code> does not set <code>enable</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/511](https\://github\.com/ansible\-collections/community\.proxmox/issues/511)\)\.
* proxmox\_node\_info \- skip node <code>network</code> and <code>version</code> info when node is offline to prevent errors \([https\://github\.com/ansible\-collections/community\.proxmox/issues/453](https\://github\.com/ansible\-collections/community\.proxmox/issues/453)\)\.
* proxmox\_pct\_remote connection plugin \- restore the <code>\_raise\_paramiko\_connect\_exception</code> helper that was referenced but not defined after a refactor\, so unexpected SSH connection errors \(connection refused\, timeouts\) are reported as <code>AnsibleConnectionFailure</code> with the real error message instead of crashing with <code>AttributeError</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/477](https\://github\.com/ansible\-collections/community\.proxmox/issues/477)\)\.
* proxmox\_pool\_member \- fix incorrect type when adding members \([https\://github\.com/ansible\-collections/community\.proxmox/issues/459](https\://github\.com/ansible\-collections/community\.proxmox/issues/459)\)\.
* proxmox\_pool\_member \- fix support adding and removing in one execution in <code>exclusive</code> mode \([https\://github\.com/ansible\-collections/community\.proxmox/pull/467](https\://github\.com/ansible\-collections/community\.proxmox/pull/467)\)\.
* proxmox\_qemu\_api connection plugin \- export <code>HOME</code> for every command executed through the QEMU guest agent\, which starts processes without a login environment\. With <code>HOME</code> unset\, POSIX sh left <code>\~</code> unexpanded\, breaking ansible\-core\'s remote tmpdir discovery and causing <code>copy</code>\, <code>template</code> and module payload transfers to fail after creating a literal <code>/\~</code> directory on the guest \([https\://github\.com/ansible\-collections/community\.proxmox/issues/461](https\://github\.com/ansible\-collections/community\.proxmox/issues/461)\)\.
* proxmox\_template \- fix error if <code>api\_host</code> and upload target <em class="title-reference">node</em> are not the same \([https\://github\.com/ansible\-collections/community\.proxmox/issues/222](https\://github\.com/ansible\-collections/community\.proxmox/issues/222)\)\.
* proxmox\_user \- allow password change with e\.g\. local backend \([https\://github\.com/ansible\-collections/community\.proxmox/issues/482](https\://github\.com/ansible\-collections/community\.proxmox/issues/482)\)\.
* proxmox\_user \- ignore <code>password</code> parameter when updating an existing user using API Token authentication \([https\://github\.com/ansible\-collections/community\.proxmox/issues/451](https\://github\.com/ansible\-collections/community\.proxmox/issues/451)\)\.
* proxmox\_user \- omit unknown API parameter \([https\://github\.com/ansible\-collections/community\.proxmox/issues/481](https\://github\.com/ansible\-collections/community\.proxmox/issues/481)\)\.
* proxmox\_user \- report changed in check mode when deleting user \([https\://github\.com/ansible\-collections/community\.proxmox/pull/515](https\://github\.com/ansible\-collections/community\.proxmox/pull/515)\)\.
* proxmox\_vm\_info \- ignore errors when retrieving VM network info if the QEMU guest agent is not running \([https\://github\.com/ansible\-collections/community\.proxmox/pull/507](https\://github\.com/ansible\-collections/community\.proxmox/pull/507)\)\.
* proxmox\_vm\_info \- skip VM network info when VM is stopped \([https\://github\.com/ansible\-collections/community\.proxmox/pull/504](https\://github\.com/ansible\-collections/community\.proxmox/pull/504)\)\.

<a id="new-modules-1"></a>
### New Modules

* community\.proxmox\.proxmox\_cluster\_firewall\_security\_group \- Cluster firewall security group management for Proxmox VE\.

<a id="v2-0-0"></a>
## v2\.0\.0

<a id="release-summary-2"></a>
### Release Summary

This is the major release of the <code>community\.proxmox</code> collection\.
This changelog contains all changes to the modules and plugins in this collection
that have been made after the previous release\.

Please note that this version of the collection now requires proxmoxer 2\.3\.0 or higher\.

<a id="minor-changes-2"></a>
### Minor Changes

* proxmox \- add <code>destroy\_unreferenced\_disks</code> parameter \([https\://github\.com/ansible\-collections/community\.proxmox/pull/422](https\://github\.com/ansible\-collections/community\.proxmox/pull/422)\)\.
* proxmox \- add <code>totp</code> authentification support \([https\://github\.com/ansible\-collections/community\.proxmox/pull/265](https\://github\.com/ansible\-collections/community\.proxmox/pull/265)\)\.
* proxmox \- add a new helper <em class="title-reference">create\_proxmox\_module\(\)</em> which adds generic auth args and constraints\, and merges in the module\-specific args and options \([https\://github\.com/ansible\-collections/community\.proxmox/pull/289](https\://github\.com/ansible\-collections/community\.proxmox/pull/289)\)\.
* proxmox \- adds <code>cmode</code> parameter for supporting console modes \([https\://github\.com/ansible\-collections/community\.proxmox/pull/420](https\://github\.com/ansible\-collections/community\.proxmox/pull/420)  / issue [https\://github\.com/ansible\-collections/community\.proxmox/issues/65](https\://github\.com/ansible\-collections/community\.proxmox/issues/65)\)\.
* proxmox \- update <code>proxmoxer</code> required dependencies to <code>\>\=2\.3</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/265](https\://github\.com/ansible\-collections/community\.proxmox/pull/265)\)\.
* proxmox inventory \- add <code>templates</code> group to the inventory \([https\://github\.com/ansible\-collections/community\.proxmox/pull/399](https\://github\.com/ansible\-collections/community\.proxmox/pull/399)\)\.
* proxmox\_acme\_account \- set <code>no\_log</code> on sensitive value <code>eab\_kid</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/418](https\://github\.com/ansible\-collections/community\.proxmox/pull/418)\)\.
* proxmox\_kvm \- add <code>destroy\_unreferenced\_disks</code> parameter \([https\://github\.com/ansible\-collections/community\.proxmox/pull/422](https\://github\.com/ansible\-collections/community\.proxmox/pull/422)\)\.
* proxmox\_kvm \- add qemu parameter <code>spice\_enhancements</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/324](https\://github\.com/ansible\-collections/community\.proxmox/pull/324)\)\.
* proxmox\_kvm \- add qemu parameter <code>virtiofs</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/336](https\://github\.com/ansible\-collections/community\.proxmox/pull/336)\)\.
* proxmox\_node \- add alias <code>certificate\_file\_path</code> for <code>cert</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/331](https\://github\.com/ansible\-collections/community\.proxmox/pull/331)\)\.
* proxmox\_node \- add alias <code>node</code> for <code>node\_name</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/331](https\://github\.com/ansible\-collections/community\.proxmox/pull/331)\)\.
* proxmox\_node \- add alias <code>private\_key\_file\_path</code> for <code>key</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/331](https\://github\.com/ansible\-collections/community\.proxmox/pull/331)\)\.
* proxmox\_node \- add new parameter <code>certificate</code> to pass raw PEM encoded certificate \([https\://github\.com/ansible\-collections/community\.proxmox/pull/331](https\://github\.com/ansible\-collections/community\.proxmox/pull/331)\)\.
* proxmox\_node \- add new parameter <code>private\_key</code> to pass raw PEM encoded private key \([https\://github\.com/ansible\-collections/community\.proxmox/pull/331](https\://github\.com/ansible\-collections/community\.proxmox/pull/331)\)\.
* proxmox\_storage \- Add support for RBD \(RADOS Block Device\) storage \([https\://github\.com/ansible\-collections/community\.proxmox/issues/329](https\://github\.com/ansible\-collections/community\.proxmox/issues/329)\)\.
* proxmox\_storage \- add <code>preallocation</code> parameter on <code>cifs</code> storage backend \([https\://github\.com/ansible\-collections/community\.proxmox/pull/386](https\://github\.com/ansible\-collections/community\.proxmox/pull/386)\)\.
* proxmox\_storage \- add <code>preallocation</code> parameter on <code>nfs</code> storage backend \([https\://github\.com/ansible\-collections/community\.proxmox/pull/390](https\://github\.com/ansible\-collections/community\.proxmox/pull/390)\)\.
* proxmox\_storage \- add <code>snapshot\_as\_volume\_chain</code> parameter on <code>cifs</code> storage backend \([https\://github\.com/ansible\-collections/community\.proxmox/pull/387](https\://github\.com/ansible\-collections/community\.proxmox/pull/387)\)\.
* proxmox\_storage \- add alias <code>subdirectory</code> for <code>subdir</code> on cifs backend \([https\://github\.com/ansible\-collections/community\.proxmox/pull/388](https\://github\.com/ansible\-collections/community\.proxmox/pull/388)\)\.
* proxmox\_storage \- add support of <code>encryption\_key</code> on <code>pbs</code> storage backend \([https\://github\.com/ansible\-collections/community\.proxmox/pull/389](https\://github\.com/ansible\-collections/community\.proxmox/pull/389)\)\.
* proxmox\_storage \- enhanced error handling and parameters validation \([https\://github\.com/ansible\-collections/community\.proxmox/pull/305](https\://github\.com/ansible\-collections/community\.proxmox/pull/305)\)\.
* proxmox\_storage \- the parameter <code>state</code> now has a default value of <code>present</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/305](https\://github\.com/ansible\-collections/community\.proxmox/pull/305)\)\.
* proxmox\_storage \- when <code>state\=present</code> parameters <code>content</code> and <code>nodes</code> are now not required \([https\://github\.com/ansible\-collections/community\.proxmox/pull/315](https\://github\.com/ansible\-collections/community\.proxmox/pull/315)\)\.

<a id="breaking-changes--porting-guide"></a>
### Breaking Changes / Porting Guide

* proxmox\_pool\_member \- move <em class="title-reference">member</em> parameter to a <em class="title-reference">members</em> list to manage multiple pool members at once\. Add a new <em class="title-reference">exclusive</em> parameter to switch between full and incremental mode \([https\://github\.com/ansible\-collections/community\.proxmox/pull/373](https\://github\.com/ansible\-collections/community\.proxmox/pull/373) / issue [https\://github\.com/ansible\-collections/community\.proxmox/issues/320](https\://github\.com/ansible\-collections/community\.proxmox/issues/320)\)\.

<a id="bugfixes-2"></a>
### Bugfixes

* proxmox \- fix <code>tags</code> always being reported as changed on LXC container updates because the list value was compared against Proxmox\'s semicolon\-delimited string form \([https\://github\.com/ansible\-collections/community\.proxmox/pull/415](https\://github\.com/ansible\-collections/community\.proxmox/pull/415)\)\.
* proxmox modules \- fix calls to <code>get\_storages\(\)</code> to use the correct keyword argument \([https\://github\.com/ansible\-collections/community\.proxmox/pull/401](https\://github\.com/ansible\-collections/community\.proxmox/pull/401)\)\.
* proxmox\_cluster\_firewall \- error message for invalid log\_ratelimit\.rate parameter \([https\://github\.com/ansible\-collections/community\.proxmox/pull/340](https\://github\.com/ansible\-collections/community\.proxmox/pull/340)\)\.
* proxmox\_disk \- add support for efidisk and tpmstate disk bus types which previously caused module failure with \"Unsupported disk bus\" error \([https\://github\.com/ansible\-collections/community\.proxmox/pull/319](https\://github\.com/ansible\-collections/community\.proxmox/pull/319)\)\.
* proxmox\_firewall\_info \- add none guard on get\_ip\_sets to prevent crash with <code>\'NoneType\' object has no attribute \'ipset\'</code> when using <code>level\=group</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/430](https\://github\.com/ansible\-collections/community\.proxmox/issues/430)\)\.
* proxmox\_pool \- member retrieval \([https\://github\.com/ansible\-collections/community\.proxmox/pull/412](https\://github\.com/ansible\-collections/community\.proxmox/pull/412)\)\.
* proxmox\_pool \- support nested pool \([https\://github\.com/ansible\-collections/community\.proxmox/pull/316](https\://github\.com/ansible\-collections/community\.proxmox/pull/316)\)\.
* proxmox\_pool\_member \- fix pool membership operations failing for nested pool IDs \([https\://github\.com/ansible\-collections/community\.proxmox/pull/428](https\://github\.com/ansible\-collections/community\.proxmox/pull/428)\)\.
* proxmox\_pool\_member \- fix pool membership update \([https\://github\.com/ansible\-collections/community\.proxmox/pull/428](https\://github\.com/ansible\-collections/community\.proxmox/pull/428)\)\.
* proxmox\_pool\_member \- fix usage of storage member \([https\://github\.com/ansible\-collections/community\.proxmox/pull/411](https\://github\.com/ansible\-collections/community\.proxmox/pull/411)\)\.
* proxmox\_pool\_member \- member retrieval \([https\://github\.com/ansible\-collections/community\.proxmox/pull/412](https\://github\.com/ansible\-collections/community\.proxmox/pull/412)\)\.
* proxmox\_snap \- fail the task when a given snapname does not exist instead of exiting \([https\://github\.com/ansible\-collections/community\.proxmox/pull/365](https\://github\.com/ansible\-collections/community\.proxmox/pull/365)\)\.
* proxmox\_storage \- backend <code>cephfs</code>\, <code>dir</code> and <code>zfspool</code> doesn\'t requires <code>content</code> parameter \([https\://github\.com/ansible\-collections/community\.proxmox/pull/315](https\://github\.com/ansible\-collections/community\.proxmox/pull/315)\)\.
* proxmox\_storage \- the parameter <code>client\_keyring</code> was ignored \([https\://github\.com/ansible\-collections/community\.proxmox/pull/305](https\://github\.com/ansible\-collections/community\.proxmox/pull/305)\)\.
* proxmox\_storage \- the parameter <code>fs\_name</code> was ignored \([https\://github\.com/ansible\-collections/community\.proxmox/pull/305](https\://github\.com/ansible\-collections/community\.proxmox/pull/305)\)\.
* proxmox\_storage \- the parameter <code>state</code> was optional and without default value \([https\://github\.com/ansible\-collections/community\.proxmox/pull/305](https\://github\.com/ansible\-collections/community\.proxmox/pull/305)\)\.

<a id="new-plugins"></a>
### New Plugins

<a id="connection"></a>
#### Connection

* community\.proxmox\.proxmox\_qemu\_api \- Connect to QEMU VMs via the Proxmox guest agent API\.

<a id="new-modules-2"></a>
### New Modules

* community\.proxmox\.proxmox\_acme\_account \- Manages an ACME account\.
* community\.proxmox\.proxmox\_acme\_account\_info \- Retrieves information about a specific ACME account\.
* community\.proxmox\.proxmox\_acme\_accounts\_info \- Retrieves the list of ACME accounts\.
* community\.proxmox\.proxmox\_acme\_certificate \- Manages ACME SSL certificates for Proxmox VE nodes\.
* community\.proxmox\.proxmox\_acme\_certificates\_info \- Retrieves the list of certificates on a Proxmox VE node\.
* community\.proxmox\.proxmox\_acme\_plugin\_dns \- Manage ACME DNS plugins on a Proxmox VE\.
* community\.proxmox\.proxmox\_acme\_plugin\_info \- Retrieves a single ACME plugin\.
* community\.proxmox\.proxmox\_acme\_plugins\_info \- Retrieves the list of ACME plugins\.
* community\.proxmox\.proxmox\_ceph\_pool \- Manage Ceph Pool\.
* community\.proxmox\.proxmox\_cluster\_ha\_rules\_info \- Retrieve Proxmox VE HA rules\.
* community\.proxmox\.proxmox\_domain \- Manage authentication realms\.
* community\.proxmox\.proxmox\_domain\_sync \- Sync realms\.

<a id="v1-6-0"></a>
## v1\.6\.0

<a id="release-summary-3"></a>
### Release Summary

This is the minor release of the <code>community\.proxmox</code> collection\.
This changelog contains all changes to the modules and plugins in this collection
that have been made after the previous release\.

<a id="major-changes"></a>
### Major Changes

* proxmox \- Add ca\_path option to specify a ca\-certificate for tls validation \([https\://github\.com/ansible\-collections/community\.proxmox/pull/256](https\://github\.com/ansible\-collections/community\.proxmox/pull/256)\)\.

<a id="minor-changes-3"></a>
### Minor Changes

* inventory plugin \- add want\_post\_filtering\_facts to delay fact gathering until filtering has completed \([https\://github\.com/ansible\-collections/community\.proxmox/pull/261](https\://github\.com/ansible\-collections/community\.proxmox/pull/261)\)\.
* proxmox \- Add api\_timeout option for all modules \([https\://github\.com/ansible\-collections/community\.proxmox/pull/253](https\://github\.com/ansible\-collections/community\.proxmox/pull/253)\)\.
* proxmox \- set <code>state</code> as not <code>required</code> and set default value <code>present</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/292](https\://github\.com/ansible\-collections/community\.proxmox/pull/292)\)\.
* proxmox\_role \- add role\'s privs on the return data \([https\://github\.com/ansible\-collections/community\.proxmox/pull/283](https\://github\.com/ansible\-collections/community\.proxmox/pull/283)\)\.
* proxmox\_storage \- Add support for ZFS thin\-provisioning \([https\://github\.com/ansible\-collections/community\.proxmox/pull/265](https\://github\.com/ansible\-collections/community\.proxmox/pull/265)\)\.
* proxmox\_storage \- Add the option namespace for PBS storage \([https\://github\.com/ansible\-collections/community\.proxmox/pull/282](https\://github\.com/ansible\-collections/community\.proxmox/pull/282)\)
* proxmox\_storage \- refactor the validation of storage options \([https\://github\.com/ansible\-collections/community\.proxmox/pull/266](https\://github\.com/ansible\-collections/community\.proxmox/pull/266)\)\.
* proxmox\_storage\_contents\_info \- Add support for content type <code>import</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/260](https\://github\.com/ansible\-collections/community\.proxmox/pull/260)\)\.
* proxmox\_zone\, proxmox\_vnet\, proxmox\_subnet \- make sdn modules compatible with pve8 \([https\://github\.com/ansible\-collections/community\.proxmox/pull/254](https\://github\.com/ansible\-collections/community\.proxmox/pull/254)\)\.

<a id="deprecated-features-1"></a>
### Deprecated Features

* proxmox \- Certificate verification default changes from <code>false</code> to <code>true</code> with version 2\.0\.0 \([https\://github\.com/ansible\-collections/community\.proxmox/pull/256](https\://github\.com/ansible\-collections/community\.proxmox/pull/256)\)\.

<a id="bugfixes-3"></a>
### Bugfixes

* proxmox\_cluster \- make cluster join idempotent \([https\://github\.com/ansible\-collections/community\.proxmox/pull/244](https\://github\.com/ansible\-collections/community\.proxmox/pull/244)\)\.
* proxmox\_disk \- make none iso disk idempotent \([https\://github\.com/ansible\-collections/community\.proxmox/pull/288](https\://github\.com/ansible\-collections/community\.proxmox/pull/288)\)\.
* proxmox\_firewall \- Enable ipsets on vm level and fix bugs regarding the cidr notation the proxmox api expects \([https\://github\.com/ansible\-collections/community\.proxmox/pull/248](https\://github\.com/ansible\-collections/community\.proxmox/pull/248)\)\.
* proxmox\_role \- when privs is omitted\, keep existing role privileges unchanged instead of treating it as no privileges \([https\://github\.com/ansible\-collections/community\.proxmox/pull/284](https\://github\.com/ansible\-collections/community\.proxmox/pull/284)\)\.

<a id="new-modules-3"></a>
### New Modules

* community\.proxmox\.proxmox\_role \- Role management for Proxmox VE cluster\.

<a id="v1-5-0"></a>
## v1\.5\.0

<a id="release-summary-4"></a>
### Release Summary

This is the minor release of the <code>community\.proxmox</code> collection\.
This changelog contains all changes to the modules and plugins in this collection
that have been made after the previous release\.

<a id="minor-changes-4"></a>
### Minor Changes

* inventory plugin\, plugin\_utils \- replace deprecated <code>ansible\.module\_utils\.common\.\_collections\_compat</code> imports with <code>collections\.abc</code> from the Python standard library \([https\://github\.com/ansible\-collections/community\.proxmox/issues/241](https\://github\.com/ansible\-collections/community\.proxmox/issues/241)\)\.
* proxmox \- change disk size units to GiB \([https\://github\.com/ansible\-collections/community\.proxmox/pull/236](https\://github\.com/ansible\-collections/community\.proxmox/pull/236)\)\.
* proxmox\_disk \- change disk size units to GiB \([https\://github\.com/ansible\-collections/community\.proxmox/pull/236](https\://github\.com/ansible\-collections/community\.proxmox/pull/236)\)\.
* proxmox\_kvm \- add option to migrate local disks as well \([https\://github\.com/ansible\-collections/community\.proxmox/pull/240](https\://github\.com/ansible\-collections/community\.proxmox/pull/240)\)\.
* proxmox\_kvm \- change disk size units to GiB \([https\://github\.com/ansible\-collections/community\.proxmox/pull/236](https\://github\.com/ansible\-collections/community\.proxmox/pull/236)\)\.
* proxmox\_node\_info \- add information on node network interfaces to node information output \([https\://github\.com/ansible\-collections/community\.proxmox/pull/220](https\://github\.com/ansible\-collections/community\.proxmox/pull/220)\)\.
* proxmox\_node\_info \- add information on node\'s PVE version \([https\://github\.com/ansible\-collections/community\.proxmox/pull/225](https\://github\.com/ansible\-collections/community\.proxmox/pull/225)\)\.
* proxmox\_snap\_info \- Adds a new module to list snapshots or a specific snapshot for VM or container \([https\://github\.com/ansible\-collections/community\.proxmox/issues/229](https\://github\.com/ansible\-collections/community\.proxmox/issues/229)\)\.
* proxmox\_storage \- add feature of subdirectory in CIFS share\. \([https\://github\.com/ansible\-collections/community\.proxmox/pull/214](https\://github\.com/ansible\-collections/community\.proxmox/pull/214)\)\.
* proxmox\_storage \- fix passing nfs\_options to API payload \([https\://github\.com/ansible\-collections/community\.proxmox/issues/203](https\://github\.com/ansible\-collections/community\.proxmox/issues/203)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/221](https\://github\.com/ansible\-collections/community\.proxmox/pull/221)\)\.
* proxmox\_storage \- fixed CIFS authentication by sending username and password parameters to proxmoxer \([https\://github\.com/ansible\-collections/community\.proxmox/pull/214](https\://github\.com/ansible\-collections/community\.proxmox/pull/214)\)\.

<a id="bugfixes-4"></a>
### Bugfixes

* proxmox all \- add missing timeout parameter to proxmoxer object creation \([https\://github\.com/ansible\-collections/community\.proxmox/pull/218](https\://github\.com/ansible\-collections/community\.proxmox/pull/218)\)\.
* proxmox\_ipam\_info \- fix bug where selecting by vmid did not work \([https\://github\.com/ansible\-collections/community\.proxmox/pull/211](https\://github\.com/ansible\-collections/community\.proxmox/pull/211)\)\.
* proxmox\_zone \- fix validation logic for VXLAN zones to accept either <code>fabric</code> or <code>peers</code> parameter\. Previously\, only <code>fabric</code> was accepted\, but Proxmox VE also supports creating VXLAN zones with a peer address list \([https\://github\.com/ansible\-collections/community\.proxmox/issues/216](https\://github\.com/ansible\-collections/community\.proxmox/issues/216)\)\.
* remove wrong api endpoints and error messages from proxmod\_node certificate management\([https\://github\.com/ansible\-collections/community\.proxmox/pull/232](https\://github\.com/ansible\-collections/community\.proxmox/pull/232)\)\.

<a id="new-modules-4"></a>
### New Modules

* community\.proxmox\.proxmox\_ceph\_mds \- Add or delete Ceph Mds\.
* community\.proxmox\.proxmox\_ceph\_mgr \- Add or delete Ceph Manager\.
* community\.proxmox\.proxmox\_ceph\_mon \- Add or delete Ceph Monitor\.
* community\.proxmox\.proxmox\_sendkey \- Send key presses to a Proxmox VM console\.

<a id="v1-4-0"></a>
## v1\.4\.0

<a id="release-summary-5"></a>
### Release Summary

This is the minor release of the <code>community\.proxmox</code> collection\.
This changelog contains all changes to the modules and plugins in this collection
that have been made after the previous release\.

<a id="minor-changes-5"></a>
### Minor Changes

* proxmox \- Add delete parameter to delete settings \([https\://github\.com/ansible\-collections/community\.proxmox/pull/195](https\://github\.com/ansible\-collections/community\.proxmox/pull/195)\)\.
* proxmox\_cluster \-  Add master\_api\_password for authentication against master node \([https\://github\.com/ansible\-collections/community\.proxmox/pull/140](https\://github\.com/ansible\-collections/community\.proxmox/pull/140)\)\.
* proxmox\_cluster \- added link0 and link1 to join command \([https\://github\.com/ansible\-collections/community\.proxmox/issues/168](https\://github\.com/ansible\-collections/community\.proxmox/issues/168)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/172](https\://github\.com/ansible\-collections/community\.proxmox/pull/172)\)\.
* proxmox\_kvm \- update description of machine parameter in proxmox\_kvm\.py \([https\://github\.com/ansible\-collections/community\.proxmox/pull/186](https\://github\.com/ansible\-collections/community\.proxmox/pull/186)\)
* proxmox\_storage \- added <em class="title-reference">dir</em> and <em class="title-reference">zfspool</em> storage types \([https\://github\.com/ansible\-collections/community\.proxmox/pull/184](https\://github\.com/ansible\-collections/community\.proxmox/pull/184)\)
* proxmox\_tasks\_info \- add source option to specify tasks to consider \([https\://github\.com/ansible\-collections/community\.proxmox/pull/179](https\://github\.com/ansible\-collections/community\.proxmox/pull/179)\)
* proxmox\_template \-  Add \'import\' to allowed content types of proxmox\_template\, so disk images and can be used as disk images on VM creation \([https\://github\.com/ansible\-collections/community\.proxmox/pull/162](https\://github\.com/ansible\-collections/community\.proxmox/pull/162)\)\.

<a id="bugfixes-5"></a>
### Bugfixes

* proxmox inventory plugin and proxmox module utils \- avoid Python 2 compatibility imports \([https\://github\.com/ansible\-collections/community\.proxmox/pull/175](https\://github\.com/ansible\-collections/community\.proxmox/pull/175)\)\.
* proxmox\_kvm \- remove limited choice for vga option in proxmox\_kvm \([https\://github\.com/ansible\-collections/community\.proxmox/pull/185](https\://github\.com/ansible\-collections/community\.proxmox/pull/185)\)
* proxmox\_kvm\, proxmox\_template \- remove <code>ansible\.module\_utils\.six</code> dependency \([https\://github\.com/ansible\-collections/community\.proxmox/pull/201](https\://github\.com/ansible\-collections/community\.proxmox/pull/201)\)\.
* proxmox\_storage \- fixed adding PBS\-type storage by ensuring its parameters \(server\, datastore\, etc\.\) are correctly sent to the Proxmox API \([https\://github\.com/ansible\-collections/community\.proxmox/pull/171](https\://github\.com/ansible\-collections/community\.proxmox/pull/171)\)\.
* proxmox\_user \- added a third case when testing for not\-yet\-existant user \([https\://github\.com/ansible\-collections/community\.proxmox/issues/163](https\://github\.com/ansible\-collections/community\.proxmox/issues/163)\)
* proxmox\_vm\_info \- do not throw exception when iterating through machines and optional api results are missing \([https\://github\.com/ansible\-collections/community\.proxmox/pull/191](https\://github\.com/ansible\-collections/community\.proxmox/pull/191)\)

<a id="new-modules-5"></a>
### New Modules

* community\.proxmox\.proxmox\_cluster\_ha\_rules \- Management of HA rules\.
* community\.proxmox\.proxmox\_firewall \- Manage firewall rules in Proxmox\.
* community\.proxmox\.proxmox\_firewall\_info \- Manage firewall rules in Proxmox\.
* community\.proxmox\.proxmox\_ipam\_info \- Retrieve information about IPAMs\.
* community\.proxmox\.proxmox\_subnet \- Create/Update/Delete subnets from SDN\.
* community\.proxmox\.proxmox\_vnet \- Manage virtual networks in Proxmox SDN\.
* community\.proxmox\.proxmox\_vnet\_info \- Retrieve information about one or more Proxmox VE SDN vnets\.
* community\.proxmox\.proxmox\_zone \- Manage Proxmox zone configurations\.
* community\.proxmox\.proxmox\_zone\_info \- Get Proxmox zone info\.

<a id="v1-3-0"></a>
## v1\.3\.0

<a id="release-summary-6"></a>
### Release Summary

This is the minor release of the <code>community\.proxmox</code> collection\.
This changelog contains all changes to the modules and plugins in this collection
that have been made after the previous release\.

<a id="minor-changes-6"></a>
### Minor Changes

* proxmox\* modules \- added fallback environment variables for <code>api\_token</code>\, <code>api\_secret</code>\, and <code>validate\_certs</code> \([https\://github\.com/ansible\-collections/community\.proxmox/issues/63](https\://github\.com/ansible\-collections/community\.proxmox/issues/63)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/136](https\://github\.com/ansible\-collections/community\.proxmox/pull/136)\)\.
* proxmox\_cluster\_ha\_groups \- fix idempotency in proxmox\_cluster\_ha\_groups module \([https\://github\.com/ansible\-collections/community\.proxmox/issues/138](https\://github\.com/ansible\-collections/community\.proxmox/issues/138)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/139](https\://github\.com/ansible\-collections/community\.proxmox/pull/139)\)\.
* proxmox\_cluster\_ha\_resources \-  Fix idempotency proxmox\_cluster\_ha\_resources \([https\://github\.com/ansible\-collections/community\.proxmox/pull/135](https\://github\.com/ansible\-collections/community\.proxmox/pull/135)\)\.
* proxmox\_kvm \- Add missing \'storage\' parameter to create\_vm\(\)\-call\.
* proxmox\_kvm \- add new purge parameter to proxmox\_kvm module \([https\://github\.com/ansible\-collections/community\.proxmox/issues/60](https\://github\.com/ansible\-collections/community\.proxmox/issues/60)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/148](https\://github\.com/ansible\-collections/community\.proxmox/pull/148)\)\.

<a id="bugfixes-6"></a>
### Bugfixes

* proxmox\_pct\_remote connection plugin \- avoid deprecated ansible\-core paramiko import helper\, import paramiko directly instead \([https\://github\.com/ansible\-collections/community\.proxmox/issues/146](https\://github\.com/ansible\-collections/community\.proxmox/issues/146)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/151](https\://github\.com/ansible\-collections/community\.proxmox/pull/151)\)\.

<a id="new-modules-6"></a>
### New Modules

* community\.proxmox\.proxmox\_storage \- Manage storage in PVE clusters and nodes\.

<a id="v1-2-0"></a>
## v1\.2\.0

<a id="release-summary-7"></a>
### Release Summary

This is the minor release of the <code>community\.proxmox</code> collection\.
This changelog contains all changes to the modules and plugins in this collection that have been made after the previous release\.

<a id="minor-changes-7"></a>
### Minor Changes

* proxmox inventory plugin \- always provide basic information regardless of want\_facts \([https\://github\.com/ansible\-collections/community\.proxmox/pull/124](https\://github\.com/ansible\-collections/community\.proxmox/pull/124)\)\.
* proxmox\_cluster \- cluster creation has been made idempotent \([https\://github\.com/ansible\-collections/community\.proxmox/pull/125](https\://github\.com/ansible\-collections/community\.proxmox/pull/125)\)\.
* proxmox\_pct\_remote \- allow forward agent with paramiko \([https\://github\.com/ansible\-collections/community\.proxmox/pull/130](https\://github\.com/ansible\-collections/community\.proxmox/pull/130)\)\.

<a id="new-modules-7"></a>
### New Modules

* community\.proxmox\.proxmox\_group \- Group management for Proxmox VE cluster\.
* community\.proxmox\.proxmox\_node \- Manage Proxmox VE nodes\.
* community\.proxmox\.proxmox\_user \- User management for Proxmox VE cluster\.

<a id="v1-1-0"></a>
## v1\.1\.0

<a id="release-summary-8"></a>
### Release Summary

This is the minor release of the <code>community\.proxmox</code> collection\.
This changelog contains all changes to the modules and plugins in this collection
that have been made after the previous release\.

<a id="minor-changes-8"></a>
### Minor Changes

* proxmox \- allow force deletion of LXC containers \([https\://github\.com/ansible\-collections/community\.proxmox/pull/105](https\://github\.com/ansible\-collections/community\.proxmox/pull/105)\)\.
* proxmox \- validate the cluster name length \([https\://github\.com/ansible\-collections/community\.proxmox/pull/119](https\://github\.com/ansible\-collections/community\.proxmox/pull/119)\)\.

<a id="bugfixes-7"></a>
### Bugfixes

* proxmox inventory plugin \- avoid using deprecated option when templating options \([https\://github\.com/ansible\-collections/community\.proxmox/pull/108](https\://github\.com/ansible\-collections/community\.proxmox/pull/108)\)\.

<a id="new-modules-8"></a>
### New Modules

* community\.proxmox\.proxmox\_access\_acl \- Manages ACLs on the Proxmox PVE cluster\.
* community\.proxmox\.proxmox\_cluster\_ha\_groups \- Management of HA groups in Proxmox VE Cluster\.
* community\.proxmox\.proxmox\_cluster\_ha\_resources \- Management of HA groups in Proxmox VE Cluster\.

<a id="v1-0-1"></a>
## v1\.0\.1

<a id="release-summary-9"></a>
### Release Summary

This is a minor bugfix release for the <code>community\.proxmox</code> collections\.
This changelog contains all changes to the modules and plugins in this collection
that have been made after the previous release\.

<a id="minor-changes-9"></a>
### Minor Changes

* proxmox module utils \- fix handling warnings in LXC tasks \([https\://github\.com/ansible\-collections/community\.proxmox/pull/104](https\://github\.com/ansible\-collections/community\.proxmox/pull/104)\)\.

<a id="v1-0-0"></a>
## v1\.0\.0

<a id="release-summary-10"></a>
### Release Summary

This is the first stable release of the <code>community\.proxmox</code> collection since moving from <code>community\.general</code>\, released on 2025\-06\-08\.

<a id="minor-changes-10"></a>
### Minor Changes

* proxmox \- add support for creating and updating containers in the same task \([https\://github\.com/ansible\-collections/community\.proxmox/pull/92](https\://github\.com/ansible\-collections/community\.proxmox/pull/92)\)\.
* proxmox module util \- do not hang on tasks that throw warnings \([https\://github\.com/ansible\-collections/community\.proxmox/issues/96](https\://github\.com/ansible\-collections/community\.proxmox/issues/96)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/100](https\://github\.com/ansible\-collections/community\.proxmox/pull/100)\)\.
* proxmox\_kvm \- add <code>rng0</code> option to specify an RNG device \([https\://github\.com/ansible\-collections/community\.proxmox/pull/18](https\://github\.com/ansible\-collections/community\.proxmox/pull/18)\)\.
* proxmox\_kvm \- remove redundant check for duplicate names as this is allowed by PVE API \([https\://github\.com/ansible\-collections/community\.proxmox/issues/97](https\://github\.com/ansible\-collections/community\.proxmox/issues/97)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/99](https\://github\.com/ansible\-collections/community\.proxmox/pull/99)\)\.
* proxmox\_snap \- correctly handle proxmox\_snap timeout parameter \([https\://github\.com/ansible\-collections/community\.proxmox/issues/73](https\://github\.com/ansible\-collections/community\.proxmox/issues/73)\, [https\://github\.com/ansible\-collections/community\.proxmox/issues/95](https\://github\.com/ansible\-collections/community\.proxmox/issues/95)\, [https\://github\.com/ansible\-collections/community\.proxmox/pull/101](https\://github\.com/ansible\-collections/community\.proxmox/pull/101)\)\.

<a id="breaking-changes--porting-guide-1"></a>
### Breaking Changes / Porting Guide

* proxmox \- <code>update</code> and <code>force</code> are now mutually exclusive \([https\://github\.com/ansible\-collections/community\.proxmox/pull/92](https\://github\.com/ansible\-collections/community\.proxmox/pull/92)\)\.
* proxmox \- the default of <code>update</code> changed from <code>false</code> to <code>true</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/92](https\://github\.com/ansible\-collections/community\.proxmox/pull/92)\)\.

<a id="bugfixes-8"></a>
### Bugfixes

* proxmox \- fix crash in module when the used on an existing LXC container with <code>state\=present</code> and <code>force\=true</code> \([https\://github\.com/ansible\-collections/community\.proxmox/pull/91](https\://github\.com/ansible\-collections/community\.proxmox/pull/91)\)\.

<a id="new-modules-9"></a>
### New Modules

* community\.proxmox\.proxmox\_backup\_schedule \- Schedule VM backups and removing them\.
* community\.proxmox\.proxmox\_cluster \- Create and join Proxmox VE clusters\.
* community\.proxmox\.proxmox\_cluster\_join\_info \- Retrieve the join information of the Proxmox VE cluster\.

<a id="v0-1-0"></a>
## v0\.1\.0

<a id="release-summary-11"></a>
### Release Summary

This is the first community\.proxmox release\. It contains mainly the state of the Proxmox content in community\.general 10\.6\.0\.
The minimum required ansible\-core version for community\.proxmox is ansible\-core 2\.17\, which implies Python 3\.7\+\.
The minimum required proxmoxer version is 2\.0\.0\.
