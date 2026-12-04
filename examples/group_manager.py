from balthon import BotClient
from sqlthon import Connect, Field
from sqlthon.keywords import INT, STR, PRIMARY_KEY, AUTO_INCREMENT

TOKEN = "YOUR_BALE_BOT_TOKEN"
REQUIRED_CHANNELS = ("@balthon", "@saums_channel")

bot = BotClient(TOKEN)


db = Connect("moderation.db")
db.add_table(
    "warnings",
    ("id", INT, [PRIMARY_KEY, AUTO_INCREMENT]),
    ("chat_id", INT),
    ("user_id", INT),
    ("admin_id", INT),
    ("reason", STR),
    ("created_at", STR),
    if_not_exists=True,
)


def warnings_for(chat_id, user_id):
    return db.find_record(
        "warnings",
        condition=(Field("chat_id") == chat_id) & (Field("user_id") == user_id),
        sort=("id", "ASC"),
    )


async def is_admin(chat_id, user_id):
    member = await bot.get_chat_member(user_id, chat_id=chat_id)
    return member.status in ("creator", "administrator")


async def is_subscribed(user_id):
    """Return True only when the user belongs to both required channels."""
    for channel in REQUIRED_CHANNELS:
        member = await bot.get_chat_member(user_id, chat_id=channel)
        if member.status not in ("member", "administrator", "creator"):
            return False
    return True


async def get_target(update):
    reply = update.reply_to_message
    if reply is None or reply.author.id is None:
        await bot.reply("برای این دستور باید روی پیام کاربر ریپلای کنی.")
        return None

    target_id = reply.author.id

    if target_id == update.author.id:
        await bot.reply("نمی‌توانی این دستور را روی خودت اجرا کنی.")
        return None

    member = await bot.get_chat_member(target_id, chat_id=update.chat.id)
    if member.status in ("creator", "administrator"):
        await bot.reply("این دستور روی مدیران گروه قابل اجرا نیست.")
        return None

    return target_id


@bot.on_update()
async def group_moderator(update):
    if not update.text or update.author is None or update.author.id is None:
        return

    try:
        subscribed = await is_subscribed(update.author.id)
    except Exception:
        await bot.reply(
            "⚠️ در حال حاضر امکان بررسی عضویت وجود ندارد. لطفاً کمی بعد دوباره تلاش کن."
        )
        return

    if not subscribed:
        await bot.reply(
            "🔒 برای استفاده از ربات، ابتدا باید عضو هر دو کانال زیر شوی:\n\n"
            "1) @balthon\n"
            "2) @saums_channel\n\n"
            "بعد از عضویت، دوباره دستور را ارسال کن."
        )
        return

    if update.chat.type not in ("group", "supergroup"):
        return

    parts = update.text.strip().split(maxsplit=1)
    command = parts[0].split("@", 1)[0].lower()
    argument = parts[1].strip() if len(parts) > 1 else ""
    chat_id = update.chat.id

    if command in ("/start", "/help"):
        await bot.reply(
            "🛡️ مدیریت گروه\n\n"
            "برای دستورات هدف‌دار روی پیام کاربر ریپلای کن:\n"
            "/warn [دلیل] — اخطار\n"
            "/warns — نمایش اخطارها\n"
            "/unwarn — حذف آخرین اخطار\n"
            "/clearwarns — پاک‌کردن اخطارها\n"
            "/ban — مسدودسازی\n"
            "/unban USER_ID — رفع مسدودیت\n"
            "/kick — اخراج\n"
            "/mute — سکوت\n"
            "/unmute — رفع سکوت"
        )
        return

    commands = {
        "/warn", "/warns", "/unwarn", "/clearwarns",
        "/ban", "/unban", "/kick", "/mute", "/unmute",
    }
    if command not in commands:
        return

    if not await is_admin(chat_id, update.author.id):
        await bot.reply("⛔ فقط مدیران گروه می‌توانند از این دستورات استفاده کنند.")
        return

    if command == "/unban":
        if not argument.isdigit():
            await bot.reply("روش استفاده: /unban USER_ID")
            return

        result = await bot.unban_chat_member(
            int(argument), chat_id=chat_id, only_if_banned=True
        )
        await bot.reply(
            f"✅ کاربر {argument} رفع مسدودیت شد."
            if result.ok else "❌ رفع مسدودیت انجام نشد."
        )
        return

    target_id = await get_target(update)
    if target_id is None:
        return

    if command == "/warn":
        from datetime import datetime, timezone

        reason = argument or "بدون دلیل مشخص"
        db.add_record(
            "warnings",
            (None, chat_id, target_id, update.author.id, reason,
             datetime.now(timezone.utc).isoformat()),
        )
        db.save_to_database()
        count = len(warnings_for(chat_id, target_id))
        await bot.reply(
            f"⚠️ کاربر {target_id} اخطار گرفت.\n"
            f"تعداد اخطارها: {count}\n"
            f"دلیل: {reason}"
        )

    elif command == "/warns":
        rows = warnings_for(chat_id, target_id)
        if not rows:
            await bot.reply("✅ این کاربر اخطاری ندارد.")
            return

        lines = [f"⚠️ اخطارهای کاربر {target_id} ({len(rows)}):"]
        lines.extend(f"{i}. {row[4]} — {row[5]}" for i, row in enumerate(rows, 1))
        await bot.reply("\n".join(lines))

    elif command == "/unwarn":
        rows = db.find_record(
            "warnings",
            condition=(Field("chat_id") == chat_id) & (Field("user_id") == target_id),
            sort=("id", "DESC"),
            several=1,
        )
        if not rows:
            await bot.reply("این کاربر اخطاری ندارد.")
            return

        db.delete_record("warnings", condition=Field("id") == rows[0][0])
        db.save_to_database()
        await bot.reply("✅ آخرین اخطار حذف شد.")

    elif command == "/clearwarns":
        db.delete_record(
            "warnings",
            condition=(Field("chat_id") == chat_id) & (Field("user_id") == target_id),
        )
        db.save_to_database()
        await bot.reply("✅ تمام اخطارهای این کاربر پاک شدند.")

    elif command == "/ban":
        result = await bot.ban_chat_member(target_id, chat_id=chat_id)
        await bot.reply(
            f"🚫 کاربر {target_id} مسدود شد."
            if result.ok else "❌ مسدودسازی انجام نشد."
        )

    elif command == "/kick":
        result = await bot.ban_chat_member(target_id, chat_id=chat_id)
        if result.ok:
            await bot.unban_chat_member(
                target_id, chat_id=chat_id, only_if_banned=True
            )
            await bot.reply(f"👢 کاربر {target_id} از گروه اخراج شد.")
        else:
            await bot.reply("❌ اخراج کاربر انجام نشد.")

    elif command == "/mute":
        result = await bot.restrict_member(
            target_id,
            chat_id=chat_id,
            can_send_messages=False,
            can_send_audios=False,
            can_send_documents=False,
            can_send_photos=False,
            can_send_videos=False,
            can_send_video_notes=False,
            can_send_voice_notes=False,
            can_send_polls=False,
            can_send_other_messages=False,
            can_add_web_page_previews=False,
            use_independent_chat_permissions=True,
        )
        await bot.reply(
            f"🔇 کاربر {target_id} ساکت شد."
            if result.ok else "❌ سکوت کاربر انجام نشد."
        )

    elif command == "/unmute":
        result = await bot.restrict_member(
            target_id,
            chat_id=chat_id,
            can_send_messages=True,
            can_send_audios=True,
            can_send_documents=True,
            can_send_photos=True,
            can_send_videos=True,
            can_send_video_notes=True,
            can_send_voice_notes=True,
            can_send_polls=True,
            can_send_other_messages=True,
            can_add_web_page_previews=True,
            use_independent_chat_permissions=True,
        )
        await bot.reply(
            f"🔊 محدودیت کاربر {target_id} برداشته شد."
            if result.ok else "❌ رفع محدودیت انجام نشد."
        )


if __name__ == "__main__":
    try:
        bot.run()
    finally:
        db.close()
