# Codex Toolkit · Network Helper

[中文](README.md) · Independent community project · v1.0.0

Check a local HTTP or SOCKS5 proxy. By default only loopback TCP is tested. Use Python 3.10+ from the repository root.

```sh
python diagnose.py --port 7890 --proxy http --report result.json
```

Online flags require curl. --online sends HTTPS HEAD to chatgpt.com. --http sends unencrypted HTTP. --ws accepts a trusted WSS host/path only. No proxy credentials. Check status codes separately.

Run `python -B test_toolkit.py` for local checks. The preview shows synthetic test output.

![Test run](preview.svg)

[MIT](LICENSE) · [Privacy](PRIVACY.md) · [Changelog](CHANGELOG.md)

[Network Helper](https://github.com/sntdckbn82-arch/codex-network-helper) · [Workspace](https://github.com/sntdckbn82-arch/codex-workspace) · [Skills](https://github.com/sntdckbn82-arch/codex-skills) · [AGENTS.md](https://github.com/sntdckbn82-arch/awesome-agents-md) · [Backup](https://github.com/sntdckbn82-arch/codex-backup)
