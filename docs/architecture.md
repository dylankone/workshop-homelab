# Detailed Architecture

## 1. Design Principles

1. **Separation of Concerns:** Always-on compute and automation live on **MainServer** (`x86_64` + dual GPUs), burst inference and mobile builds run on the Wake-on-LAN **AI & Build Workstation**, persistent/VPN-isolated storage lives on the **ARM64 NAS**, and untrusted agents, Windows test builds, and HA secondary DNS run in isolated **Proxmox VE** VMs/LXCs.
2. **Hardware Pinning:** Intel QuickSync (`UHD 770`) is pinned via `udev` symlinks so video workloads never contend with the dual NVIDIA RTX 2000 Ada GPUs reserved for `Ollama`.
3. **Zero Secrets in Docs or Repos:** All credentials, tokens, OAuth configs, and webhook URLs stay in host-local root/service files (`chmod 600`) outside any Git repository.
4. **Automated Verification:** Every backup, failover monitor, and telemetry service exposes a local health endpoint or systemd watchdog timer feeding into `Uptime Kuma` (20 monitors) and Discord alerts.

## 2. MainServer Storage Topology

| Mount | Capacity | Purpose |
|---|---:|---|
| `/` | 937 GB | Ubuntu OS, Docker runtime, local LLM weights |
| `/mnt/nvme4tb_1` | 3.7 TB | High-speed NVMe for `Paperless-ngx` & active caches |
| `/mnt/nvme4tb_2` | 3.6 TB | Secondary high-speed NVMe: structured **`Vault/`** (read-only SMB/SSHFS) & **`Inbox/`** (writable drop folder) |
| `/mnt/storage8tb` | 7.3 TB | Bulk local storage & versioned remote endpoint backups |
| `/mnt/nas` | 2.8 TB | SMB mount to ARM64 NVMe storage node |

## 3. Custom Automation & Telemetry Services

- **`antigravity-status.service` (`:8091`):** Lightweight Python HTTP API aggregating host health, Omada WAN/client stats, dual-WAN state, generator fuel load estimation (`/generator/ui`, 5.9 gal tank), remote backup status, and cached Proxmox VM status (`/pve/vm/<id>`).
- **`wan-failover-alert.timer`:** 1-minute polling timer comparing primary vs. backup WAN state and dispatching immediate Discord alerts on failover or recovery.
- **`solar-dashboard.service` (`:8090`) + watchdog:** Polls inverter telemetry via SRNE Modbus RTU over Solarman V5 framing (`5s` live poll, `30s` SQLite history) and dispatches morning/evening generation summaries.
- **`paperless-openwebui-sync.timer`:** 10-minute Python sync pulling OCRed documents from `Paperless-ngx` into both Open WebUI's `#Paperless Vault` RAG collection (`nomic-embed-text`) and a local Markdown mirror (`_index.md`).
- **`backup-configs.timer`:** Nightly 3:30 AM archival (`.tar.zst` snapshots) of host/Docker configurations to the ARM64 NAS.
- **`backup-work-drive.service`:** UUID-matched `udev` hot-plug rule mounting portable drives read-only and running an additive `rsync` into the `Vault` archive with Discord safe-to-unplug confirmation.
- **`backup-remote-endpoint.timer`:** Daily 4:00 AM `rclone` SFTP pull backup over Tailscale with 30-day rolling retention.
- **`backup-gdrive-crypt.timer`:** Daily 5:30 AM `flock`-guarded `rclone crypt` off-site backup encrypting filenames and contents zero-knowledge to cloud storage (excluding regenerable ISOs and logs).

## 4. ARM64 Storage Pool & Policy-Based VPN/Tailscale Routing

- **Fault-Isolated NVMe Pool (`mergerfs`):** Three independent UUID-mounted `ext4` NVMe partitions merged under `category.create=mfs` (`minfreespace=20G`). If one drive fails, data on the remaining drives stays intact and readable.
- **Zero-Leak Split Routing:** `NordLynx` (`fwmark 0x80000`) handles isolated service traffic while `Tailscale` (`100.64.0.0/10`) routes cleanly via `ip -4 rule add pref 5205 to 100.64.0.0/10 lookup 52`.
- **Failover Recovery (`nordvpn-healthcheck.timer`):** Automatically clears stale `policy drop` nftables/DNS deadlocks after dual-WAN transitions and restarts bound services once raw WAN is confirmed reachable.

## 5. Solar & BMS Telemetry Architecture

- **Inverters:** Dual PowMr inverters (`POW-SunSmart SP5.2K` + `POW-LVM5K-48V-N`).
- **Battery Bank:** 4× 51.2V 100Ah (`20.0 kWh`) rack batteries, expandable up to 10+ packs (`50.0 kWh+`) via RS485 Link daisy-chaining.
- **Wired RS485 Expansion (Planned):** `Waveshare 4-CH RS485-to-ETH (B)` bridge to replace Wi-Fi stick polling with local Ethernet-to-RS485 telemetry. *(Safety note: Inverter/battery RJ45 ports carry RS485/CAN serial, never raw Ethernet.)*

## 6. Multi-Node AI, Proxmox HA & Tailscale Workstation Mesh

- **Dual-Endpoint Local AI (`OpenCode` + `Ollama`):** MainServer runs 24/7 on dual RTX 2000 Ada GPUs (`OpenCode` Web UI on `:4096`), while the **Threadripper PRO + RTX 4090** node wakes on demand via WoL for burst `qwen3:30b-a3b` / `qwen2.5-coder:32b` inference and Android SDK/Gradle builds.
- **Proxmox VE 9.3.1 Sandboxes & HA DNS:** Runs isolated Cloud-Init Ubuntu (`clean-base`) and Windows 11 Pro (`win11-clean` VSS + QEMU Guest Agent) VMs alongside an unprivileged Debian 12 LXC secondary `Pi-hole` paired with MainServer's primary `Pi-hole` via Omada DHCP DNS.
- **Mobile Linux Workstation Mesh:** Connects over Tailscale (direct LAN speed at home, encrypted relay away) using 4 auto-reconnecting `systemd --user` `sshfs` mounts (`Vault` RO, `Inbox` RW, live shared ops workspace, and `Paperless` OCR mirror) so AI agents and file managers share a single source of truth across machines.
