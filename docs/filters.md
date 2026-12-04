# Filters

---

## Basic Message Filters

### `filters.text`

Checks whether the update contains text. If `pattern` is provided, the text must match the regular expression.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `pattern` | Optional | `None` | A regular-expression string or compiled regular expression. |

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.text())
async def handle_text(update):
    await bot.reply("You sent a text message.")
```

```python
@bot.on_update(filters.text(r"^hello"))
async def handle_hello(update):
    await bot.reply("Hello!")
```

### `filters.caption`

Checks whether the update contains a caption. If `pattern` is provided, the caption must match the regular expression.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `pattern` | Optional | `None` | A regular-expression string or compiled regular expression. |

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.caption())
async def handle_caption(update):
    await bot.reply("This media has a caption.")
```

### `filters.equals`

Checks whether the message text exactly matches the supplied text.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `text` | Required | — | The exact text to match. |

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.equals("Hello"))
async def handle_exact_text(update):
    await bot.reply("Exact match!")
```

### `filters.regex`

An alias for `filters.text(pattern)`. Checks the message text against a regular expression.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `pattern` | Required | — | A regular-expression string or compiled regular expression. |

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.regex(r"\d+"))
async def handle_number(update):
    await bot.reply("Your message contains a number.")
```

### `filters.command`

Checks whether the message is a command. When `command` is omitted, any text beginning with `/` is accepted. When provided, the command name must match exactly, with or without arguments.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `command` | Optional | `None` | Command name without the leading `/`. |

**Returns:** `Filter`.

**Raises:** `ValueError` if `command` starts with `/`.

**Example:**

```python
@bot.on_update(filters.command("start"))
async def start(update):
    await bot.reply("Welcome!")
```

### `filters.is_referral`

Checks whether the message is a `/start` command followed by an additional payload.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.is_referral())
async def referral(update):
    await bot.reply("Referral start detected.")
```

---

## Chat Type Filters

### `filters.private`

Accepts updates whose `chat_type` is `private`.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.private())
async def private_message(update):
    await bot.reply("This is a private chat.")
```

### `filters.group`

Accepts updates whose `chat_type` is `group`.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.group())
async def group_message(update):
    await bot.reply("This is a group.")
```

### `filters.channel`

Accepts updates whose `chat_type` is `channel`.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.channel())
async def channel_post(update):
    await bot.reply("Channel update received.")
```

---

## Member and Chat Membership Filters

### `filters.new_member`

Checks whether `new_chat_members` is not `None`.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.new_member())
async def welcome_new_member(update):
    await bot.reply("Welcome!")
```

### `filters.left_member`

Checks whether `left_chat_member` is not `None`.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.left_member())
async def member_left(update):
    await bot.reply("A member left the chat.")
```

### `filters.is_joined`

Asynchronously checks whether the user is a member, creator, or administrator in **all** specified chats.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `*chat_ids` | Required | — | One or more numeric chat IDs or chat usernames beginning with `@`. |

**Returns:** `Filter` (asynchronous).

**Raises:** `ValueError` if no chat IDs are provided or an ID is neither numeric nor prefixed with `@`.

**Example:**

```python
@bot.on_update(filters.is_joined("@channel_one", -100123456789))
async def joined_all(update):
    await bot.reply("You are a member of all required chats.")
```

### `filters.not_is_joined`

Asynchronously checks whether the user is not a member, creator, or administrator in **all** specified chats.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `*chat_ids` | Required | — | One or more numeric chat IDs or chat usernames beginning with `@`. |

**Returns:** `Filter` (asynchronous).

**Raises:** `ValueError` if no chat IDs are provided or an ID is neither numeric nor prefixed with `@`.

**Example:**

```python
@bot.on_update(filters.not_is_joined("@channel_one"))
async def not_joined(update):
    await bot.reply("You are not a member of the channel.")
```

### `filters.is_admin`

Checks whether the user is an administrator in the current non-private chat. The check is performed through `get_chat_member`.

**Parameters:** None.

**Returns:** `Filter` (asynchronous).

**Example:**

```python
@bot.on_update(filters.is_admin())
async def admin_only(update):
    await bot.reply("Administrator command.")
```

### `filters.is_member`

Checks whether the user has the `member` status in the current non-private chat.

**Parameters:** None.

**Returns:** `Filter` (asynchronous).

**Example:**

```python
@bot.on_update(filters.is_member())
async def members_only(update):
    await bot.reply("Member access granted.")
```

### `filters.is_creator`

Checks whether the user has the `creator` status in the current non-private chat.

**Parameters:** None.

**Returns:** `Filter` (asynchronous).

**Example:**

```python
@bot.on_update(filters.is_creator())
async def creator_only(update):
    await bot.reply("Chat creator detected.")
```

### `filters.is_restricted`

Checks whether the user has the `restricted` status in the current non-private chat.

**Parameters:** None.

**Returns:** `Filter` (asynchronous).

**Example:**

```python
@bot.on_update(filters.is_restricted())
async def restricted_user(update):
    await bot.reply("This user has restricted status.")
```

### `filters.user_id`

Accepts updates from the specified user ID.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `id` | Required | — | Numeric user ID. A numeric string is also accepted. |

**Returns:** `Filter`.

**Raises:** `ValueError` if `id` is not numeric.

**Example:**

```python
@bot.on_update(filters.user_id(123456789))
async def specific_user(update):
    await bot.reply("Your ID matches.")
```

### `filters.chat_id`

Accepts updates from the specified chat ID.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `id` | Required | — | Numeric chat ID. A numeric string is also accepted. |

**Returns:** `Filter`.

**Raises:** `ValueError` if `id` is not numeric.

**Example:**

```python
@bot.on_update(filters.chat_id(123456789))
async def specific_chat(update):
    await bot.reply("This is the selected chat.")
```

---

## Update Content Filters

### `filters.callback_query`

Checks whether the update contains a callback query. If `button_data` is provided, the callback data must match it exactly.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `button_data` | Optional | `None` | Exact callback data to match. |

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.callback_query("confirm"))
async def confirm_callback(update):
    await bot.answer_callback_query(update.callback_query.id, "Confirmed")
```

### `filters.pre_checkout_query`

Checks whether the update contains a pre-checkout query.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.pre_checkout_query())
async def checkout(update):
    await bot.answer_pre_checkout_query(
        update.pre_checkout_query.id,
        ok=True
    )
```

### `filters.contact`

Checks whether the update contains a contact. If `phone_number` is provided, the contact's phone number must match exactly.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `phone_number` | Optional | `None` | Exact phone number to match. |

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.contact())
async def received_contact(update):
    await bot.reply("Contact received.")
```

### `filters.location`

Checks whether the update contains a location.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.location())
async def received_location(update):
    await bot.reply("Location received.")
```

### `filters.forward`

Checks whether the update contains a forwarded message by testing `forward_date`.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.forward())
async def forwarded(update):
    await bot.reply("Forwarded message received.")
```

### `filters.reply`

Checks whether the update is a reply to another message.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.reply())
async def reply_received(update):
    await bot.reply("You replied to a message.")
```

### `filters.document`

Checks whether the update contains a document.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.document())
async def received_document(update):
    await bot.reply("Document received.")
```

### `filters.audio`

Checks whether the update contains an audio file.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.audio())
async def received_audio(update):
    await bot.reply("Audio received.")
```

### `filters.photo`

Checks whether the update contains a photo.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.photo())
async def received_photo(update):
    await bot.reply("Photo received.")
```

### `filters.voice`

Checks whether the update contains a voice message.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.voice())
async def received_voice(update):
    await bot.reply("Voice message received.")
```

### `filters.video`

Checks whether the update contains a video.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.video())
async def received_video(update):
    await bot.reply("Video received.")
```

### `filters.animation`

Checks whether the update contains an animation.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.animation())
async def received_animation(update):
    await bot.reply("Animation received.")
```

### `filters.sticker`

Checks whether the update contains a sticker.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.sticker())
async def received_sticker(update):
    await bot.reply("Sticker received.")
```

### `filters.successful_payment`

Checks whether the update contains a successful payment.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.successful_payment())
async def payment_received(update):
    await bot.reply("Payment received.")
```

### `filters.invoice`

Checks whether the update contains an invoice.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.invoice())
async def invoice_received(update):
    await bot.reply("Invoice received.")
```

### `filters.entity`

Checks whether the update contains message entities.

**Parameters:** None.

**Returns:** `Filter`.

**Example:**

```python
@bot.on_update(filters.entity())
async def entities_received(update):
    await bot.reply("Message entities detected.")
```

---

## State Filters

### `filters.at_state`

Checks the state associated with the update's user using the provided `StateManager`.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `manager` | Required | — | The `StateManager` instance used to retrieve the user's state. |
| `state` | Optional | `None` | State name to match. If omitted, accepts any non-`None` state. |

**Returns:** `Filter` (asynchronous).

**Example:**

```python
@bot.on_update(filters.at_state(state_manager, "waiting_for_name"))
async def get_name(update):
    await bot.reply("Please enter your name.")
```

---

## Filter Composition

Every factory in `filters` returns a `Filter` object. Filter objects can be combined using Python operators.

### AND (`&`)

Both filters must return `True`. The second filter is evaluated only if the first one passes.

```python
@bot.on_update(filters.private() & filters.text())
async def private_text(update):
    await bot.reply("Text received in a private chat.")
```

### OR (`|`)

At least one filter must return `True`. The second filter is evaluated only if the first one fails.

```python
@bot.on_update(filters.photo() | filters.document())
async def media_received(update):
    await bot.reply("Photo or document received.")
```

### NOT (`~`)

Inverts the result of a filter.

```python
@bot.on_update(~filters.command())
async def non_command(update):
    await bot.reply("This is not a command.")
```

### Combining Multiple Operators

Use parentheses to make complex filter expressions clear.

```python
@bot.on_update(
    filters.private() & (filters.text() | filters.photo())
)
async def private_content(update):
    await bot.reply("Text or photo received in a private chat.")
```

---

## General Notes

- Import the filter collection with `from balthon import filters` if it is exported by the package.
- Filter factories return `Filter` instances, which support `&`, `|`, and `~`.
- Filters that perform API or state lookups are asynchronous: `is_joined`, `not_is_joined`, `is_admin`, `is_member`, `is_creator`, `is_restricted`, and `at_state`.
- The filter composition system supports both synchronous and asynchronous filters. A composed filter becomes asynchronous if at least one operand is asynchronous.
- `filters.text()` and `filters.caption()` accept either a regular-expression string or a compiled regular expression.
- `filters.command()` expects the command name without `/`. For example, use `filters.command("start")`, not `filters.command("/start")`.
- `filters.is_joined()` requires the user to have an accepted membership status in every supplied chat. `filters.not_is_joined()` also checks every supplied chat.
- Membership filters use Bale chat-member status values. `is_admin()` checks only `administrator`; `is_creator()` checks only `creator`; `is_member()` checks only `member`; and `is_restricted()` checks only `restricted`.
