# **Balthon**

An asynchronous Python library for building bots on the Bale messenger.

## Quick Start

```python
from balthon import BotClient

bot = BotClient("TOKEN")

@bot.on_update()
async def main(update):
    await bot.send_message("Hello World")

bot.run()
```

## [Documentions](https://balthon.readthedocs.io/)

## [Support](mailto:BalthonSupport@gmail.com)

## Installation

```bash
pip install balthon
```
