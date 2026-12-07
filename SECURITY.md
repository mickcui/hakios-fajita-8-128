# Security, Privacy & Hardware Safety Policy

## Sensitive Data Rules

Never commit or publish any of the following in this repository:
- Device serial numbers, IMEI, real Wi-Fi/Bluetooth MAC addresses, real IPs, or SSIDs
- Passwords, private keys, tokens, or `local/` files
- Apple IPSW files, extracted iOS binaries/assets, or proprietary vendor firmware
- Raw unredacted phone logs, partition dumps, or personal `/private/var` backups

All local scratch runs, images, and raw logs must stay under the gitignored `work/` and `local/` directories.

## Hardware Testing Safety Baseline

All real-device operations follow the rules in [AGENTS.md](AGENTS.md):
- **RAM-first**: default testing runs from RAM via verified `ram-only=1` loaders without touching physical partitions.
- **Explicit opt-in for flash writes**: flashing `boot_a`, updating `system.apfs`, or repartitioning UFS requires explicit user confirmation and multi-fence verification (see `scripts/update_system_keep_data.py`).
- **Thermal & battery guardrails**: stop hardware runs if battery drops below 20% or SoC temperature exceeds 95 °C.
