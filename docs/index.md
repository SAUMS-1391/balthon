# balthon

**balthon** یک پکیج همزمان هست برای ربات سازی در پیام‌رسان بله

## شروع سریع

```python
from balthon import BotConnect

bot = BotConnect('TOKEN')

@bot.on_update()
async def hello_world(update):
    await bot.reply('Hello')

bot.run()
```
