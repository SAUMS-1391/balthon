# **Bauson**

[**Bauson**](https://ble.ir/bauson) — An asynchronous Python library for building bots on the Bale messenger.

---

## 🪞 Availability on Payagit

This project is also available on **Payagit**:

Payagit repository: [Bauson on Payagit](https://payagit.pn-src.ir/saums-1391/bauson)

> This is a mirror of the primary repository. GitHub remains the source of truth for development and issue tracking.

---

## 🚀 Quick Start

```python
from bauson import BotClient

bot = BotClient("TOKEN")

@bot.on_update()
async def main(update):
    await bot.send_message("Hello World")

bot.run()
```

---

## 📚 [Documentions](https://bauson.readthedocs.io/)

---

## 📬 Contact & Support

| Channel | Link |
| --- | --- |
| 👥 Bale Group | [Bale Group](https://ble.ir/bauson_group) |
| 💡 Discussions | [GitHub Discussions](https://github.com/SAUMS-1391/bauson/discussions) |
| 🐞 Issues | [GitHub Issues](https://github.com/SAUMS-1391/bauson/issues) |
| 📧 Email | [BausonSupport@gmail.com](mailto:BausonSupport@gmail.com) |

---

## 📦 Installation

```bash
pip install bauson
```
