# Detailed Architecture

## 1. Design Principles

1. **Separation of Concerns:** Compute/AI orchestration lives on **MainServer** (`x86_64` + dual GPUs), persistent/isolated network storage lives on the **ARM64 NAS**, and experimental/untrusted agent workloads are slated for isolated **Proxmox VE** VMs.
2. **Hardware Pinning:** Intel QuickSync (`UHD 770`) is pinned via `udev` symlinks so media/video workloads never contend with the dual NVIDIA RTX 2000 Ada GPUs reserved for `Ollama`.
3. **Zero Secrets in Docs or Repos:** All credentials, tokens, and webhook URLs stay in host-local root/service files outside any Git repository.
4. **Automated Verification:** Every backup, failover monitor, and telemetry service exposes a local health endpoint or systemd watchdog timer feeding into `Uptime Kuma` and Discord alerts.

## 2. MainServer Storage Topology

| Mount | Capacity | Purpose |
|---|---:|---|
| `/` | 937 GB | Ubuntu OS, Docker runtime, local LLM weights |
| `/mnt/nvme4tb_1` | 3.7 TB | High-speed NVMe for `Paperless-ngx` & active caches |
| `/mnt/nvme4tb_2` | 3.6 TB | Secondary high-speed NVMe |
| `/mnt/storage8tb` | 7.3 TB | Bulk local storage & encrypted/versioned endpoint backups |
| `/mnt/nas` | 2.8 TB | SMB mount to ARM64 NVMe storage node |

## 3. Custom Automation & Telemetry Services

- **`antigravity-status.service` (`:8091`):** Lightweight Python HTTP API aggregating host health, Omada WAN/client stats, dual-WAN state, and remote backup status.
- **`wan-failover-alert.timer`:** 1-minute polling timer comparing primary vs. backup WAN state and dispatching immediate Discord alerts on failover or recovery.
- **`solar-dashboard.service` (`:8090`) + watchdog:** Polls inverter logger over TCP (`:8899`), serves a live web dashboard, and dispatches morning/evening generation summaries.
- **`backup-configs.timer`:** Nightly 3:30 AM archival of host/Docker configurations to the ARM64 NAS.
- **`backup-remote-endpoint.timer`:** Daily 4:00 AM `rclone` SFTP pull backup over Tailscale with 30-day rolling retention.
