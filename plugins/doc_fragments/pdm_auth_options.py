# -*- coding: utf-8 -*-

# GNU General Public License v3.0+ (see COPYING or https://www.gnu.org/licenses/gpl-3.0.txt)

from __future__ import absolute_import, division, print_function

__metaclass__ = type


class ModuleDocFragment(object):

    DOCUMENTATION = r"""
options:
    pdm_server:
        description:
          - The IP address or FQDN of the Proxmox Datacenter Manager server.
          - If not defined in the task, the value of E(PDM_SERVER) will be used instead.
        required: false
        type: str
    pdm_token_id:
        description:
          - The API Token ID for the Proxmox Datacenter Manager server.
          - If not defined in the task, the value of E(PDM_TOKEN_ID) will be used instead.
        required: false
        type: str
    pdm_token:
        description:
          - The API Token to authenticate with the Proxmox Datacenter Manager server.
          - If not defined in the task, the value of E(PDM_TOKEN) will be used instead.
        required: false
        type: str
    verify:
        description: Verify SSL connection to API.
        required: false
        default: false
        type: bool
    port:
        description: HTTPS Port of PDM server.
        required: false
        default: '8443'
        type: str
"""
