# **balthon**

**balthon** is a Python library for building bots on the Bale messenger.

## Features

- **Simplicity:** Easy to learn and use.
- **Extensibility:** A wide range of features and capabilities.
- **Synchronous & Asynchronous:** Supports both synchronous and asynchronous programming.

## Quick Start

```python
from balthon import BotClient

bot = BotClient('TOKEN')

@bot.on_update()
async def hello_world(update):
    await bot.send_message('Hello World')

bot.run()
```

**only replace `TOKEN` with original token.**
