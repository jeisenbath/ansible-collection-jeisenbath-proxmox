# -*- coding: utf-8 -*-

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

from ansible_collections.jeisenbath.proxmox.plugins.module_utils.pdm import Pdm


class PdmRemotes(Pdm):

    def __init__(self, pdmServer: str, tokenId: str, token: str, verify: bool = False):
        super().__init__(pdmServer, tokenId, token, verify)
        self.remotesUrl = f'{self.baseUrl}/remotes'

    def get_remotes(self):
        status, resp = self.get(f'{self.remotesUrl}/remote')
        return status, resp

    def get_remote(self, remoteId):
        status, resp = self.get(f'{self.remotesUrl}/remote/{remoteId}/config')
        return status, resp

    def add_remote(
        self,
        authId: str,
        remoteId: str,
        nodes: list,
        token: str,
        remote_type: str = 'pve',
        create_token: str = None
    ):
        """
        Add a list of remote pve hosts to Proxmox Datacenter manager
        Args:
            authId: pdm user
            remoteId: remote datacenter name
            nodes: list of node 'address:port,fingerprint' strings
            token: remote node token
            remote_type: remote nodes type, either 'pve' or 'pbs', defaults to 'pve'
        Returns:
            status: status code of post
            resp: json data of response text
        """
        data = {
            "authid": authId,
            'id': remoteId,
            'nodes': nodes,
            'token': token,
            'type': remote_type
        }
        if create_token:
            data['create-token'] = create_token
        status, resp = self.post(f'{self.remotesUrl}/remote', data)
        return status, resp

    def delete_remote(self, remoteId: str, delete_token: bool = False):
        """
        Deletes a managed remote datacenter
        """
        data = {
            'delete-token': delete_token
        }
        status, resp = self.delete(f'{self.remotesUrl}/remote/{remoteId}', data=data)
        return status, resp
