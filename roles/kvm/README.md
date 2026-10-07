jeisenbath.proxmox.kvm
=========

Deploys KVM to Proxmox host.

Role Variables
--------------

required variables
```yaml
kvm_vmname:
kvm_net:
```

defaults/main.yml
```yaml
# connection variables
kvm_proxmox_api_host: "{{ proxmox_api_host }}"
kvm_proxmox_api_user: "{{ proxmox_api_user }}"
kvm_validate_certs: false
# vars for kvm module
kvm_proxmox_host: pve01
kvm_cpu: host
kvm_sockets: 1
kvm_cores: 2
kvm_memory_mb: 4096
kvm_autostart: 'true'
kvm_acpi: 'true'
kvm_scsihw: virtio-scsi-pci
kvm_ostype: l26
kvm_hardware_virtualization: true
kvm_localtime: true
kvm_startdate: now
kvm_freeze: false
kvm_boot_order: order=scsi0;ide2;net0
kvm_bios: seabios
kvm_onboot: true
kvm_agent: true
# qcow2 import disk vars
kvm_import_datastore: local
```

optional vars
```yaml
# define one of kvm_api_user_password or api token vars
kvm_proxmox_api_password:
kvm_proxmox_api_token_id:
kvm_proxmox_api_token_secret:
kvm_vmid: default omit
kvm_ide: default omit
# dict for importing qcow2 image
kvm_disk_import:
  image:
  disk: default 'scsi0'
  storage: default 'local-lvm'
# list of extra disks
kvm_extra_disks:
  - disk:
    size:
    storage: default 'local-lvm'
    format: default 'raw'
# optional cloud-init vars
kvm_ciupgrade: false
kvm_ci_ipconfig:
kvm_ci_nameservers:
kvm_ci_searchdomains:
```

Example Playbook
----------------

```yaml
- hosts: servers
  roles:
    - role: jeisenbath.proxmox.kvm
      kvm_vmname: "{{ inventory_hostname_short }}"
      kvm_vmid: 101
      ide2: 'local-lvm:cloudinit,format=raw'
      kvm_net:
        net0: virtio,bridge=vmbr0,firewall=1,tag=101
```
License
-------

GPL-3.0-or-later
