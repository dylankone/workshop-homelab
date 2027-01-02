# Changelog

All notable infrastructure, automation, AI, monitoring, and security changes in the workshop homelab are documented here. Entries are sanitized for public sharing.

---

## [2027-01-01] — Live Job/Usage Telemetry, E-Ink Status Sync, Power & Streaming
### Added
- **Live Job & AI Usage Telemetry (`:8091` + Homepage):** Added `/jobs`, `/jobs/ui` (10-second auto-refresh progress bars), and `/usage` (daily and 7-day prompt, turn, tool-call, and token counters parsed from local agent transcripts) to `antigravity-status`, along with `Active Jobs` and `Antigravity Usage` dashboard tiles on **Homepage** and a `systemd` completion notifier (`transcode-done-notify.service`).
- **reMarkable 2 E-Ink Operational Dashboard & Backup:** Enabled persistent Wi-Fi root SSH, built `/usr/local/bin/remarkable-push-pdf`, and scheduled a 15-minute `systemd` timer (`remarkable-sync.timer`) that renders live Solar, WAN, Generator, Active Jobs, and open `TODO` status onto the E-Ink sleep screen (`suspended.png`) while backing up device notes to the 8 TB archive.
- **Browser-Based Local AI Terminal (`agy-local` Web) & Diagramming Stack:** Deployed `ttyd` (`agy-local-web.service` on `:7681`) running `agy-local` against local **Ollama (`qwen3:32b`)**, and added self-hosted **Excalidraw** (`:8084`) and **Draw.io** (`:8085`) via Docker Compose.
- **Cross-Host LAN Audio Sharing (`PipeWire-Pulse` TCP):** Exposed subnet-restricted PipeWire-Pulse TCP (`:4713`, LAN + Tailscale ACL) on the primary compute server to share its USB DAC (`AudioQuest DragonFly Black v1.5`) with the Threadripper workstation and Mobile Linux Workstation.
- **Low-Latency Workstation & VR Streaming:** Configured **ALVR `v20.14.1`** and **Sunshine** on the RTX 4090 workstation with **Moonlight** clients across the Mobile Linux Workstation, Android phone, and Meta Quest 3S.
### Fixed
- **Remote Endpoint SFTP Backup Deadlock (`rclone`):** Diagnosed recurring 6-hour SFTP hangs in `rclone v1.60.1-DEV` (zero active SSH sockets after idle/IO timeouts over slow links), tuned SFTP concurrency/chunking/timeouts, and upgraded `rclone` to **`v1.76.1`** to restore reliable automated pull backups.
- **Mobile Linux Workstation Sleep Drain (`suspend-then-hibernate`):** Diagnosed overnight `s2idle` battery drain, expanded `/swap.img` (`8 GiB` → `64 GiB`) with GRUB/initramfs resume offsets, configured `suspend-then-hibernate` (`45m` delay), and added `solaar` for Logi Bolt peripheral management.
- **Unattended Power-Loss Recovery & Headless Desktop/RDP Startup (Primary Server):**
  - Audited a full simulated power outage: confirmed BIOS AC power recovery (`Power On`), masked sleep/suspend targets, and verified all core `systemd` services, timers, and Docker containers (`unless-stopped`) restart automatically on boot.
  - Diagnosed why GUI/user-session services (`antigravity.service`, bound to `graphical-session.target`) did not launch unattended on boot and why enabling GDM auto-login conflicted with system **GNOME Remote Login** (`gnome-remote-desktop --system`, which forces a session kill on connect).
  - Prototyped and verified the fix in a disposable **Proxmox VE** Ubuntu Desktop clone (`autologin-rdp-test`) before touching the live server:
    - Enabled GDM auto-login (`AutomaticLoginEnable=true`) and switched from system Remote Login to user **Desktop Sharing** (`gnome-remote-desktop.service` on `:3389`, `mirror-primary`), backed by an unencrypted `Default_keyring` and disabled idle screen lock (`lock-enabled=false`, `idle-delay=0`) to avoid headless keyring/lock-screen blocks.
    - Forced a virtual `1080p` display on the **Intel UHD 770** (`video=HDMI-A-1:1920x1080@60D` in `/etc/default/grub`) so `gnome-shell` renders cleanly headlessly without a dummy HDMI plug and without consuming **RTX 2000 Ada** VRAM.
  - Verified end-to-end across a full server reboot (unattended session startup + clean Remmina RDP attach with zero force-stop prompts), then tore down the temporary Proxmox test VM.
### Removed
- **OpenCode (`:4096`):** Stopped and removed OpenCode from the primary compute server in favor of `agy-local` Web (`:7681`) and **Open WebUI** (`:3002`, Paperless-ngx RAG).

---

## [2026-12-31] — Phase 1 Host & Network Security Hardening
### Added
- **Automated Security Watchdog (`security-watchdog.timer`):** Deployed a 5-minute `systemd` timer polling the Omada Controller `insight/clients` API and `fail2ban` `sshd` jail state, dispatching immediate Discord alerts on any newly observed LAN MAC addresses or SSH ban events.
- **Internal HTTPS Reverse Proxy (`Caddy` + Dual-Host Pi-hole Local DNS):** Configured `Caddy` (`tls internal`) on the primary server for `*.workshop.local` service endpoints, synced matching local DNS A-records across both primary and Proxmox LXC `Pi-hole` instances for HA resolution, and distributed the local root CA to trusted Linux workstations.
- **Dedicated Touchscreen Kiosk & 3D-Printer Host (Surface Pro 11, Ubuntu 26.04.1 LTS):** Provisioned an Intel Core Ultra 7 Surface Pro 11 on a Surface Dock (`power-saver` profile, sleep targets masked, key-only SSH, `ufw`, `fail2ban`, `docker.io`, `v4l-utils`, and `Uptime Kuma` monitoring) running fullscreen Firefox kiosk mode (`Homepage`) and pre-wired for a Logitech BRIO 4K webcam (`/dev/v4l/by-id`) ahead of OctoPrint + Obico integration.
- **Gateway & Controller Firmware Hardening:** Updated the Omada ER605 v2.0 gateway to `2.4.11` (and Omada Controller), and added static DHCP reservations for the workstation and kiosk dock.
- **Key-Only SSH Enforcement:** Disabled password and keyboard-interactive SSH authentication (`PasswordAuthentication no`, `KbdInteractiveAuthentication no`) across the primary compute server, ARM64 storage node, mobile Linux workstation (`PermitRootLogin no`), and Proxmox VE hypervisor (`PermitRootLogin prohibit-password`).
- **Host Firewalls (`ufw`):**
  - **Primary Compute Server:** Enabled `ufw` (`default deny incoming`) scoped to the trusted LAN subnet, Tailscale overlay (`100.64.0.0/10`), Docker bridge networks, and the authorized remote service port.
  - **Mobile Linux Workstation:** Enabled `ufw` (`default deny incoming`) restricting SSH solely to the trusted LAN and Tailscale overlay, plus local `libvirt` (`virbr0`) VM networking.
  - **ARM64 Storage Node:** Preserved native `nftables` VPN killswitch isolation without overlapping `ufw` rules.
- **Intrusion Prevention (`fail2ban`):** Deployed and enabled `fail2ban` (`sshd` jail) on the primary compute server, ARM64 storage node, and Proxmox VE host.
- **Edge & Service Audit:** Audited the Omada ER605 gateway/EAP610 controller state and verified all DNS, telemetry, RAG, and VPN-isolated services remain healthy post-hardening.

---

## [2026-12-30] — Local AI Agent Evaluation & OpenCode Deployment
### Added
- **Sandboxed Agent Evaluation (Proxmox `ubuntu-sandbox`):** Benchmarked **Hermes Agent `v1.1.2`** vs. **OpenCode `v2.7.0`** against local **Ollama** (`qwen3:14b`, `32K` context window) with zero outbound SSH keys, mounts, or credentials.
  - **Hermes Agent `v1.1.2`:** Hard-required a `64K` context window and hit repeated batched `tool_call` wrapper loops on 14B local models; cleanly decommissioned after testing.
  - **OpenCode `v2.7.0`:** **4 / 4 PASS** using ~`4.8K` input tokens (`qwen3:14b`): basic reasoning (`47.65s` cold load, `20.8 tok/s`), multi-file workspace routing (`132s`), shell tool execution & link validation (`87s`, `0 broken`), and creating a new log note + rebuilding the index + verifying links (`168s`).
- **Dual-Endpoint OpenCode Setup:** Promoted **OpenCode `v2.7.0`** to the primary server alongside the lightweight Python agent, configured with both local **Ollama** endpoints — the always-on dual RTX 2000 Ada node (`qwen3:14b`, `qwen3:32b`, `qwen2.5-coder:32b`, `qwen2.5-coder:14b`) and the on-demand **RTX 4090** workstation (`qwen3:30b-a3b`, `qwen2.5-coder:32b`). Verified **Wake-on-LAN** cold boot and `qwen3:30b-a3b` inference (`18.86s` incl. cold load, ~2.5× faster than the 14B node), plus **Uptime Kuma** monitors for Proxmox VE, the RTX 4090 Ollama API, and the OpenCode Web UI.
- **Automated Paperless-ngx → Open WebUI RAG & Local Markdown Sync:** Built a zero-dependency Python sync pipeline (`systemd` timer, every 10 minutes) that pulls OCRed documents from **Paperless-ngx**, stores credentials in a `chmod 600` env file with a SHA-256-hashed Open WebUI API key, and mirrors each document to both:
  - an **Open WebUI** Knowledge collection (`Paperless Vault`), automatically embedded via **Ollama (`nomic-embed-text`)** for semantic RAG search; and
  - a local Markdown mirror with a generated `_index.md` so CLI/coding agents can directly read and search uploaded manuals and service records with zero API overhead.
- **Read-Only Backup Archive Share:** Exposed the additive portable work-drive backup mirror over Samba as a read-only share to prevent accidental deletion from client workstations.
- **Encrypted Off-Site Google Drive Backups (`rclone crypt`):** Configured a dedicated personal Google Cloud **OAuth Desktop Client** (published to avoid 7-day token expiry) and an **`rclone crypt`** remote encrypting both filenames and file contents into a structured `01_Backups_Encrypted/` hierarchy (`chmod 600` config, keys vaulted in NordPass). Scheduled a daily 5:30 AM `systemd` timer (`flock`-guarded, additive `rclone copy`, Discord `#backups` alerts) backing up workspace docs, Paperless-ngx text/media, nightly `.tar.zst` server configs, remote endpoint backups, and the portable work-drive archive (explicitly excluding regenerable ISOs, logs, and work-only folders).
- **High-Availability DNS Filtering (Dual-Host Pi-hole + Omada):** Verified primary **Pi-hole** live blocking on MainServer, deployed a lightweight unprivileged **Debian 12 Proxmox LXC** secondary **Pi-hole `v6.7`** (1 vCPU, 512 MiB RAM, `onboot=1`, `StevenBlack` blocklist, static IP outside DHCP pool), and switched the Omada ER605 `Default` LAN DHCP DNS via the Omada Controller API to use both hosts (Primary + Secondary) for zero-downtime ad-blocking failover. Added the secondary Pi-hole to **Homepage** and **Uptime Kuma** (20 monitors total).
- **Windows 11 Pro Golden Test VM (`win11-golden`) & Live Dashboard Widgets:** Completed **VM `101`** installation with **VirtIO drivers** and **QEMU Guest Agent** (`SYSTEM`-level hypervisor automation verified via `qm guest exec`), detached installer ISOs, and captured a live VSS-frozen **`win11-clean`** snapshot (OS disk + EFI + vTPM 2.0) for repeatable automated build testing and instant rollbacks. Added live cached `/pve/vm/<id>` status endpoints to `antigravity-status` (`:8091`) and **Homepage** widgets for both **VM `100` (`ubuntu-sandbox`)** and **VM `101` (`win11-golden`)**.
- **Mobile Linux Workstation Provisioning & Live Tailscale/SSHFS Mesh:** Provisioned an Ubuntu 26.04.1 LTS Mobile Linux Workstation (64 GB RAM, 12 GB workstation GPU, 2 TB NVMe primary + 512 GB scratch NVMe) with local `Ollama`, `OpenCode` (wired to local, MainServer, and Threadripper over Tailscale), KVM/`virt-manager`, and 4 auto-reconnecting `systemd --user` `sshfs` mounts (`Vault` RO, `Inbox` RW, live shared ops workspace, and `Paperless` OCR mirror) for zero-drift multi-machine operations.
- **Android OBD-II Diagnostic Companion (`ram1500-diag-mobile`):** Built a Kotlin/Material 3 Android app on the Threadripper node's user-space JDK 17 / Android SDK 35 / Gradle toolchain with rootless USB-C OBD-II serial capture (`OBDLink EX`), streaming live vehicle telemetry over Tailscale to the RTX 4090 RAG server (`qwen3:30b-a3b`) and verified end-to-end on a live vehicle.
### Removed
- Uninstalled **Hermes Agent `v1.1.2`** from the Proxmox Ubuntu sandbox VM (`3.4 GB` reclaimed; disk usage reduced from `6.0 GB` to `3.1 GB`).

---

## [2026-12-29] — Dedicated AI & Build Workstation Provisioning
### Added
- Provisioned a **12-core AMD Threadripper PRO** / 61 GiB RAM / **RTX 4090 (24 GB)** workstation on **Ubuntu 26.04.1 LTS** as an on-demand AI inference and build node.
- Dedicated a secondary 1 TB NVMe SSD (UUID-mounted at `/mnt/ai`) for local LLM weights, repositories, and build caches.
- Configured persistent **Wake-on-LAN** (`systemd` + `ethtool`), **Tailscale**, **Ollama (`0.40.26`)** on the RTX 4090, and **`craft-anything 0.7.0`** (GUI + CLI + MCP server, verified healthy via `doctor`).
- **Hot-Plug Read-Only Backup Pipeline (`udev` + `systemd`):** Added a UUID-matched `udev` rule and `systemd` oneshot service that automatically mounts a portable USB drive **read-only**, runs an additive `rsync` (`flock`-guarded, `--modify-window=2` for NTFS-to-ext4) to a dedicated 4 TB NVMe archive, unmounts cleanly on exit, and posts start/finish status with transfer stats and safe-to-unplug confirmation to Discord `#backups`.
- **Proxmox VE 9.3.1 Sandbox Node:** Provisioned a dedicated mini-workstation (13th-gen Intel i7 16c/24t, 30 GiB RAM, dual 1 TB NVMe) running **Proxmox VE 9.3.1** (Debian 13 *Trixie*) with dual LVM-thin VM pools (`local-lvm` + `vm-nvme`), `pve-no-subscription` repos, **Tailscale** remote access, and SMB 3.11 **`nas-backups`** storage for automated VM/LXC backups and golden snapshot rollbacks.
- **Automated Proxmox VMs, Backups & Monitoring:**
  - Built **VM `100` (`ubuntu-sandbox`)** hands-free via the official **Ubuntu 26.04 LTS Cloud Image + Proxmox Cloud-Init** (SSH key injection, DHCP, `qemu-guest-agent` verified with live freeze/thaw), and captured a **`clean-base`** snapshot for instant rollbacks.
  - Prepared **VM `101` (`win11-golden`)** with `q35`, OVMF UEFI, TPM 2.0, `virtio-win` drivers, and QEMU Guest Agent support for automated build testing.
  - Scheduled weekly `vzdump` backups (`sun 02:00`, `snapshot` + `zstd`, `keep-last=3`) to `nas-backups`, and added Proxmox + AI workstation widgets to **Homepage**.

---

## [2026-12-28] — Public Portfolio Repo, Voice-Note Planning & Solar FD Fix
### Added
- Created public `workshop-homelab` architecture & changelog repository to track homelab engineering milestones alongside private operational runbooks.
- Scoped a privacy-first local voice-note → Whisper → Ollama → task-extraction workflow on the backlog (pending trigger/privacy rules).
### Fixed
- **Solar Dashboard SQLite FD Exhaustion (`solar-dashboard`):** Diagnosed and resolved a recurring ~4h 45m HTTP hang caused by Python `sqlite3.connect()` context managers committing transactions without closing file descriptors (`solar.db` / `solar.db-wal` handles leaking every 30s until hitting the 1024 `EMFILE` limit). Wrapped all database connections in `contextlib.closing(...)`, enabled `daemon_threads = True` on `ThreadingHTTPServer`, and verified open file descriptors remain flat across write/query cycles.

---

## [2026-12-26] — Discord Ops Server Layout & Bot Deployment
### Added
- Deployed custom `workshop-discord-bot` container with role-scoped slash commands and audit logging.
- Segmented Discord webhook notifications into dedicated operational channels (system/WAN alerts, backup reports, solar digests, and status briefings).
- Scheduled automated 7:00 AM daily operational digest pulling open tasks and live host health.

---

## [2026-12-25] — Automated Remote Endpoint Backup Pipeline
### Added
- Onboarded remote Windows 11 endpoint over **Tailscale** with key-based OpenSSH SFTP access.
- Built `backup-remote-endpoint.timer` (daily 4:00 AM automated `rclone` SFTP pull backup with 30-day rolling history) and integrated live backup status into the local status API (`:8091`) and Discord `#backups` alerts.

---

## [2026-12-24] — Dual-WAN Failover Alerting Fix & Midday Ops
### Fixed
- Resolved a false-positive edge case in `wan-failover-alert.py` so Discord alerts trigger strictly on genuine primary/backup WAN transitions or link state changes.
### Verified
- Confirmed all core Docker stacks, NAS VPN isolation, and Omada telemetry endpoints reporting healthy.

---

## [2026-12-23] — Dual-GPU Local AI, Monitoring Stacks & Health Remediation
### Added
- **Local AI & RAG Stack:** Deployed `Ollama` across dual NVIDIA RTX 2000 Ada GPUs (31.2 GiB combined VRAM) with `qwen3:32b`, `qwen2.5-coder:32b`, and `nomic-embed-text`, paired with `Open WebUI` and private `SearXNG` web search.
- **Document & Network Stacks:** Deployed `Paperless-ngx` + Redis on dedicated NVMe storage, and `Pi-hole` for local DNS/ad-blocking.
- **Observability Stack:** Deployed `Homepage`, `Dockge`, `Uptime Kuma`, and `Scrutiny` (SMART disk health monitoring), plus `solar-dashboard` and `antigravity-status` systemd services.
- **GPU & Hardware Isolation:** Configured persistent `udev` rules (`/dev/dri/intel-render`, `/dev/dri/intel-card`) to isolate the Intel UHD 770 iGPU from the dual NVIDIA compute GPUs.
- **CUDA Speech & Translation Workers:** Configured GPU-accelerated `Whisper` containers (`whisper` / `whisper2`) and `LibreTranslate` for offline batch transcription/translation, then cleanly spun down workers once backlog processing completed.
### Fixed
- Remediated service health issues across MainServer and the ARM64 NAS node, confirming `0` failed systemd units and active VPN interface binding on the storage node.

---

## [2026-12-20] — MainServer Initial Build, GPU Isolation & Telemetry API
### Added
- **Compute & Always-On Hardening:** Provisioned MainServer (`HP Z2 SFF G9`, i5-12500, 32 GB RAM, initial single RTX 2000 Ada 16 GB prior to the Dec 23 dual-GPU upgrade) on Ubuntu 26.04.1 LTS with masked sleep/hibernate targets, disabled USB autosuspend for RTL8153/RTL9210 interfaces, and headless GNOME RDP (`:3389`, `AutomaticLoginEnable=false`).
- **Hardware Pinning:** Added persistent `udev` rule (`/etc/udev/rules.d/99-intel-igpu.rules`) separating Intel UHD 770 QuickSync from the NVIDIA compute GPU.
- **Monitoring & Fuel Telemetry:** Deployed `Cockpit` (`:9090` multi-host), `antigravity-status.service` (`:8091` with `/wan`, `/omada`, and **Predator 8750W Fuel Estimator UI** `/generator/ui` polling Solarman `AC Bypass / Line`), `solar-dashboard-watchdog.timer`, and nightly `.tar.zst` configuration backups (`backup-configs.timer`).

---

## [2026-12-18 – 2026-12-20] — Multi-Tier Windows → Ubuntu Storage Migration (~15.4 TB)
### Added
- **Zero-Data-Loss Staging & OS Migration:** Migrated ~15.4 TB from a single 28 TB NTFS CMR volume across heterogeneous staging targets (two internal 4 TB NVMe drives, two USB 1 TB NVMe enclosures, spare OS NVMe capacity, an 8 TB SMR staging HDD, and an ARM64 SMB 3.1.1 NAS) before cleanly installing Ubuntu 26.04.1 LTS on a dedicated 1 TB NVMe.
- **Filesystem Tuning & Persistent Mounts:** Formatted the 28 TB CMR array target and 8 TB SMR archival drive with `ext4 -m 0 -T largefile` (`noatime`, reclaiming ~1.3 TB of default root-reserved space on the 28 TB disk), formatted both 4 TB NVMe drives independently (`ext4 -m 0`, `noatime,discard`), and configured UUID-based `/etc/fstab` mounts (`nofail`, `_netdev,x-systemd.automount` for SMB).
- **Unattended 6-Stage `rsync` Restore:** Built an idempotent shell pipeline using `--whole-file --inplace --preallocate` with per-stage exit-code logging and Windows artifact exclusions. All 6 stages completed with exit code `0` over ~26h 09m:
  - Stage 1 (OS NVMe, `805 GB`): `258 MB/s`
  - Stage 2 (4 TB NVMe #1, `3.55 TB`): `125 MB/s`
  - Stage 3 (4 TB NVMe #2, NTFS-compressed, `3.00 TB`): `60.3 MB/s`
  - Stage 4 (8 TB SMR staging, manifest-exact, `3.50 TB`): delta-skipped
  - Stage 5 (NAS offload #1, `1.10 TB`): `45.6 GB` delta @ `101 MB/s`
  - Stage 6 (NAS offload #2, `1.45 TB`): `117 MB/s`
- **Role-Based Storage Layout & Monitoring:** Separated high-write/large-file workloads onto the CMR volume and sequential/backup workloads onto the SMR drive, disabled USB autosuspend for long transfers, and verified drive health across all internal disks via SMART monitoring (`Scrutiny`).

### Lessons Learned
- **Avoid NTFS compression on staging volumes:** Decompressing during restore halved sustained throughput (`60.3 MB/s` vs. `125 MB/s` uncompressed NVMe), more than doubling that stage's runtime.

---

## [2026-12-11 – 2026-12-15] — ARM64 NAS Foundation, VPN/Tailscale Split-Routing & Solar Telemetry
### Added
- **Bare-Metal ARM64 Provisioning:** Flashed Armbian Ubuntu 26.04 LTS to FriendlyELEC CM3588 eMMC via USB-C Maskrom mode (`RKDevTool`) and migrated root (`/`) to NVMe (`armbian-install`), retaining U-Boot/boot on eMMC.
- **Fault-Isolated NVMe Storage Pool:** Configured UUID-mounted `ext4` data drives merged via `mergerfs` (`category.create=mfs`, `minfreespace=20G`) with `fstrim.timer`, `smartmontools`, Samba + `wsdd-server`, and headless RDP.
- **VPN + Tailscale Coexistence & Failover Watchdog:**
  - Configured `NordLynx` (`fwmark 0x80000`) alongside `Tailscale` using a persistent policy-routing rule (`ip -4 rule add pref 5205 to 100.64.0.0/10 lookup 52`) and systemd ordering (`after-tailscale.conf`) so remote management stays reachable while isolated workloads stay pinned to `nordlynx`.
  - Built `nordvpn-healthcheck.timer` (2-minute watchdog) to detect stale `policy drop` nftables/DNS deadlocks after ISP/WAN failovers, verify raw WAN reachability, and cleanly bounce the tunnel and bound services.
- **24/7 Always-On Power Hardening:** Masked all 5 systemd sleep/hibernate targets and disabled `logind` / GNOME idle suspend.
- **Solar & Battery Telemetry (`solar-dashboard`):** Built Python + SQLite telemetry poller/dashboard (`5s` live poll, `30s` history logging) speaking SRNE Modbus RTU over Solarman V5 framing (`0x0100`, `0x0210`, `0xF02D` registers) for dual PowMr inverters (`SP5.2K` + `LVM5K-48V-N`) and 4× 51.2V 100Ah (`20.0 kWh`) rack batteries, plus documented the **Waveshare 4-CH RS485-to-ETH** wired expansion plan.
