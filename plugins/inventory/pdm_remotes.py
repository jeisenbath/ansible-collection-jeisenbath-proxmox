# -*- coding: utf-8 -*-
# GNU General Public License v3.0+ (see LICENSES/GPL-3.0-or-later.txt or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import (absolute_import, division, print_function)

__metaclass__ = type

DOCUMENTATION = r'''
    name: pdm_remotes
    short_description: Proxmox Datacenter Manager inventory source for remote nodes.
    author:
      - Josh Eisenbath (@jeisenbath)
    description:
      - A dynamic inventory plugin that will query pve and pbs nodes of remotes from Proxmox Datacenter Manager.
    extends_documentation_fragment:
      - inventory_cache
      - constructed
    requirements:
      - "requests"
    options:
      pdm_server:
        description: hostname or ip address of pdm server
        required: true
        type: string
        env:
          - name: PDM_SERVER
      token_id:
        description: Token ID for PDM Server.
        required: true
        type: string
        env:
          - name: PDM_TOKEN_ID
      token:
        description: Token secret for PDM Server. Accepts ansible-vault encrypted string.
        required: true
        type: string
        env:
          - name: PDM_TOKEN
      port:
        description: Port to connect to the PDM Server API.
        required: false
        type: string
        default: '8443'
      verify:
        description: Verify SSL Certificate for Solarwinds Information Service API.
        required: false
        type: bool
        default: false
      hostvar_prefix:
        description:
          - String to prepend to the config options when converting it to a host variable.
          - For example I(hostvar_prefix=pve_) generates variables like pve_status, pve_maxmem, pve_maxcpu
        required: false
        type: string
        default: pve_
      domain:
        description: Domain to append to host name for fqdn.
        required: true
        type: string
      hostvar_fields:
        description: List of fields to create as host variables.
        required: false
        type: list
        elements: string
'''

EXAMPLES = r'''

'''

import json
from ansible.errors import AnsibleError, AnsibleParserError
from ansible.module_utils._text import to_native
from ansible.utils.display import Display
from ansible.parsing.yaml.objects import AnsibleVaultEncryptedUnicode


display = Display()

# 3rd party imports
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
except Exception:
    raise


from ansible.plugins.inventory import BaseInventoryPlugin, Cacheable, Constructable


class InventoryModule(BaseInventoryPlugin, Cacheable, Constructable):
    NAME = 'jeisenbath.proxmox.pdm_remotes'

    def __init__(self):
        super(InventoryModule, self).__init__()
        if not HAS_REQUESTS:
            raise AnsibleError('Missing python module: requests')
        requests.packages.urllib3.disable_warnings()

    def verify_file(self, path):
        """ return true/false if this is possibly a valid file for this plugin to consume """
        valid = False
        if super(InventoryModule, self).verify_file(path):
            if path.endswith(('pdm.yaml', 'pdm.yml')):
                valid = True
            else:
                self.display.vvv("Inventory source doesn't match 'pdm', skipping...")
        return valid

    def parse(self, inventory, loader, path, cache=True):
        try:
            super(InventoryModule, self).parse(inventory, loader, path)

            config = self._read_config_data(path)

            self._consume_options(config)
        except Exception as e:
            raise AnsibleParserError('Failed to consume options:    {0}'.format(to_native(e)))

        cache_key = self.get_cache_key(path)

        if cache:
            try:
                self.display.vvv("Getting cached data...")
                cacheable_results = self._cache[cache_key]
                self.display.vvv("Got cached data...")
                self.display.vvv("Populating from cache...")
                self._populate_from_cache(cacheable_results)
            except KeyError:
                self.display.vvv("Cache needs updating...")
                self.display.vvv("Populating from source...")
                cacheable_results = self._populate_from_source()
                self.display.vvv("Updating cache data...")
                self._cache[cache_key] = cacheable_results
        else:
            self.display.vvv("Populating from source...")
            cacheable_results = self._populate_from_source()

    def _populate_from_cache(self, cache_data):
        """
        Populate cache using source data

        """
        for host, host_properties in cache_data.items():
            self.add_host(host, host_properties)

    def _populate_from_source(self):
        inv_hostvars = {}

        resources = self.get_hosts()

        if resources:
            self.display.vvv("Building inventory from query data...")
            for remote in resources:
                node_hostvars = {}
                node_hostname = f'{remote["remote"]}.{self.get_option("domain")}'
                nodeList = []
                qemuList = []
                lxcList = []
                storageList = []
                for resource in remote['resources']:
                    resourceDict = {}
                    if resource['type'] == 'pve-node':
                        nodeList.append(resource['node'])
                    if resource['type'] == 'pve-qemu' and not resource['template']:
                        resourceDict['name'] = resource['name']
                        resourceDict['vmid'] = resource['id'].split("guest/")[-1]
                        qemuList.append(resourceDict)
                    if resource['type'] == 'pve-lxc' and not resource['template']:
                        resourceDict['name'] = resource['name']
                        resourceDict['vmid'] = resource['id'].split("guest/")[-1]
                        lxcList.append(resourceDict)
                    if resource['type'] == 'pve-storage':
                        resourceDict['node'] = resource['node']
                        resourceDict['name'] = resource['storage']
                        storageList.append(resourceDict)
                node_hostvars["nodes"] = nodeList
                node_hostvars["qemu"] = qemuList
                node_hostvars["lxc"] = lxcList
                node_hostvars["storage"] = storageList
                inv_hostvars[node_hostname] = node_hostvars
                self.add_host(node_hostname, node_hostvars)

        return inv_hostvars

    def get_hosts(self):
        resourcesUrl = f'https://{self.get_option("pdm_server")}:{self.get_option("port")}/api2/json/resources/list'
        token = self.get_option('token')
        if isinstance(token, AnsibleVaultEncryptedUnicode):
            token = token.data
        headers = {
            'Authorization': f'PDMAPIToken {self.get_option("token_id")}:{token}'
        }
        try:
            resp = requests.get(resourcesUrl, headers=headers, verify=self.get_option("verify"))
            remoteResources = json.loads(resp.text)
        except Exception as e:
            raise AnsibleError(f'Failed to query remote resources    {to_native(e)}')

        # returns a list of dicts of remotes, with keys "remote" and "resources"
        # "resources" then is a list of guests which include vms, containers, and templates
        return remoteResources['data']

    def add_host(self, hostname, hostvars):
        self.inventory.add_host(hostname, group='all')

        for var_name, var_value in hostvars.items():
            var_name = "{0}{1}".format(self.get_option('hostvar_prefix'), var_name)
            try:
                self.inventory.set_variable(hostname, var_name, var_value)
            except ValueError as e:
                self.display.warning("Could not set hostvar {0} to {1} for the {2} host, skipping:  {3}".format(
                    var_name, to_native(var_value), hostname, to_native(e)
                ))

        strict = self.get_option('strict')

        # Add variables created by the user's Jinja2 expressions to the host
        self._set_composite_vars(self.get_option('compose'), hostvars, hostname, strict=True)

        # Create user-defined groups using variables and Jinja2 conditionals
        self._add_host_to_composed_groups(self.get_option('groups'), hostvars, hostname, strict=strict)
        # need to format group name, remove or replace spaces and make lowercase
        self._add_host_to_keyed_groups(self.get_option('keyed_groups'), hostvars, hostname, strict=strict)
