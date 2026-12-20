# Codex Toolkit · Network Helper

**本地代理分步诊断** · [English](README.en.md)

独立社区项目 · v1.0.0 · Python 3.10+。在仓库根目录运行以下示例。

```sh
python diagnose.py --port 7890 --proxy http --report result.json
```

Windows 可双击 `check.cmd`。不带参数时尝试读取系统可见的代理配置。手动指定时请换成自己的 HTTP 或 SOCKS5 端口。报告只含协议、检查结果和退出码，拒绝覆盖已有文件。

| 可选命令 | 对外行为 |
|---|---|
| `python diagnose.py --port 7890 --proxy socks5 --online` | 经代理向 chatgpt.com 发送 HTTPS HEAD |
| `python diagnose.py --port 7890 --http` | 明文 HTTP HEAD，目标同上 |
| `python diagnose.py --port 7890 --ws example.org/socket` | 替换为你控制的 WSS 服务，测试 443 端口升级握手 |

在线检查需要 PATH 中可信的 curl。只使用无需认证的本机代理。请勿输入凭据、令牌或私人链接。WSS 最多等待约 8 秒。退出码 2 请检查参数，3 请检查监听端口，4 请检查 curl、协议和目标服务。0 表示取得所选检查结果，403 等状态仍表示受限。握手成功不能证明 Codex 登录、远程配对或长连接稳定。

## 测试输出

运行 `python -B test_toolkit.py`。图中为合成样本的测试输出。

![Test run](preview.svg)

[MIT](LICENSE) · [Privacy](PRIVACY.md) · [Changelog](CHANGELOG.md)

[Network Helper](https://github.com/sntdckbn82-arch/codex-network-helper) · [Workspace](https://github.com/sntdckbn82-arch/codex-workspace) · [Skills](https://github.com/sntdckbn82-arch/codex-skills) · [AGENTS.md](https://github.com/sntdckbn82-arch/awesome-agents-md) · [Backup](https://github.com/sntdckbn82-arch/codex-backup)
