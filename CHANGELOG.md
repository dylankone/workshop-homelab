# Changelog

All notable infrastructure, automation, AI, monitoring, and security changes in the workshop homelab are documented here. Entries are sanitized for public sharing.

---

## [2026-12-28] — Public Portfolio Repo & Voice-Note Pipeline Planning
### Added
- Created public `workshop-homelab` architecture & changelog repository to track homelab engineering milestones alongside private operational runbooks.
- Scoped a privacy-first local voice-note → Whisper → Ollama → task-extraction workflow on the backlog (pending trigger/privacy rules).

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
