# Workshop Homelab Infrastructure

Enterprise-style self-hosted infrastructure, local AI orchestration, network telemetry, solar monitoring, and automated backup pipelines—built and maintained on dedicated workshop hardware.

> **Security & Privacy Note:** This public repository contains sanitized architecture documentation, changelogs, and operational patterns. All real IPs, credentials, API keys, and personal identifiers are excluded and managed privately.

---

## Architecture Overview

```mermaid
flowchart LR
    WAN1["Primary WAN (WISP)"] --> ER605["Omada ER605 Dual-WAN Router"]
    WAN2["Failover WAN (Cellular)"] --> ER605
    ER605 --> MainServer["MainServer (AI & Automation Brain)<br/>Ubuntu LTS · Dual RTX 2000 Ada · Intel UHD 770"]
    ER605 --> NAS["ARM64 Storage Node<br/>4x NVMe · VPN-Isolated Service Namespace"]
    ER605 --> Solar["Solar Inverter Logger<br/>Modbus/TCP Telemetry"]
    ER605 -. "Planned" .-> Proxmox["Proxmox VE Node<br/>Isolated Agent & VM Sandboxes"]

    MainServer -- "SMB + Nightly Config Backups" --> NAS
    MainServer -- "Polls :8899" --> Solar
    MainServer -- "Alerts & Daily Digests" --> Discord["Discord Ops Channels"]
    RemoteClient["Remote Windows Endpoint (Tailscale)"] -- "Encrypted SFTP Pull Backup" --> MainServer
```

---

## Core Nodes

| Node | Hardware / OS | Role |
|---|---|---|
| **MainServer** *(Brain & Compute)* | HP Z2 SFF G9, Intel i5-12500, 32 GB RAM, **Dual NVIDIA RTX 2000 Ada (31.2 GiB VRAM)** + Intel UHD 770, Ubuntu 26.04.1 LTS | Local LLM inference (`Ollama`), RAG (`Open WebUI` + `SearXNG`), document archiving (`Paperless-ngx`), DNS filtering (`Pi-hole`), monitoring (`Uptime Kuma`, `Scrutiny`, `Homepage`), custom Python telemetry services, and Discord Ops Bot |
| **ARM64 Storage Node** | CM3588 ARM64, 4× 1 TB NVMe RAID/Pool, Armbian 26.04 | Dedicated network storage, nightly config backup target, and VPN-isolated workload namespace with automated healthcheck & killswitch |
| **Network Edge** | Omada Hardware Controller + ER605 v2.0 Dual-WAN Router + EAP610 AP | Dual-WAN failover (`Primary <-> Backup`), VLAN/DNS management, and telemetry polling |
| **Solar Telemetry** | Inverter Wi-Fi/Modbus Logger | Real-time generation/battery polling, web dashboard, watchdog timer, and morning/evening Discord digests |
| **Proxmox VE Node** *(In Progress)* | Dedicated x86_64 Mini-Workstation | Isolated VM/LXC sandboxing for autonomous AI agent testing, lab networks, and reproducible snapshots |

---

## Key Engineering Highlights

- **Hardware-Isolated Dual-GPU Compute:** Dedicated Intel UHD 770 iGPU via persistent `udev` device nodes while reserving both NVIDIA RTX 2000 Ada GPUs (31.2 GiB total VRAM) exclusively for local `Ollama` 32B-class LLM inference and CUDA workloads.
- **Local AI + Private RAG:** Self-hosted `Open WebUI` backed by `Ollama` (`qwen2.5-coder:32b`, `qwen3:32b`, `nomic-embed-text`) and private `SearXNG` metasearch—zero external data leakage.
- **Automated Dual-WAN & Service Telemetry:** Custom Python systemd services + timers polling Omada controller metrics, WAN state transitions (alerting on failover within 60 seconds), and solar inverter output.
- **Network-Isolated ARM64 Storage Node:** VPN-bound service architecture (`nordlynx` interface binding + automated healthcheck timer + status API) ensuring isolated workloads cannot leak onto the residential WAN.
- **Automated Off-Node Backups:** Nightly configuration backups to the NAS plus automated daily `rclone` SFTP pull backups of remote Tailscale endpoints with 30-day retention and status reporting.
- **ChatOps & Daily Briefings:** Custom Discord bot and webhook pipelines delivering 7:00 AM system/task digests, solar generation summaries, backup completion reports, and real-time WAN failover alerts.

---

## Repository Structure

- [`CHANGELOG.md`](CHANGELOG.md) — Chronological engineering log of infrastructure builds, fixes, and upgrades
- [`ROADMAP.md`](ROADMAP.md) — Upcoming milestones (Proxmox VE VM sandboxes, AI workbench expansion, BMS telemetry, encrypted off-site cloud backup)
- [`docs/architecture.md`](docs/architecture.md) — Detailed node, storage, networking, and security design

---

*Maintained by [Dylan Kone](https://www.linkedin.com/in/dylankone/) · M.S. Information Systems Candidate (Expected July 2027)*
