jeisenbath.proxmox.nosub
=========

Add NoNagProxmox's no-subscription license to PVE host.


Role Variables
--------------

defaults/main.yml
```yaml
nosub_temp_dir: /tmp
nosub_version: '1.0.1'
nosub_pkg_checksum: 51c6c7d2d9c4e05d425175be3f87a91b59762c368bdf90e323d03c3e8f305a1d
```

Example Playbook
----------------

```yaml
- hosts: servers
  roles:
    - role: jeisenbath.proxmox.nosub
```

License
-------

GPL-3.0-or-later
