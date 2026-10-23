# -*- coding: utf-8 -*-

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

from ansible_collections.jeisenbath.proxmox.plugins.module_utils.pdm import Pdm


class PdmAccess(Pdm):

    def __init__(self, pdmServer: str, tokenId: str, token: str, verify: bool = False):
        super().__init__(pdmServer, tokenId, token, verify)
        self.accessUrl = f'{self.baseUrl}/access'

    def add_user(
        self,
        userId,
        password=None,
        comment=None,
        email=None,
        enable=True,
        expire=0,
        firstname=None,
        lastname=None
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
