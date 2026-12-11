# Methods

---

## Initialization and Update Handling
### `BotClient`

Creates a new Bale bot client.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `token` | Required | — | Bot token issued by Bale. |
| `use_webhook` | Optional | — | Enables webhook mode when set to `True`. |
| `global_queue_maxsize` | Optional | `5000` | Maximum size of the global update queue. |
| `user_queue_maxsize` | Optional | `20` | Maximum number of queued updates per user. |
| `limit` | Optional | `20` | Rate-limiter capacity/configuration. |
| `limit_rate` | Optional | `20` | Rate-limiter refill/rate configuration. |
| `base_url` | Optional | `"https://tapi.bale.ai"` | Bale Bot API base URL. |
| `request_timeout` | Optional | `30.0` | HTTP request timeout in seconds. |
| `parse_mode` | Optional | `None` | Default message parsing mode. |

**Returns:** A `BotClient` instance.

**Example:**

```python
bot = BotClient("YOUR_BOT_TOKEN")
```

### `on_update`

Registers an update handler.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `filter_func` | Optional | `()` | One or more filter functions used to decide whether the handler should process an update. |

The decorated function receives the update object. The current update context is also used by methods that automatically resolve `chat_id`.

**Returns:** The decorator/registered handler.

**Example:**

```python
@bot.on_update()
async def handle_update(update):
    await bot.reply("Hello!")
```
### `on_limit`

Limits how often a registered update handler can run for each user within a time window. Apply `on_limit` immediately below `on_update` in the decorator stack.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `time` | Optional | `60` | Length of the rate-limit window in seconds. |
| `count` | Optional | `5` | Maximum number of allowed handler executions per user during the window. |
| `delete_message` | Optional | `False` | Deletes a rejected message when it has a message ID. |
| `text` | Optional | `"❌ تا {rest_time} ثانیه دیگه صبر کن..."` | Warning sent on the first rejected update in the current limit period. `{rest_time}` is replaced with the remaining wait time in seconds. |

The limit is tracked separately for each user. Updates without a known user ID are passed to the handler without rate limiting. Once a user reaches the limit, further updates are ignored until the time window allows another execution. The warning is sent only once while that user remains over the limit.

**Returns:** A decorator for the update handler.

**Example:**

```python
@bot.on_update()
@bot.on_limit(time=60, count=5, delete_message=True)
async def handle_update(update):
    await bot.reply("Hello!")
```

### `get_updates`

Gets updates from the Bale Bot API.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `offset` | Optional | `None` | Identifier of the first update to return. |
| `limit` | Optional | `None` | Maximum number of updates to retrieve. |
| `timeout` | Optional | `None` | Long-polling timeout. |
| `request_timeout` | Optional | `None` | HTTP request timeout for this call. |

**Returns:** The updates returned by the API.

**Example:**

```python
await bot.get_updates(offset=0, limit=20, timeout=10)
```
### `get_me`

Gets information about the current bot.

**Parameters:** None.

**Returns:** Bot information returned by Bale.



**Example:**

```python
await bot.get_me()
```

---

## Sending Messages and Content
### `send_message`

Sends a text message.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `text` | Required | — | Non-empty text of the message. Empty strings and non-string values are rejected. |
| `chat_id` | Optional | `None` | Destination chat ID. Resolved from the active update when omitted inside a handler. |
| `markup` | Optional | `None` | Keyboard markup to attach. |
| `reply_to_message_id` | Optional | `None` | ID of the message to reply to. |
| `reply_markup` | Optional | `None` | Alternative parameter for reply keyboard markup. |
| `message_thread_id` | Optional | `None` | Topic/thread identifier for a forum chat. |

**Returns:** `MessageResponse`.

**Example:**

```python
await bot.send_message("Hello!", chat_id=123456789)
```
### `reply`

Replies to the message in the current update.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `text` | Required | — | Non-empty reply text. |
| `markup` | Optional | `None` | Keyboard markup to attach. |
| `reply_markup` | Optional | `None` | Alternative reply keyboard markup; when supplied, it takes precedence over `markup`. |

The client's configured `parse_mode` is applied to the reply. The method returns `None` when there is no active message context; otherwise it sends the reply.

**Example:**

```python
await bot.reply("Hello!")
```

### `input`

Sends an optional prompt and waits for a response of the requested content type from the sender of the current update.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `text` | Required | — | Prompt text; an empty string waits without sending a prompt. |
| `chat_id` | Optional | `None` | Destination chat for the prompt. In group or channel handlers, provide it explicitly. |
| `wait_for` | Optional | `None` | Chat ID used to match the incoming response; defaults to the current update's chat ID. |
| `time_out` | Optional | `10` | Maximum wait in seconds. Use `None` to wait indefinitely. |
| `type` | Optional | `'text'` | Expected response type: `'text'`, `'image'`, `'document'`, or `'video'`. |

The response must come from the sender identified by the current update. The update must contain a known user ID. A timeout raises `TimeoutError`. If the incoming update does not contain the requested content type, the method continues waiting.

**Returns:** The received text for `type='text'`, or the corresponding media value from the update for `image`, `document`, or `video`.

**Example:**

```python
answer = await bot.input("What is your name?")
photo = await bot.input("Send an image", type="image")
document = await bot.input("Send a document", type="document")
video = await bot.input("Send a video", type="video")
```

### `forward_message`

Forwards a message from one chat to another.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `from_chat_id` | Required | — | Chat containing the original message. |
| `message_id` | Required | — | ID of the message to forward. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the current update. |
| `message_thread_id` | Optional | `None` | Destination topic/thread identifier, when sending to a forum chat. |

**Returns:** `MessageResponse`.

**Example:**

```python
await bot.forward_message(987654321, 101, chat_id=123456789)
```
### `copy_message`

Copies a message from one chat to another.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `from_chat_id` | Required | — | Chat containing the original message. |
| `message_id` | Required | — | ID of the message to copy. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the current update. |
| `reply_markup` | Optional | `None` | Keyboard markup attached to the copied message. |
| `message_thread_id` | Optional | `None` | Destination topic/thread identifier, when sending to a forum chat. |

**Returns:** `MessageResponse`.

**Example:**

```python
await bot.copy_message(987654321, 101, chat_id=123456789)
```
### `send_photo`

Sends a photo.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file` | Optional* | `None` | Photo file path, file identifier, or supported file value. |
| `chat_id` | Optional | `None` | Destination chat ID; resolved from the current update when omitted in a handler. |
| `from_chat_id` | Optional | `None` | Source chat ID when using a photo from another chat. |
| `caption` | Optional | `None` | Caption displayed with the photo. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |
| `markup` | Optional | `None` | Keyboard markup. |
| `is_local_file` | Optional | `False` | Set to `True` when `file` is a local filesystem path. |

**Returns:** `SendMediaResult`.

*Provide the photo through `file` when sending media; `file` may be omitted only when the implementation receives an equivalent supported value.*

**Example:**

```python
await bot.send_photo(
    file="photos/sunset.jpg",
    chat_id=123456789,
    caption="A beautiful sunset",
    is_local_file=True
)
```
### `send_audio`

Sends an audio file.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file` | Optional* | `None` | Audio file path or Bale file identifier. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the active update. |
| `caption` | Optional | `None` | Audio caption. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |
| `markup` | Optional | `None` | Keyboard markup. |
| `is_local_file` | Optional | `False` | Indicates that `file` is a local path. |

**Returns:** `SendMediaResult`.

**Example:**

```python
await bot.send_audio(
    file="audio/song.mp3", chat_id=123456789, caption="A sample audio", is_local_file=True
)
```
### `send_document`

Sends a document.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file` | Optional* | `None` | Document path or Bale file identifier. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the active update. |
| `caption` | Optional | `None` | Document caption. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |
| `markup` | Optional | `None` | Keyboard markup. |
| `is_local_file` | Optional | `False` | Indicates that `file` is a local path. |

**Returns:** `SendMediaResult`.

**Example:**

```python
await bot.send_document(
    file="documents/report.pdf", chat_id=123456789, caption="Monthly report", is_local_file=True
)
```
### `send_video`

Sends a video.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file` | Optional* | `None` | Video path or Bale file identifier. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the active update. |
| `caption` | Optional | `None` | Video caption. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |
| `markup` | Optional | `None` | Keyboard markup. |
| `is_local_file` | Optional | `False` | Indicates that `file` is a local path. |

**Returns:** `SendMediaResult`.

**Example:**

```python
await bot.send_video(
    file="videos/demo.mp4", chat_id=123456789, caption="Demo video", is_local_file=True
)
```
### `send_animation`

Sends an animation.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file` | Optional* | `None` | Animation path or Bale file identifier. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the active update. |
| `caption` | Optional | `None` | Animation caption. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |
| `markup` | Optional | `None` | Keyboard markup. |
| `is_local_file` | Optional | `False` | Indicates that `file` is a local path. |

**Returns:** `SendMediaResult`.

**Example:**

```python
await bot.send_animation(
    file="animations/welcome.gif", chat_id=123456789, caption="Welcome!", is_local_file=True
)
```
### `send_voice`

Sends a voice message.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file` | Optional* | `None` | Voice file path or Bale file identifier. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the active update. |
| `caption` | Optional | `None` | Voice message caption, if supported by the API. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |
| `markup` | Optional | `None` | Keyboard markup. |
| `is_local_file` | Optional | `False` | Indicates that `file` is a local path. |

**Returns:** `SendMediaResult`.

**Example:**

```python
await bot.send_voice(
    file="audio/voice.ogg", chat_id=123456789, caption="Voice message", is_local_file=True
)
```
### `send_media_group`

Sends 2 to 10 photo and/or video items as one media group. Each item can be
provided as a dictionary using `MediaType` to identify its media type.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `media` | Required | — | List or tuple containing 2 to 10 media items. Each new-style item is a dictionary with `type`, `media`, and optional `is_local_file` and `caption`. |
| `chat_id` | Optional | `None` | Destination chat ID; resolved from the active update when omitted inside a handler. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |

For dictionary items:

| Dictionary key | Required/Optional | Default | Description |
|---|---|---|---|
| `type` | Required | — | A `MediaType` value: `MediaType.photo` or `MediaType.video`. |
| `media` | Required | — | Non-empty local file path, Bale file identifier, or supported remote media reference. |
| `is_local_file` | Optional | `False` | Set to `True` when `media` is a local filesystem path. |
| `caption` | Optional | `None` | Caption associated with this media item. |

`MediaType` is defined in `bauson.enums`. The method also accepts the
legacy `InputMediaPhoto` model for photo items.

Invalid item structures, unsupported types, invalid values, or local files
that cannot be opened raise `MediaError`.

**Returns:** `SendMediaGroupResult`.

**Example:**

```python
from bauson.enums import MediaType

media = [
    {
        "type": MediaType.photo,
        "media": "photos/one.jpg",
        "is_local_file": True,
        "caption": "First photo"
    },
    {
        "type": MediaType.video,
        "media": "BALE_VIDEO_FILE_ID"
    }
]

await bot.send_media_group(media=media, chat_id=123456789)
```

Inside an active handler, `chat_id` can be omitted:

```python
await bot.send_media_group(media=media)
```
### `send_location`

Sends a location.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `latitude` | Required | — | Latitude coordinate. |
| `longitude` | Required | — | Longitude coordinate. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the active update. |
| `horizontal_accuracy` | Optional | `None` | Accuracy radius of the location. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |
| `markup` | Optional | `None` | Keyboard markup. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.send_location(
    35.6892, 51.3890, chat_id=123456789
)
```
### `send_contact`

Sends a contact.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `phone_number` | Required | — | Contact phone number. |
| `first_name` | Required | — | Contact first name. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the active update. |
| `last_name` | Optional | `None` | Contact last name. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |
| `markup` | Optional | `None` | Keyboard markup. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.send_contact(
    "+989121234567", "Ali", chat_id=123456789
)
```
### `send_action`

Sends a chat action/status.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `action` | Required | — | Action value supported by the Bale API. |
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the active update. |

**Returns:** `ApiResponse`.



**Example:**

```python
await bot.send_action("typing", chat_id=123456789)
```

---

## Files and Callback Queries
### `get_file`

Gets file information by its identifier.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file_id` | Required | — | Bale file identifier. |

**Returns:** `File`.

**Example:**

```python
await bot.get_file("BALE_FILE_ID")
```
### `download_file`

Downloads one or more Bale files to local destinations.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file` | Required | — | A file identifier or `File` object, or a list/tuple of them. |
| `destination` | Required | — | For one file, the destination file path. For multiple files, a destination directory or a list/tuple containing one destination path per file. |
| `count_synchronic` | Optional | `3` | Maximum number of files downloaded at the same time. |

The method displays terminal progress information for active downloads, including filename, progress bar, downloaded/total size when available, transfer speed, and completion status.

**Returns:** A `Path` for one file, or a list of `Path` objects for multiple files.

**Examples:**

```python
await bot.download_file("BALE_FILE_ID", "downloads/report.pdf")

await bot.download_file(
    ["FILE_ID_1", "FILE_ID_2", "FILE_ID_3"],
    "downloads",
    count_synchronic=3
)
```
### `answer_callback_query`

Answers a callback query generated by an inline keyboard interaction.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `callback_id` | Required | — | Callback query identifier. |
| `text` | Optional | `None` | Text to show to the user. |
| `show_alert` | Optional | `False` | Whether to display the response as an alert. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.answer_callback_query("callback_query_id", show_alert=False)
```
### `ask_review`

Requests a review from a user after a delay.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `user_id` | Required | — | Target user ID. |
| `delay` | Required | — | Delay in seconds. The implementation accepts values from 0 to 10 seconds. |

**Returns:** `ApiResponse`.



**Example:**

```python
await bot.ask_review(987654321, 5)
```

---

## Chat and Member Management
### `ban_member`

Bans a member from a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `user_id` | Required | — | User ID to ban. |
| `chat_id` | Optional | `None` | Chat ID; resolved from the current update when omitted in a handler. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.ban_member(987654321, chat_id=123456789)
```
### `unban_member`

Unbans a member.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `user_id` | Required | — | User ID to unban. |
| `chat_id` | Optional | `None` | Chat ID; may be resolved from the current update. |
| `only_if_banned` | Optional | `False` | Performs the operation only if the user is currently banned. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.unban_member(987654321, chat_id=123456789, only_if_banned=False)
```
### `restrict_member`

Changes a member's permissions in a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `user_id` | Required | — | User whose permissions will be changed. |
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |
| `can_send_messages` | Optional | `None` | Whether the member can send text messages. |
| `can_send_audios` | Optional | `None` | Whether the member can send audio files. |
| `can_send_documents` | Optional | `None` | Whether the member can send documents. |
| `can_send_photos` | Optional | `None` | Whether the member can send photos. |
| `can_send_videos` | Optional | `None` | Whether the member can send videos. |
| `can_send_video_notes` | Optional | `None` | Whether the member can send video notes. |
| `can_send_voice_notes` | Optional | `None` | Whether the member can send voice notes. |
| `can_send_polls` | Optional | `None` | Whether the member can send polls. |
| `can_send_other_messages` | Optional | `None` | Whether the member can send other message types. |
| `can_add_web_page_previews` | Optional | `None` | Whether the member can add webpage previews. |
| `can_change_info` | Optional | `None` | Whether the member can change chat information. |
| `can_invite_users` | Optional | `None` | Whether the member can invite users. |
| `can_pin_messages` | Optional | `None` | Whether the member can pin messages. |
| `use_independent_chat_permissions` | Optional | `None` | Whether permissions are treated independently. |
| `until_date` | Optional | `None` | Unix timestamp when the restriction expires. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.restrict_member(
    987654321, chat_id=123456789
)
```
### `promote_member`

Promotes a member and assigns administrative permissions.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `user_id` | Required | — | User to promote. |
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |
| `can_change_info` | Optional | `None` | Allows changing chat information. |
| `can_post_messages` | Optional | `None` | Allows posting messages where supported. |
| `can_edit_messages` | Optional | `None` | Allows editing messages where supported. |
| `can_delete_messages` | Optional | `None` | Allows deleting messages. |
| `can_manage_video_chats` | Optional | `None` | Allows managing video chats. |
| `can_invite_users` | Optional | `None` | Allows inviting users. |
| `can_restrict_members` | Optional | `None` | Allows restricting members. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.promote_member(
    987654321, chat_id=123456789
)
```
### `get_chat`

Gets information about a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `chat_id` | Optional | `None` | Chat ID; resolved from the current update when omitted in a handler. |

**Returns:** `ChatFullInfo`.

**Example:**

```python
await bot.get_chat(chat_id=123456789)
```
### `get_chat_administrators`

Gets the administrators of a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `chat_id` | Optional | `None` | Chat ID; may be resolved from the current update. |

**Returns:** `ChatAdministratorsResponse`.

**Example:**

```python
await bot.get_chat_administrators(chat_id=123456789)
```
### `get_chat_member_count`

Gets the number of members in a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `chat_id` | Optional | `None` | Chat ID; may be resolved from the current update. |

**Returns:** `int` or `None`.

**Example:**

```python
await bot.get_chat_member_count(chat_id=123456789)
```
### `get_chat_member`

Gets information about a specific chat member.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `user_id` | Required | — | User ID. |
| `chat_id` | Optional | `None` | Chat ID; may be resolved from the current update. |

**Returns:** `ChatMember`.

**Example:**

```python
await bot.get_chat_member(987654321, chat_id=123456789)
```
### `leave_chat`

Leaves a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `chat_id` | Optional | `None` | Chat ID to leave; may be resolved from the current update. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.leave_chat(chat_id=123456789)
```
### `set_chat_photo`

Changes a chat's profile photo.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file` | Optional | `None` | Photo path, URL, or supported Bale file value. |
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |
| `is_local_file` | Optional | `False` | Set to `True` when `file` is a local filesystem path. |
| `photo` | Optional, keyword-only | `None` | Alternative name for `file`; pass either `photo` or `file`, not both. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.set_chat_photo("photos/group.jpg", chat_id=123456789, is_local_file=True)
```
### `delete_chat_photo`

Deletes a chat's profile photo.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.delete_chat_photo(chat_id=123456789)
```
### `set_chat_description`

Sets a chat description.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `description` | Required | — | New chat description. |
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.set_chat_description("A sample description", chat_id=123456789)
```
### `set_chat_title`

Changes a chat title.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `title` | Required | — | New chat title. |
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.set_chat_title("Sample title", chat_id=123456789)
```
### `pin_message`

Pins a message in a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `message_id` | Required | — | Message ID to pin. |
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.pin_message(101, chat_id=123456789)
```
### `unpin_message`

Unpins a message.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `message_id` | Required | — | Message ID to unpin. |
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.unpin_message(101, chat_id=123456789)
```
### `unpin_all_message`

Unpins all pinned messages in a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |

**Returns:** `ApiResponse`.



**Example:**

```python
await bot.unpin_all_message(chat_id=123456789)
```

---

## Invite Links
### `create_invite_link`

Returns the public link to the bot using its username. This method does not create a group or chat invitation link.

**Parameters:** None.

**Returns:** `str` or `None`.

**Example:**

```python
await bot.create_invite_link()
```
### `create_chat_invite_link`

Creates a new invitation link for a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |
| `name` | Optional | `None` | Name assigned to the invitation link. |
| `expire_date` | Optional | `None` | Unix timestamp when the invitation link expires. |
| `member_limit` | Optional | `None` | Maximum number of users who can join through the link. |
| `creates_join_request` | Optional | `None` | Whether users must send a join request instead of joining immediately. |

**Returns:** `str` or `None`.

**Example:**

```python
await bot.create_chat_invite_link(
    chat_id=123456789,
    name="Temporary invitation",
    member_limit=10
)
```
### `revoke_invite_link`

Revokes an invite link.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `invite_link` | Required | — | Invite link to revoke. |
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |

**Returns:** `str` or `None`.

**Example:**

```python
await bot.revoke_invite_link("https://bale.ai/invite/example", chat_id=123456789)
```
### `export_invite_link`

Exports the primary invite link for a chat.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `chat_id` | Optional | `None` | Target chat ID; may be resolved from the current update. |

**Returns:** `str` or `None`.



**Example:**

```python
await bot.export_invite_link(chat_id=123456789)
```

---

## Editing and Deleting Messages
### `edit_message`

Edits a text message.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `message_id` | Required | — | ID of the message to edit. |
| `text` | Required | — | New message text. |
| `chat_id` | Optional | `None` | Chat ID; may be resolved from the current update. |
| `markup` | Optional | `None` | New keyboard markup. |

**Returns:** `EditedMessage`.

**Example:**

```python
await bot.edit_message(101, "Hello!", chat_id=123456789)
```
### `edit_caption`

Edits a message caption.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `message_id` | Required | — | ID of the message to edit. |
| `caption` | Optional | `None` | New caption. |
| `chat_id` | Optional | `None` | Chat ID; may be resolved from the current update. |
| `markup` | Optional | `None` | New keyboard markup. |

**Returns:** `EditedMessage`.

**Example:**

```python
await bot.edit_caption(101, caption="A sample caption", chat_id=123456789)
```
### `edit_markup`

Edits the keyboard attached to a message.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `message_id` | Required | — | ID of the message to edit. |
| `markup` | Required | — | New keyboard markup. |
| `chat_id` | Optional | `None` | Chat ID; may be resolved from the current update. |

**Returns:** `EditedMessage`.

**Example:**

```python
await bot.edit_markup(101, None, chat_id=123456789)
```
### `delete_message`

Deletes a message.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `message_id` | Required | — | ID of the message to delete. |
| `chat_id` | Optional | `None` | Chat ID; may be resolved from the current update. |

**Returns:** `ApiResponse`.



**Example:**

```python
await bot.delete_message(101, chat_id=123456789)
```

---

## Payments and Transactions
### `send_invoice`

Sends an invoice message.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `title` | Required | — | Invoice title. |
| `description` | Required | — | Invoice description. |
| `payload` | Required | — | Bot-defined invoice payload. |
| `provider_token` | Required | — | Payment provider token. |
| `prices` | Required | — | Non-empty list of `LabeledPrice` items. |
| `chat_id` | Optional | `None` | Destination chat ID; may be resolved from the active update. |
| `photo_url` | Optional | `None` | URL of an invoice photo. |
| `reply_to_message_id` | Optional | `None` | Message ID to reply to. |

`prices` must be a non-empty list. Each item may be a `LabeledPrice` object or a dictionary already shaped for the Bale API price object. Objects with a `to_dict()` method are converted before the request is sent.

**Returns:** `MessageResponse`.

**Example:**

```python
await bot.send_invoice(
    "Sample title", "A sample description", "order_123", "PROVIDER_TOKEN", [LabeledPrice(label='Item', amount=100000)],
    chat_id=123456789
)
```
### `create_invoice_link`

Creates a URL for an invoice without sending a message.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `title` | Required | — | Invoice title. |
| `description` | Required | — | Invoice description. |
| `payload` | Required | — | Bot-defined invoice payload. |
| `provider_token` | Required | — | Payment provider token. |
| `prices` | Required | — | Non-empty list of `LabeledPrice` objects or API-shaped price dictionaries. |

`LabeledPrice` objects are converted with `to_dict()`; dictionary items are passed through as price data.

**Returns:** `str` or `None`.

**Example:**

```python
await bot.create_invoice_link("Sample title", "A sample description", "order_123", "PROVIDER_TOKEN", [LabeledPrice(label='Item', amount=100000)])
```
### `answer_pre_checkout_query`

Answers a payment pre-checkout query.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `pre_checkout_query_id` | Required | — | Pre-checkout query identifier. |
| `ok` | Required | — | Whether the payment can proceed. |
| `error_message` | Optional | — | Error message when the query is rejected. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.answer_pre_checkout_query(
    "pre_checkout_123", ok
)
```
### `inquire_transaction`

Gets information about a transaction.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `transaction_id` | Required | — | Transaction identifier. |

**Returns:** A dictionary containing the API response.



**Example:**

```python
await bot.inquire_transaction("TXN_123456")
```

---

## Referral Links
### `create_referral_link`

Creates a referral link using a payload.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `payload` | Required | — | Payload to embed in the referral link. |

**Returns:** `str`.

**Example:**

```python
await bot.create_referral_link("order_123")
```
### `extract_referral_payload`

Extracts a referral payload from text.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `text` | Required | — | Text that may contain a referral link or payload. |

**Returns:** `str` or `None`.



**Example:**

```python
await bot.extract_referral_payload("Hello!")
```

---

## Stickers
### `create_new_sticker_set`

Creates a new sticker set for a user.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `user_id` | Required | — | User ID who owns the sticker set. |
| `name` | Required | — | Unique sticker-set name. |
| `title` | Required | — | Display title of the sticker set. |
| `sticker` | Required | — | Sticker data, an existing file identifier, or a local file path. Local files are uploaded as multipart file data. |
| `sticker_format` | Optional | `None` | Sticker format value accepted by the Bale API. |
| `sticker_type` | Optional | `None` | Sticker type value accepted by the Bale API. |

**Returns:** A dictionary containing the API response.

**Example:**

```python
await bot.create_new_sticker_set(987654321, "sample_stickers", "Sample Stickers", "stickers/hello.webp")
```
### `add_sticker_to_set`

Adds a sticker to an existing sticker set.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `user_id` | Required | — | Owner's user ID. |
| `name` | Required | — | Sticker-set name. |
| `sticker` | Required | — | Sticker data to add. |

**Returns:** A dictionary containing the API response.

**Example:**

```python
await bot.add_sticker_to_set(987654321, "sample_stickers", "stickers/thanks.webp")
```
### `upload_sticker_file`

Uploads a sticker file.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `user_id` | Required | — | User ID associated with the upload. |
| `sticker` | Required | — | Sticker file/data to upload. |

**Returns:** A dictionary containing the API response.



**Example:**

```python
await bot.upload_sticker_file(987654321, "stickers/hello.webp")
```

---

## Webhook Management
### `set_webhook`

Sets the webhook URL.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `url` | Required | — | Absolute HTTPS URL that receives updates. Non-HTTPS or relative URLs are rejected before the API request. |

**Returns:** The API response.

**Example:**

```python
await bot.set_webhook("https://example.com/file.jpg")
```
### `delete_webhook`

Deletes the configured webhook.

**Parameters:** None.

**Returns:** The API response.

**Example:**

```python
await bot.delete_webhook()
```
### `get_webhook_info`

Gets information about the current webhook.

**Parameters:** None.

**Returns:** The webhook information returned by Bale.



**Example:**

```python
await bot.get_webhook_info()
```

---

## Bot Commands
### `set_my_commands`

Sets the bot's command list.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `commands` | Required | — | List of command definitions accepted by the API. |

**Returns:** `ApiResponse`.

**Example:**

```python
await bot.set_my_commands([{"command": "start", "description": "Start the bot"}])
```
### `get_my_commands`

Gets the bot's configured commands.

**Parameters:** None.

**Returns:** A list of commands; an empty list is returned when no command list is available.

**Example:**

```python
await bot.get_my_commands()
```
### `delete_my_commands`

Deletes the bot's configured commands.

**Parameters:** None.

**Returns:** `ApiResponse`.



**Example:**

```python
await bot.delete_my_commands()
```

---

## Download Utilities
### `create_download_link`

Creates a download link for a file path.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `file_path` | Required | — | File path supplied to the download-link helper. |

**Returns:** `str`.

**Example:**

```python
await bot.create_download_link("documents/report.pdf")
```
### `download`

Downloads one URL or multiple URLs to local files.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `urls` | Required | — | A URL string or a non-empty list/tuple of URL strings. |
| `file_name` | Optional | `None` | Output filename for one URL. For multiple URLs, provide a list/tuple with one filename per URL; when omitted, names are derived from the URL paths. |
| `count_synchronic` | Optional | `3` | Maximum number of downloads running at the same time. |

The method displays terminal progress information for each active download, including filename, progress bar, downloaded/total size when available, transfer speed, and completion status. URLs must use HTTPS.

**Returns:** `True` for a successful single download, or a list of boolean results for multiple downloads.

**Examples:**

```python
await bot.download("https://example.com/file.jpg")

await bot.download(
    ["https://example.com/one.zip", "https://example.com/two.zip"],
    count_synchronic=2
)
```

---

## Compatibility Aliases

The following methods are convenience aliases for other methods. Their `chat_id` parameters follow the same automatic resolution rule described in **General Notes**.

| Method | Equivalent behavior |
|---|---|
| `send_chat_action(action)` | Calls `send_action`. |
| `edit_message_text(message_id, text)` | Calls `edit_message`. |
| `edit_message_caption(message_id)` | Calls `edit_caption`. |
| `edit_message_reply_markup(message_id, reply_markup)` | Calls `edit_markup`. |
| `ban_chat_member(user_id)` | Calls `ban_member`. |
| `unban_chat_member(user_id, only_if_banned=False)` | Calls `unban_member`. |
| `promote_chat_member(user_id, **permissions)` | Calls `promote_member` with supported permission arguments. |
| `pin_chat_message(message_id)` | Calls `pin_message`. |
| `unpin_chat_message(message_id=None)` | Unpins the specified message; if `message_id` is omitted, unpins all messages. |
| `unpin_all_chat_messages(chat_id=None)` | Calls `unpin_all_message`. |
| `revoke_chat_invite_link(invite_link)` | Calls `revoke_invite_link`. |



**Example:**

```python
await bot.download("https://example.com/file.jpg")
```

---

## Runtime
### `start`

Starts the bot asynchronously.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `polling` | Optional | `True` | Uses polling when `True`; when `False`, starts in webhook mode. |
| `professional` | Optional | `False` | Enables per-update performance reporting. |
| `kwargs` | Optional | `Not applicable (`**kwargs`)` | Additional runtime options forwarded by the implementation. |

**Returns:** The asynchronous start operation.

**Example:**

```python
await bot.start(polling=True, **kwargs)
```
### `stop`

Requests the bot to stop.

**Parameters:** None.

**Returns:** The asynchronous stop operation.

**Example:**

```python
await bot.stop()
```
### `close`

Stops the bot's running tasks and closes its HTTP session.

**Parameters:** None.

**Returns:** The asynchronous close operation.

**Example:**

```python
await bot.close()
```
### `run`

Runs the bot using a synchronous entry point.

| Parameter name | Required/Optional | Default | Description |
|---|---|---|---|
| `timeout` | Optional | `15` | Polling timeout. |
| `sleep` | Optional | `0.7` | Delay between polling cycles. |
| `webhook_path` | Optional | `"/webhook"` | Local path used by the webhook server. |
| `host` | Optional | `"0.0.0.0"` | Host address for the webhook server. |
| `port` | Optional | `8000` | Port for the webhook server. |
| `professional` | Optional | `False` | Enables a performance report after every processed update. |

**Returns:** Runs the bot until it is stopped.

**Note:** `run()` cannot be called from an already-running event loop. In that situation, use `await bot.start()`.

**Example:**

```python
bot.run(
    timeout=15,
    sleep=0.7,
    webhook_path="/webhook",
    host="0.0.0.0",
    port=8000
)
```

---

## General Notes

- All methods beginning with `async` must be called with `await`.
- `run()` is synchronous. If an event loop is already running, use `await bot.start()` instead.
- In methods that accept `chat_id=None`, the parameter's actual default value is `None`. When the method is called inside an active `on_update` handler, the client automatically gets the chat ID from the current update. When calling the method outside a handler, pass `chat_id` explicitly; otherwise a `RuntimeError` is raised.
- `reply()` is different: it replies to the message currently being processed and does not accept `chat_id`. Outside an active update context, it has no message to reply to.
- `markup` and `reply_markup` are used to attach a Bale keyboard or inline keyboard, depending on the method.
