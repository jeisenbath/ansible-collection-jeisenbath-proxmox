#!/usr/bin/python
# -*- coding: utf-8 -*-

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

DOCUMENTATION = r'''
---
module: pdm_subscription
short_description: Manages Subcription assignments on Remotes through PDM.
description:
    - Assigns or Removes subscriptions from the available pool on remote nodes.
version_added: "1.0.0"
author:
    - "Josh Eisenbath (@jeisenbath)"
options:
    state:
        description: State of the subscription.
        required: true
        type: str
        choices:
            - present
            - absent
            - auto
    remote_id:
        description: Name of the remote datacenter.
        required: false
        type: str
    node:
        description: Name of the node on the remote datacenter.
        required: false
        type: str
    key:
        description: Subscription key to assign/remove. When I(state=present) and not defined, will choose next unused key from all keys.
        required: false
        type: str
extends_documentation_fragment:
    - jeisenbath.proxmox.pdm_auth_options
requirements:
    - requests
    - json
'''

EXAMPLES = r'''

'''

RETURN = r'''

'''

import json
import traceback

from ansible.module_utils.basic import AnsibleModule
from ansible.module_utils.basic import missing_required_lib
from ansible_collections.jeisenbath.proxmox.plugins.module_utils.pdm import pdm_argument_spec
from ansible_collections.jeisenbath.proxmox.plugins.module_utils.subscriptions import PdmSubscriptions

try:
    import requests
except ImportError:
    HAS_REQUESTS = False
    REQUESTS_IMPORT_ERROR = traceback.format_exc()
else:
    HAS_REQUESTS = True
    REQUESTS_IMPORT_ERROR = None
    requests.packages.urllib3.disable_warnings()


def get_next_key(pdm):
    key = None
    rc, keys = pdm.get_keys()
    keysJson = json.loads(keys)
    for k in keysJson["data"]:
        if "node" not in k:
            key = k["key"]
            break
    return key


def get_assigned_key(pdm, node):
    key = None
    rc, keys = pdm.get_keys()
    keysJson = json.loads(keys)
    for k in keysJson["data"]:
        if "node" in k and k["node"] == node:
            key = k["key"]
            break
    return key

def main():
    argument_spec = pdm_argument_spec()
    argument_spec.update(
        state=dict(required=True, type='str', choices=['present', 'absent', 'auto']),
        remote_id=dict(required=False, type='str'),
        node=dict(required=False, type='str'),
        key=dict(required=False, type='str', no_log=False),
    )
    module = AnsibleModule(
        argument_spec,
        supports_check_mode=True,
        required_if=[
            ('state', 'present', ['remote_id', 'node']),
            ('state', 'absent', ['remote_id', 'node']),
        ],
    )
    if not HAS_REQUESTS:
        module.fail_json(
            msg=missing_required_lib('requests'),
            exception=REQUESTS_IMPORT_ERROR)
    changed = False
    rc = None
    resp = {}
    key = module.params['key']
    node = module.params['node']
    rc = None
    respJson = None
    try:
        pdm = PdmSubscriptions(module.params['pdm_server'], module.params['pdm_token_id'], module.params['pdm_token'], module.params['verify'])
        if module.params['state'] == 'auto':
            if not module.check_mode:
                # generate auto assign proposal
                auto_rc, auto_resp = pdm.auto_assign()
                auto_resp_json = json.loads(auto_resp)
                proposal = auto_resp_json["assignments"]
                # submit auto assign proposal
                bulk_rc, bulk_resp = pdm.bulk_assign(proposal)
                rc = bulk_rc
                respJson = json.loads(bulk_resp)
                # Apply pending changes
                apply_rc, apply_resp = pdm.apply_pending()
            changed = True
        if module.params['state'] == 'present':
            remote_rc, remote = pdm.get_remote(module.params['remote_id'])
            if not key:
                key = get_next_key(pdm)
            if key:
                check_rc, check_resp = pdm.get_key(key)
                checkJson = json.loads(check_resp)
                if 'node' not in checkJson:
                    if not module.check_mode:
                        rc, resp = pdm.assign_key(key, module.params['node'], module.params['remote_id'])
                        apply_rc, apply_resp = pdm.apply_pending()
                        respJson = json.loads(apply_resp)
                    changed = True
            else:
                module.fail_json(f'No key provided, and no keys found unassigned.')
        if module.params['state'] == 'absent':
            if not key:
                key = get_assigned_key(pdm, node)
            if key:
                check_rc, check_resp = pdm.get_key(key)
                checkJson = json.loads(check_resp)
                if 'node' in checkJson:
                    if checkJson['node'] != node:
                        module.fail_json(msg=f'Key {key} is assigned to node {checkJson["node"]}, not {node}!')
                    if not module.check_mode:
                        clear_rc, clear_resp = pdm.queue_clear(node, module.params['remote_id'])
                        un_rc, un_resp = pdm.unassign_key(key)
                        apply_rc, apply_resp = pdm.apply_pending()
                        respJson = json.loads(un_resp)
                    changed = True
    except Exception as PdmException:
        module.fail_json(msg=f'PDM API failure: {PdmException}. Resp code: {rc}, response: {resp}')

    exitArgs = {
        "changed": changed
    }
    if rc:
        exitArgs["status"] = rc
    if respJson:
        exitArgs["data"] = respJson
    module.exit_json(**exitArgs)


if __name__ == "__main__":
    main()
