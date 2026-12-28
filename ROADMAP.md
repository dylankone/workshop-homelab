# Roadmap

Planned infrastructure and engineering milestones:

## Next Up
- [ ] **Proxmox VE Sandbox Node:** Provision bare-metal Proxmox VE on dedicated mini-workstation hardware (500 GB SSD OS + 1 TB NVMe VM pool) for isolated VM/LXC testing, snapshot-based rollbacks, and autonomous AI agent sandboxing.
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
