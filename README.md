# Workshop Homelab Infrastructure

Enterprise-style self-hosted infrastructure, multi-node local AI orchestration, network telemetry, solar monitoring, and encrypted backup pipelines—built and maintained on dedicated workshop hardware.

> **Security & Privacy Note:** This public repository contains sanitized architecture documentation, changelogs, and operational patterns. All real IPs, credentials, API keys, and personal identifiers are excluded and managed privately.

---

## Architecture Overview

```mermaid
flowchart LR
    WAN1["Primary WAN (WISP)"] --> ER605["Omada ER605 Dual-WAN Router<br/>HA LAN DNS (Primary + Secondary Pi-hole)"]
    WAN2["Failover WAN (Cellular)"] --> ER605

    ER605 --> MainServer["MainServer (AI & Automation Brain)<br/>Ubuntu LTS · Dual RTX 2000 Ada · Intel UHD 770"]
    ER605 --> NAS["ARM64 Storage Node<br/>3x NVMe mergerfs + OS NVMe · VPN-Isolated"]
    ER605 --> Solar["Solar Inverter Logger<br/>Modbus/TCP Telemetry"]
    ER605 --> Proxmox["Proxmox VE 9.3.1 Node<br/>Ubuntu & Win11 Golden VMs · HA Pi-hole LXC"]
    ER605 -. "Wake-on-LAN (On-Demand)" .-> Threadripper["AI & Build Workstation<br/>Threadripper PRO · RTX 4090 (24 GB)"]

    MainServer -- "SMB + Nightly Config Backups" --> NAS
    MainServer -- "Polls :8899" --> Solar
    MainServer -- "Alerts & Daily Digests" --> Discord["Discord Ops Channels"]
    MainServer -- "Daily rclone crypt (Zero-Knowledge)" --> Cloud["Off-Site Encrypted Cloud Backup"]
    Proxmox -- "Weekly vzdump Snapshots" --> NAS

    Laptop["Mobile Linux Workstation (Tailscale)<br/>64 GB RAM · 12 GB Workstation GPU"] -- "Auto-Mounted SSHFS + Shared Workspace" --> MainServer
    Laptop -. "Remote 30B/32B Inference" .-> Threadripper
    RemoteClient["Remote Windows Endpoint (Tailscale)"] -- "Encrypted SFTP Pull Backup" --> MainServer
    Mobile["Android OBD-II Client (Tailscale)"] -- "Live Vehicle Telemetry → AI RAG" --> Threadripper
```

---

## Core Nodes

| Node | Hardware / OS | Role |
|---|---|---|
| **MainServer** *(Brain & Compute)* | HP Z2 SFF G9, Intel i5-12500, 32 GB RAM, **Dual NVIDIA RTX 2000 Ada (31.2 GiB VRAM)** + Intel UHD 770, Ubuntu 26.04.1 LTS | Always-on local LLM inference (`Ollama`), `OpenCode` Web UI, RAG (`Open WebUI` + `SearXNG` + automated `Paperless-ngx` sync), Primary DNS filtering (`Pi-hole`), monitoring (`Uptime Kuma` 20 monitors, `Scrutiny`, `Homepage`), encrypted `rclone crypt` off-site backups, custom Python telemetry, and Discord Ops Bot |
| **AI & Build Workstation** *(On-Demand)* | 12-core AMD Threadripper PRO, 61 GiB RAM, **NVIDIA RTX 4090 (24 GB)**, 2× 1 TB NVMe, Ubuntu 26.04.1 LTS | Wake-on-LAN high-speed inference (`qwen3:30b-a3b`, `qwen2.5-coder:32b`), Android SDK/Gradle build node, and remote RAG backend (`ram1500-diag-ai`) |
| **Mobile Linux Workstation** *(Daily Driver)* | 64 GB RAM, **12 GB Workstation GPU**, 2 TB + 512 GB NVMe, Ubuntu 26.04.1 LTS | Local `Ollama`/`OpenCode`, KVM/`virt-manager` VMs, offline diagnostic AI, and Tailscale `systemd --user` auto-reconnecting `sshfs` mounts (`Vault` RO, `Inbox` RW, live shared ops workspace, `Paperless` OCR mirror) |
| **Proxmox VE Node** *(Sandboxes & HA)* | 13th-gen Intel i7 (16c/24t), 30 GiB RAM, dual 1 TB NVMe LVM-thin, **Proxmox VE 9.3.1** | Isolated **Ubuntu Cloud-Init** agent sandbox (`clean-base` snapshot), **Windows 11 Pro** golden test VM (`win11-clean` VSS snapshot + QEMU Guest Agent), and **Debian 12 LXC** HA secondary `Pi-hole` |
| **ARM64 Storage Node** | CM3588 ARM64, 3× 1 TB NVMe `mergerfs` pool + 1 TB OS NVMe, Armbian 26.04 | Fault-isolated network storage, nightly config & Proxmox `vzdump` backup target, and VPN-isolated service namespace with policy routing & failover watchdog |
| **Network Edge** | Omada Hardware Controller + ER605 v2.0 Dual-WAN Router + EAP610 AP | Dual-WAN failover (`Primary <-> Backup`), HA Dual-Pi-hole DHCP DNS, and controller telemetry polling |
| **Solar Telemetry** | Inverter Wi-Fi/Modbus Logger | Real-time generation/battery polling, web dashboard, watchdog timer, and morning/evening Discord digests |

---

## Key Engineering Highlights

- **Hardware-Isolated Multi-Node Local AI:** Dedicated Intel UHD 770 iGPU via persistent `udev` device nodes while reserving dual NVIDIA RTX 2000 Ada GPUs (31.2 GiB total VRAM) on MainServer for always-on 32B-class `Ollama` inference, paired with a Wake-on-LAN Threadripper PRO + RTX 4090 node for burst 30B/32B inference and mobile builds—orchestrated via `OpenCode` and `Open WebUI` + `SearXNG`.
- **Automated Paperless-ngx → Open WebUI RAG Sync:** Zero-dependency Python `systemd` timer (every 10 minutes) mirroring OCRed documents into both Open WebUI's vector knowledge base (`nomic-embed-text`) and a local Markdown index mounted across workstations.
- **High-Availability Dual-Host DNS:** Primary `Pi-hole` on MainServer paired with an unprivileged Debian 12 Proxmox LXC secondary `Pi-hole`, configured via Omada Controller API for zero-downtime ad-blocking failover.
- **Proxmox VE Sandboxing & Golden Snapshots:** Hands-free Cloud-Init Ubuntu agent sandboxes and a Windows 11 Pro golden VM (`q35`, UEFI, vTPM 2.0, VirtIO, `qemu-guest-agent`) with VSS-frozen snapshots for repeatable testing and instant rollbacks.
- **Encrypted 3-2-1 Backup Pipelines:** Hot-plug `udev` read-only archive ingestion, nightly `.tar.zst` config snapshots and weekly Proxmox `vzdump` backups to the ARM64 NAS, daily Tailscale `rclone` SFTP pull backups of remote endpoints (30-day retention), and daily zero-knowledge `rclone crypt` off-site cloud backups.
- **Seamless Tailscale Workstation Mesh:** Auto-reconnecting `systemd --user` `sshfs` mounts over Tailscale give the Mobile Linux Workstation direct LAN-speed access at home (and seamless remote access on the road) to read-only archives, a drop-folder Inbox, and a single shared AI operations workspace.
- **Automated Dual-WAN, VPN & Solar Telemetry:** Custom Python systemd services + timers polling Omada WAN failover (<60s Discord alerts), solar inverter Modbus/TCP telemetry, and ARM64 VPN/Tailscale split-routing health—all unified in `Homepage` and `Uptime Kuma` (20 monitors).

---

## Repository Structure

- [`CHANGELOG.md`](CHANGELOG.md) — Chronological engineering log of infrastructure builds, fixes, and upgrades
- [`ROADMAP.md`](ROADMAP.md) — Upcoming milestones and completed infrastructure goals
- [`docs/architecture.md`](docs/architecture.md) — Detailed node, storage, networking, and security design

---

*Maintained by [Dylan Kone](https://www.linkedin.com/in/dylankone/) · M.S. Information Systems Candidate (Expected July 2027)*
