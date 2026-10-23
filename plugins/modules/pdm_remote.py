#!/usr/bin/python
# -*- coding: utf-8 -*-

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

DOCUMENTATION = r'''
---
module: pdm_remote
short_description: Manages Remotes on Proxmox Datacenter Manager.
description:
    - Adds or removes remotes to Proxmox Datacenter Manager.
version_added: "1.0.0"
author:
    - "Josh Eisenbath (@jeisenbath)"
options:
    state:
        description: Whether remote server should be added or removed from PDM.
        required: false
        type: str
        default: present
        choices:
            - present
            - absent
    remote_name:
        description: Name of the remote datacenter.
        required: true
        type: str
    remote_token_id:
        description: Token ID for the remote datacenter.
        required: false
        type: str
    remote_token:
        description: Token for the remote datacenter.
        required: false
        type: str
    remote_nodes:
        description:
            - List of nodes on the remote datacenter.
            - Nodes should be in the format of [IP/domain name]:<port>,<ssl fingerprint>
        required: false
        type: list
        elements: str
    remote_type:
        description: Type of remote datacenter.
        required: false
        type: str
        default: pve
        choices:
            - pve
            - pbs
    delete_token:
        description: Whether or not to delete token when removing a remote datacenter.
        required: false
        type: bool
        default: false
extends_documentation_fragment:
    - jeisenbath.proxmox.pdm_auth_options
requirements:
    - requests
    - json
'''

EXAMPLES = r'''

'''

import json
import traceback

from ansible.module_utils.basic import AnsibleModule
from ansible.module_utils.basic import missing_required_lib
from ansible_collections.jeisenbath.proxmox.plugins.module_utils.pdm import pdm_argument_spec
from ansible_collections.jeisenbath.proxmox.plugins.module_utils.remotes import PdmRemotes

try:
    import requests
except ImportError:
    HAS_REQUESTS = False
    REQUESTS_IMPORT_ERROR = traceback.format_exc()
else:
    HAS_REQUESTS = True
    REQUESTS_IMPORT_ERROR = None
    requests.packages.urllib3.disable_warnings()


def main():
    argument_spec = pdm_argument_spec()
    argument_spec.update(
        state=dict(required=False, default='present', type='str', choices=['present', 'absent']),
        remote_name=dict(required=True, type='str'),
        remote_token_id=dict(required=False, type='str'),
        remote_token=dict(required=False, type='str', no_log=True),
        remote_nodes=dict(required=False, type='list', elements='str'),
        remote_type=dict(required=False, default='pve', choices=['pve', 'pbs'], type='str'),
        delete_token=dict(required=False, type='bool', default=False),
    )
    module = AnsibleModule(
        argument_spec,
        supports_check_mode=True,
        required_if=[
            ('state', 'present', ['remote_token_id', 'remote_token', 'remote_nodes']),
        ]
    )
    if not HAS_REQUESTS:
        module.fail_json(
            msg=missing_required_lib('requests'),
            exception=REQUESTS_IMPORT_ERROR)
    changed = False
    rc = None
    remote = {}
    try:
        pdm = PdmRemotes(module.params['pdm_server'], module.params['pdm_token_id'], module.params['pdm_token'], module.params['verify'])
        rc, remote = pdm.get_remote(module.params['remote_name'])
        if module.params['state'] == 'present' and rc != 200:
            if not module.check_mode:
                pdm.add_remote(
                    authId=module.params['remote_token_id'],
                    remoteId=module.params['remote_name'],
                    token=module.params['remote_token'],
                    nodes=module.params['remote_nodes'],
                    remote_type=module.params['remote_type']
                )
                rc, remote = pdm.get_remote(module.params['remote_name'])
            changed = True
        if module.params['state'] == 'absent' and rc == 200:
            if not module.check_mode:
                pdm.delete_remote(module.params['remote_name'], module.params['delete_token'])
            changed = True
        if rc == 200 and remote:
            remote = json.loads(remote)
    except Exception as PdmException:
        module.fail_json(msg=f'PDM API failure: {PdmException}. Resp code: {rc}, response: {remote}')

    module.exit_json(changed=changed, status=rc, remote=remote)


if __name__ == "__main__":
    main()
