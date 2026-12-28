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

- **`antigravity-status.service` (`:8091`):** Lightweight Python HTTP API aggregating host health, Omada WAN/client stats, dual-WAN state, generator fuel load estimation (`/generator/ui`, 5.9 gal tank), and remote backup status.
- **`wan-failover-alert.timer`:** 1-minute polling timer comparing primary vs. backup WAN state and dispatching immediate Discord alerts on failover or recovery.
- **`solar-dashboard.service` (`:8090`) + watchdog:** Polls inverter telemetry via SRNE Modbus RTU over Solarman V5 framing (`5s` live poll, `30s` SQLite history) and dispatches morning/evening generation summaries.
- **`backup-configs.timer`:** Nightly 3:30 AM archival (`.tar.zst` snapshots) of host/Docker configurations to the ARM64 NAS.
- **`backup-remote-endpoint.timer`:** Daily 4:00 AM `rclone` SFTP pull backup over Tailscale with 30-day rolling retention.

## 4. ARM64 Storage Pool & Policy-Based VPN/Tailscale Routing

- **Fault-Isolated NVMe Pool (`mergerfs`):** Three independent UUID-mounted `ext4` NVMe partitions merged under `category.create=mfs` (`minfreespace=20G`). If one drive fails, data on the remaining drives stays intact and readable.
- **Zero-Leak Split Routing:** `NordLynx` (`fwmark 0x80000`) handles isolated service traffic while `Tailscale` (`100.64.0.0/10`) routes cleanly via `ip -4 rule add pref 5205 to 100.64.0.0/10 lookup 52`.
- **Failover Recovery (`nordvpn-healthcheck.timer`):** Automatically clears stale `policy drop` nftables/DNS deadlocks after dual-WAN transitions and restarts bound services once raw WAN is confirmed reachable.

## 5. Solar & BMS Telemetry Architecture

- **Inverters:** Dual PowMr inverters (`POW-SunSmart SP5.2K` + `POW-LVM5K-48V-N`).
- **Battery Bank:** 4× 51.2V 100Ah (`20.0 kWh`) rack batteries, expandable up to 10+ packs (`50.0 kWh+`) via RS485 Link daisy-chaining.
- **Wired RS485 Expansion (Planned):** `Waveshare 4-CH RS485-to-ETH (B)` bridge to replace Wi-Fi stick polling with local Ethernet-to-RS485 telemetry. *(Safety note: Inverter/battery RJ45 ports carry RS485/CAN serial, never raw Ethernet.)*
