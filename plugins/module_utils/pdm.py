# -*- coding: utf-8 -*-

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

import traceback

from ansible.module_utils.basic import env_fallback

try:
    import requests
except ImportError:
    HAS_REQUESTS = False
    REQUESTS_IMPORT_ERROR = traceback.format_exc()
else:
    HAS_REQUESTS = True
    REQUESTS_IMPORT_ERROR = None
    requests.packages.urllib3.disable_warnings()


def pdm_argument_spec():
    return dict(
        pdm_server=dict(fallback=(env_fallback, ['PDM_SERVER']), required=False, type='str'),
        pdm_token_id=dict(fallback=(env_fallback, ['PDM_TOKEN_ID']), required=False, type='str'),
        pdm_token=dict(fallback=(env_fallback, ['PDM_TOKEN']), required=False, type='str', no_log=True),
        verify=dict(required=False, type='bool', default=False),
        port=dict(required=False, default='8443', type='str')
    )


class Pdm:

    def __init__(self, pdmServer: str, tokenId: str, token: str, verify: bool = False, port: str = '8443',):
        self.pdmServer = pdmServer
        self.port = port
        self.tokenId = tokenId
        self.token = token
        self.baseUrl = f'https://{self.pdmServer}:{self.port}/api2/json'
        self.verify = verify
        self.headers = {
            'Authorization': f'PDMAPIToken {tokenId}:{token}'
        }

    def get(self, url: str):
        resp = requests.get(url, headers=self.headers, verify=self.verify)
        return resp.status_code, resp.text

    def post(self, url: str, data: dict):
        resp = requests.post(url, data=data, headers=self.headers, verify=self.verify)
        return resp.status_code, resp.text

    def delete(self, url: str, data: dict):
        resp = requests.delete(url, data=data, headers=self.headers, verify=self.verify)
        return resp.status_code, resp.text

    def ping(self):
        status, resp = self.get(f'{self.baseUrl}/ping')
        return status, resp

    def get_version(self):
        status, resp = self.get(f'{self.baseUrl}/version')
        return status, resp
