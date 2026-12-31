# Roadmap

Planned infrastructure and engineering milestones:

## Next Up
- [ ] **Solar BMS Low-Battery Alerting:** Integrate Ethernet-to-RS485 (`Waveshare 4-CH RS485-to-ETH`) BMS telemetry for accurate per-pack State-of-Charge (SOC) monitoring and Discord low-battery alerts.
- [ ] **Local Power & Per-Job Cost Telemetry:** Poll local Wi-Fi smart plugs (HTTP/MQTT energy counters) on the server rack, AI workstation, and workshop equipment to correlate kWh and cost with solar generation.
- [ ] **Isolated 3D Printer Monitoring & AI Failure Detection:** Run OctoPrint in an isolated Proxmox LXC/VM with USB passthrough and local GPU-accelerated computer vision failure alerts.

## Completed Milestones
- [x] **Proxmox VE 9.3.1 Sandbox & HA Node:** Provisioned bare-metal Proxmox VE with dual 1 TB NVMe LVM-thin pools, SMB 3.11 NAS `vzdump` backups, Ubuntu Cloud-Init sandbox (`clean-base`), Windows 11 Pro golden VM (`win11-clean` + QEMU Guest Agent), and HA secondary `Pi-hole` LXC.
- [x] **High-Availability Dual-Host DNS Cutover:** Switched Omada ER605 DHCP DNS to Primary `Pi-hole` (MainServer) + Secondary `Pi-hole` (Proxmox LXC) for zero-downtime failover.
- [x] **Encrypted Off-Site Cloud Backup (`rclone crypt`):** Daily `systemd` timer encrypting filenames and payloads zero-knowledge to off-site cloud storage with Discord status reporting.
- [x] **High-VRAM On-Demand AI & Build Workstation:** Provisioned 12-core AMD Threadripper PRO + RTX 4090 (24 GB) with Wake-on-LAN, Tailscale, `Ollama`, `OpenCode` integration, and user-space Android SDK/Gradle build toolchain.
- [x] **Mobile Linux Workstation & Tailscale/SSHFS Mesh:** Ubuntu 26.04.1 LTS daily driver with local `Ollama`/`OpenCode`, KVM/`virt-manager`, and auto-reconnecting `systemd --user` `sshfs` mounts (`Vault` RO, `Inbox` RW, shared ops workspace, `Paperless` OCR mirror).
- [x] **Automated Paperless-ngx → Open WebUI RAG Pipeline:** 10-minute sync mirroring OCRed documents into Open WebUI vector search (`nomic-embed-text`) and local Markdown indexes.
- [x] Dual NVIDIA RTX 2000 Ada + Intel iGPU workload separation
- [x] Local 32B-class LLM + RAG (`Ollama` + `Open WebUI` + `SearXNG`)
- [x] Omada Dual-WAN failover monitoring & Discord alerting
- [x] Solar inverter telemetry dashboard & watchdog
- [x] ARM64 NAS VPN-isolated storage node & nightly config backups
- [x] Remote Tailscale endpoint automated SFTP pull backups
