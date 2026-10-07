jeisenbath.proxmox.nginx_proxy
=========

Configure nginx web proxy for port 443 as documented
https://pve.proxmox.com/wiki/Web_Interface_Via_Nginx_Proxy

Role Variables
--------------

defaults/main.yml
```yaml
nginx_upstream_server: "{{ inventory_hostname }}"
```

Example Playbook
----------------

```yaml
- hosts: servers
  roles:
    - role: jeisenbath.proxmox.nginx_proxy
```

License
-------

GPL-3.0-or-later
