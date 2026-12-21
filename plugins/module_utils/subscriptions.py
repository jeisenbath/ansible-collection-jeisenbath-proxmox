# -*- coding: utf-8 -*-

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function
__metaclass__ = type

from ansible_collections.jeisenbath.proxmox.plugins.module_utils.pdm import Pdm


class PdmSubscriptions(Pdm):

    def __init__(self, pdmServer: str, tokenId: str, token: str, verify: bool = False):
        super().__init__(pdmServer, tokenId, token, verify)
        self.subscriptionsUrl = f'{self.baseUrl}/subscriptions'

    def get_keys(self):
        status, resp = self.get(f'{self.subscriptionsUrl}/keys')
        return status, resp

    def get_key(self, key):
        status, resp = self.get(f'{self.subscriptionsUrl}/keys/{key}')
        return status, resp

    def assign_key(self, key, node, remote, digest = None):
        data = {
            "key": key,
            "node": node,
            "remote": remote
        }
        if digest:
            data["digest"] = digest
        status, resp = self.post(f'{self.subscriptionsUrl}/keys/{key}/assignment', data)
        return status, resp

    def unassign_key(self, key, digest):
        data = {
            "key": key
        }
        if digest:
            data["digest"] = digest
        status, resp = self.delete(f'{self.subscriptionsUrl}/keys/{key}/assignment', data)
        return status, resp

    def queue_clear(self, node, remoteId, digest = None):
        data = {
            "node": node,
            "remote": remoteId,
        }
        if digest:
            data["digest"] = digest
        status, resp = self.post(f'{self.subscriptionsUrl}/queue-clear', data)
        return status, resp

    def auto_assign(self):
        data = {}
        status, resp = self.post(f'{self.subscriptionsUrl}/auto-assign', data)
        return status, resp

    def bulk_assign(self, proposal):
        data = {
            "proposal": proposal
        }
        status, resp = self.post(f'{self.subscriptionsUrl}/bulk-assign', data)
        return status, resp

    def apply_pending(self, digest = None):
        data = {}
        if digest:
            data["digest"] = digest
        status, resp = self.post(f'{self.subscriptionsUrl}/apply-pending', data)
        return status, resp
