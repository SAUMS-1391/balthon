# **Bauson**

An asynchronous Python library for building bots on the Bale messenger.

## Quick Start

```python
from bauson import BotClient

bot = BotClient("TOKEN")

@bot.on_update()
async def main(update):
    await bot.send_message("Hello World")

bot.run()
```

## [Documentions](https://bauson.readthedocs.io/)

## [Support](mailto:BausonSupport@gmail.com)

## Installation

```bash
pip install balthon
```
