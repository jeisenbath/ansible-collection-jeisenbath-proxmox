jeisenbath.proxmox.pve
=========

Configure a Proxmox PVE Host

Requirements
------------

Uses modules from the following collections:
- community.general

Role Variables
--------------

defaults/main.yml
```yaml
pve_disable_email_notifications: false
pve_sources_remove_default: false
pve_ntp_servers:
  - 0.pool.ntp.org
  - 1.pool.ntp.org
  - 2.pool.ntp.org
  - 3.pool.ntp.org
pve_timezone: America/Chicago
pve_consent_text: KioqCgojIFRoaXMgc3lzdGVtIGlzIGZvciB0aGUgdXNlIG9mIGF1dGhvcml6ZWQgdXNlcnMgb25seS4KClVzYWdlIG9mIHRoaXMgc3lzdGVtIG1heSBiZSBtb25pdG9yZWQgYW5kIHJlY29yZGVkIGJ5IHN5c3RlbSBwZXJzb25uZWwuCgpBbnlvbmUgdXNpbmcgdGhpcyBzeXN0ZW0gZXhwcmVzc2x5IGNvbnNlbnRzIHRvIHN1Y2ggbW9uaXRvcmluZyBhbmQgaXMgYWR2aXNlZCB0aGF0IGlmIHN1Y2ggbW9uaXRvcmluZyByZXZlYWxzIHBvc3NpYmxlIGV2aWRlbmNlIG9mIGNyaW1pbmFsIGFjdGl2aXR5LCBzeXN0ZW0gcGVyc29ubmVsIG1heSBwcm92aWRlIHRoZSBldmlkZW5jZSBmcm9tIHN1Y2ggbW9uaXRvcmluZyB0byBsYXcgZW5mb3JjZW1lbnQgb2ZmaWNpYWxzLgoKKioq # text hash for a standardized consent message
```

Optional vars
```yaml
# custom apt sources vars
pve_custom_sources_templates: # list of dicts, jinja template files and destination file name for custom apt sources
  - template:
    dest:
pve_sources_remove_default: # boolean value, whether or not to remove default apt sources
# dns vars
pve_search_domain:
pve_nameservers:
# list of ntp servers
pve_ntp_servers:
# list of services to disable, e.g. if not running cluster
pve_disable_services:
# custom bash prompt
pve_bash_prompt:
```


Example Playbook
----------------

```yaml
- hosts: servers
  roles:
  - role: jeisenbath.proxmox.pve
    pve_disable_email_notifications: true
    pve_custom_sources_templates: 
      template: templates/custom_sources.j2
      dest: custom_sources.list
    pve_sources_remove_default: true
    pve_search_domain: localdomain.com
    pve_nameservers:
      - 8.8.8.8
      - 8.8.4.4
    pve_disable_services:
      - pve-ha-lrm
      - pve-ha-crm
      - corosync
    pve_bash_prompt: '\u@{{ inventory_hostname }}\h:\[\e[1;34m\]\w\[\e[m\]\$ '
```

License
-------

GPL-3.0-or-later
