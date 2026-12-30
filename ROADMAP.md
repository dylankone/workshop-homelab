# Roadmap

Planned infrastructure and engineering milestones:

## Next Up
- [x] **Proxmox VE Sandbox Node:** Provisioned bare-metal **Proxmox VE 9.3.1** on dedicated mini-workstation hardware (dual 1 TB NVMe LVM-thin pools + SMB 3.11 NAS backup target).
- [ ] **Encrypted Off-Site Cloud Backup:** Configure `rclone` + `rclone crypt` (client-side zero-knowledge encryption) to mirror critical configs, Paperless-ngx archives, and remote endpoint backups off-site.
- [ ] **Network-Wide DNS Cutover:** Switch Omada ER605 DHCP DNS to local `Pi-hole` with redundant fallback.

## Hardware & Telemetry Expansion
- [ ] **Solar BMS Low-Battery Alerting:** Integrate Ethernet-to-RJ45 BMS telemetry for accurate per-pack State-of-Charge (SOC) monitoring and Discord low-battery alerts.
- [ ] **High-VRAM AI Workbench:** Enable Wake-on-LAN, SSH, and local `Ollama` + desktop coding workbench on a secondary workstation with RTX 4090 for daytime solar-surplus AI workloads.

## Completed Milestones
- [x] Dual NVIDIA RTX 2000 Ada + Intel iGPU workload separation
- [x] Local 32B-class LLM + RAG (`Ollama` + `Open WebUI` + `SearXNG`)
- [x] Omada Dual-WAN failover monitoring & Discord alerting
- [x] Solar inverter telemetry dashboard & watchdog
- [x] ARM64 NAS VPN-isolated storage node & nightly config backups
- [x] Remote Tailscale endpoint automated SFTP pull backups
