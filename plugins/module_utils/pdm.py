# -*- coding: utf-8 -*-

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

import requests
import json
from ansible.module_utils.basic import env_fallback

requests.packages.urllib3.disable_warnings()


def pdm_argument_spec():
    return dict(
        pdm_server=dict(fallback=(env_fallback, ['PDM_SERVER']), required=False, type='str'),
        pdm_token_id=dict(fallback=(env_fallback, ['PDM_TOKEN_ID']), required=False, type='str'),
        pdm_token=dict(fallback=(env_fallback, ['PDM_TOKEN']), required=False, type='str'),
        verify=dict(required=False, type='bool', default=False),
        port=dict(required=False, default='8443', type='str')
    )


class Pdm:

    def __init__(self, pdmServer: str, tokenId: str, token: str, verify: bool=False, port: str = '8443',):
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


class PdmAccess(Pdm):

    def __init__(self, pdmServer: str, tokenId: str, token: str, verify: bool=False):
        super().__init__(pdmServer, tokenId, token, verify)
        self.accessUrl = f'{self.baseUrl}/access'

    def add_user(
            self,
            userId,
            password = None,
            comment = None,
            email = None,
            enable = True,
            expire = 0,
            firstname = None,
            lastname = None
            ):
        """
        Create a user on PDM
        userId is the only required param in the API and should be 'username@[pdm/pam]' format
        """
        usersUrl = f'{self.accessUrl}/users'
        data = {
            "userid": userId,
            "password": password,
            "comment": comment,
            "email": email,
            "enable": enable,
            "expire": expire,
            "firstname": firstname,
            "lastname": lastname
        }
        status, resp = self.get(usersUrl, data=data)
        return status, resp

