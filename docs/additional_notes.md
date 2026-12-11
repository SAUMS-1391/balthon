# **Additional Notes**

This document contains the deeper explanations that complement the main Bauson documentation. It focuses on the reasoning behind the API, the relationships between methods and models, execution context, edge cases, and practical design considerations.

It is not intended to repeat every parameter table from the main documentation. For the exact public signature of a method, filter, model, or keyboard class, use the corresponding reference page linked in each section.

## Table of Contents

1. [Methods](#methods)
   - [Understanding the BotClient](#understanding-the-botclient)
   - [Update Registration and Execution](#update-registration-and-execution)
      - [Rate-Limited Handlers with `on_limit`](#rate-limited-handlers-with-on_limit)
      - [Handler Order and First-Match Dispatch](#handler-order-and-first-match-dispatch)
   - [Chat Context and Destination Resolution](#chat-context-and-destination-resolution)
   - [Sending Text and Replies](#sending-text-and-replies)
   - [Forwarding and Copying](#forwarding-and-copying)
   - [Sending Media](#sending-media)
   - [Working with Media Groups](#working-with-media-groups)
   - [Files and Downloads](#files-and-downloads)
   - [Callback Queries](#callback-queries)
   - [Chat and Member Management](#chat-and-member-management)
   - [Editing and Deleting Messages](#editing-and-deleting-messages)
   - [Payments and Transactions](#payments-and-transactions)
   - [Referral Links](#referral-links)
   - [Sticker Management](#sticker-management)
   - [Webhook Management](#webhook-management)
   - [Bot Commands](#bot-commands)
   - [Download Utilities](#download-utilities)
   - [Compatibility Aliases](#compatibility-aliases)
   - [Runtime Methods](#runtime-methods)
2. [Filters](#filters)
   - [How Filter Evaluation Works](#how-filter-evaluation-works)
   - [Combining Conditions](#combining-conditions)
   - [Text Matching and Commands](#text-matching-and-commands)
   - [Chat and User Identification](#chat-and-user-identification)
   - [Membership Checks](#membership-checks)
   - [Update Content Checks](#update-content-checks)
   - [Asynchronous Filters](#asynchronous-filters)
   - [State Filters](#state-filters)
   - [Filter Design Guidelines](#filter-design-guidelines)
3. [Models](#models)
   - [Models Are Structured API Data](#models-are-structured-api-data)
   - [The Update Object](#the-update-object)
   - [Message and ReplyMessage](#message-and-replymessage)
   - [User and Chat](#user-and-chat)
   - [Media and File Identifiers](#media-and-file-identifiers)
   - [Collections and Nested Objects](#collections-and-nested-objects)
   - [Callback and Payment Models](#callback-and-payment-models)
   - [Response Models](#response-models)
4. [Keyboards and Input Files](#keyboards-and-input-files)
   - [Reply Keyboard or Inline Keyboard](#reply-keyboard-or-inline-keyboard)
   - [Button Actions](#button-actions)
   - [Keyboard Rows and Layout](#keyboard-rows-and-layout)
   - [Removing a Keyboard](#removing-a-keyboard)
   - [InputFile and File Sources](#inputfile-and-file-sources)
   - [InputMediaPhoto](#inputmediaphoto)
   - [BotCommand](#botcommand)
5. [Errors and Exception Handling](#errors-and-exception-handling)
   - [Where Errors Can Occur](#where-errors-can-occur)
   - [Application Errors](#application-errors)
   - [API and Network Errors](#api-and-network-errors)
   - [TimeoutError](#timeouterror)
   - [Handling Errors in Handlers](#handling-errors-in-handlers)
   - [Logging and Diagnostics](#logging-and-diagnostics)
6. [Runtime and Update Processing](#runtime-and-update-processing)
   - [The Bot Lifecycle](#the-bot-lifecycle)
   - [Polling and Webhook](#polling-and-webhook)
   - [Synchronous and Asynchronous Entry Points](#synchronous-and-asynchronous-entry-points)
   - [Update Queues](#update-queues)
   - [Handler Context](#handler-context)
   - [Graceful Shutdown](#graceful-shutdown)
   - [Professional Mode](#professional-mode)
   - [StateManager API](#statemanager-api)
7. [State and Conversation Design](#state-and-conversation-design)
8. [Database Usage](#database-usage)
9. [Common Mistakes and Troubleshooting](#common-mistakes-and-troubleshooting)
10. [Updated Behavior Reference](#updated-behavior-reference)


## Methods

The methods exposed by `BotClient` form the main interface between a Bauson application and the Bale Bot API. They are not all the same kind of operation. Some methods retrieve data, some send messages, some modify chat settings, and others control the bot's runtime.

The most useful way to understand this API is to group methods by the kind of work they perform and by the data they require.

For the complete method catalogue, parameter defaults, and return types, see [Methods](methods.md).

### Understanding the BotClient

`BotClient` is the central object through which a bot communicates with Bale. The token identifies the bot account, while the other constructor options configure how the client communicates and processes incoming updates.

The constructor's configuration values belong to different layers:

| Setting | What it controls | What it does not mean |
| --- | --- | --- |
| `token` | Authentication for the bot | It is not a chat ID or user ID |
| `use_webhook` | Whether webhook mode is enabled | It does not by itself make a private local URL publicly reachable |
| `global_queue_maxsize` | Maximum configured global update queue size | It is not a limit on the number of users |
| `user_queue_maxsize` | Maximum configured queued updates per user | It is not a limit on how many messages a user may ever send |
| `limit` | Rate-limiter capacity/configuration | It is not the HTTP request timeout |
| `limit_rate` | Rate-limiter refill/rate configuration | It is not the polling interval |
| `base_url` | Bot API base URL | It does not change the bot token |
| `request_timeout` | HTTP request timeout in seconds | It is not the long-polling timeout |
| `parse_mode` | Default message parsing mode | It does not automatically validate the content of a message |

The distinction between `request_timeout`, polling timeout, and rate-limiter configuration is particularly important. They control separate parts of the application:

- A request timeout limits how long an HTTP request can wait.
- A polling timeout is part of the update-retrieval request.
- Rate-limiter settings control the rate at which API operations are allowed to proceed.

Changing one of these values does not automatically change the others.

A `BotClient` instance should normally be created once for the bot application and then reused by its handlers. Recreating a client for every update would make lifecycle and resource management unnecessarily complicated.

### Update Registration and Execution

#### `on_update`

`on_update` is a registration mechanism. The decorator associates a Python function with the client's update-processing system. The function is called later when an incoming update matches the supplied filter.

This means that the following two moments are separate:

1. Python imports or executes the module and registers the handler.
2. The bot receives an update and decides whether that handler should run.

The decorator does not immediately execute the handler.

```python
@bot.on_update()
async def handle(update):
    await bot.reply("Update received.")
```

The handler receives an `Update` object. The object may represent different event types, so a handler should not assume that every update has ordinary message text.

A filter can be supplied to narrow the updates that reach the handler:

```python
@bot.on_update(filters.text())
async def handle_text(update):
    await bot.reply("Text received.")
```

A handler can also check the actual data it needs. Filters are useful for routing, but checking optional fields in the handler remains a good defensive practice.

### Rate-Limited Handlers with `on_limit`

`on_limit()` is a decorator for limiting how often an update handler runs for each user. It uses a per-user time window: for example, `time=60` and `count=5` allow up to five handler executions for a user in a 60-second window.

Place `@bot.on_limit(...)` directly below `@bot.on_update(...)`:

```python
@bot.on_update()
@bot.on_limit(time=60, count=5, delete_message=True)
async def handle(update):
    await bot.reply("Your request was accepted.")
```

The order matters because Python applies decorators from the bottom upward. In this arrangement, `on_limit` wraps the handler first, and `on_update` then registers the rate-limited wrapper. Keep `on_limit` after `on_update` in the decorator stack as shown.

- `time` is the duration of the limit window in seconds.
- `count` is the maximum number of accepted executions for each user during that window.
- `delete_message=True` deletes a rejected message when possible.
- `text` is the warning sent when the user first exceeds the limit. The `{rest_time}` placeholder is replaced with the remaining wait time.

The warning is sent only once while the user remains over the limit. Further rejected updates are ignored until the window permits another execution. Updates without a known user ID are not rate-limited.

### Handler Order and First-Match Dispatch

Handlers are checked in the order in which they were registered. For each incoming update, Bauson evaluates a handler's filters. If they do not match, the next registered handler is checked.

When a handler's filters match, that handler is executed and dispatch stops for that update. Later handlers are not evaluated or executed for the same update, even if their filters would also match. This is equivalent to an `if` / `elif` chain rather than a collection of independent `if` statements.

If a filter raises an exception, Bauson logs the filter error and treats that handler as unmatched, allowing dispatch to continue to the next registered handler. If the selected handler itself raises an exception, the error is logged and the update is not passed to later handlers.


A handler should generally remain focused on one responsibility. If one handler has to process text, media, callbacks, payments, and membership events, splitting it into several handlers with clear filters often makes the program easier to maintain.

#### `get_updates`

`get_updates` requests updates from Bale directly. It is a lower-level update-retrieval method than using registered handlers with the normal runtime.

Its arguments have separate roles:

- `offset` identifies the first update to return.
- `limit` sets the maximum number of updates requested.
- `timeout` controls long polling.
- `request_timeout` controls the HTTP request timeout for this particular request.

An offset is an update-position parameter. It should not be confused with a chat ID, message ID, or user ID.

Long polling and HTTP request timeouts should also not be treated as interchangeable. A long-polling request can intentionally wait for updates, while the HTTP timeout is the network client's upper waiting limit for the request.

Use `get_updates` when explicit update retrieval is required. For the ordinary event-driven bot structure, register handlers with `on_update` and start the runtime instead of manually recreating the update loop.

#### `get_me`

`get_me` retrieves information about the bot account associated with the token. The response includes bot identity fields such as the ID, username, and name information.

The returned username is useful when an application needs to display or inspect the bot's public identity. The numeric bot ID and the username are different fields and serve different purposes.

### Chat Context and Destination Resolution

Several methods accept `chat_id=None`. This default is a convenience for code running inside an active update handler.

When a method with this parameter is called from an active handler and `chat_id` is omitted, Bauson can resolve the destination from the current update. This is why a handler can often send a response without manually reading `update.chat_id`.

```python
@bot.on_update()
async def handle(update):
    await bot.send_message("Hello!")
```

The same call outside an active handler has no current update from which to infer the destination. In that situation, pass `chat_id` explicitly.

```python
await bot.send_message("Hello!", chat_id=123456789)
```

The important distinction is not simply whether a function is asynchronous. The important distinction is whether the call is being made while the relevant update context is active.

Do not assume that a background task automatically inherits the handler context. A task may continue after the handler has returned, or may run independently of any update. For such work, pass the destination ID as ordinary application data.

#### Chat ID, User ID, and Message ID

These identifiers describe different objects:

- `chat_id` identifies the conversation or destination.
- `user_id` identifies a Bale user.
- `message_id` identifies a message within a chat.
- `update_id` identifies an update delivered by the API.
- `callback_id` identifies a callback query.

They should not be substituted for one another just because they are all represented as integers or numeric strings.

In a private chat, the user and chat identifiers may appear related, but the application should still use the identifier that the method expects. In a group, multiple users share one chat ID, so a chat ID cannot identify which member sent a particular message.

#### `reply` and `send_message` Have Different Context Requirements

`send_message` is a general sending method. It can send to an explicitly supplied destination and can also use the active update's chat when the destination is omitted inside a handler.

`reply` is specifically tied to the message in the current update. It does not accept a destination `chat_id`; it uses the current message context.

The distinction is useful:

- Use `reply` when the response belongs to the message currently being handled.
- Use `send_message` when the destination should be selected explicitly or when the message is not necessarily a reply to the current message.

The documented behavior of `reply` is to return `None` when there is no active message context. Therefore, code outside a handler should not rely on `reply` as a general sending method.

### Sending Text and Replies

#### `send_message`

`send_message` sends non-empty text to a chat and returns a `MessageResponse`. The method rejects an empty string and non-string text before making an API request.

Its most important arguments are:

- `text`: the content to send.
- `chat_id`: the destination chat, or `None` for active-handler resolution.
- `markup`: keyboard markup attached to the message.
- `reply_to_message_id`: the message being replied to.
- `reply_markup`: an alternative parameter for reply keyboard markup.
- `message_thread_id`: the topic or thread identifier where supported.

`reply_to_message_id` and `message_thread_id` describe different relationships. One identifies a message to reply to; the other identifies a thread or topic in a forum chat.

The `markup` parameter is used to attach interactive controls. It should contain a supported keyboard object or markup value. A keyboard is not itself a handler: the application still needs to process any callback or message generated by the user's interaction.

The default `parse_mode` configured on the client may affect how message text is interpreted. When sending formatted text, make sure the content is valid for the configured parsing mode.

#### `reply`

`reply` sends a response to the message associated with the active update. It is concise because the current message already provides the context needed for the destination. It rejects empty or non-string text and applies the client's configured `parse_mode`, just like `send_message`.

It is especially useful for ordinary conversational handlers:

```python
@bot.on_update(filters.text())
async def echo(update):
    await bot.reply(update.text)
```

A reply is still a new outgoing message. It does not edit the original message. To change an existing message, use an edit method.

### Forwarding and Copying

#### `forward_message`

`forward_message` forwards a message from a source chat to a destination chat. It requires the source chat ID and message ID. The optional destination `chat_id` can be resolved from the current update when called inside a handler. `message_thread_id` can optionally select the destination topic/thread in a forum chat.

Forwarding is appropriate when the operation should remain a forward of the original message rather than a newly composed message.

#### `copy_message`

`copy_message` copies a message from one chat to another. It uses the same source identification pattern: source chat ID plus message ID, with an optional destination chat ID. `reply_markup` can attach a keyboard to the copied message, and `message_thread_id` can select a destination topic/thread.

The choice between forwarding and copying is semantic. Forwarding preserves the forwarded-message relationship; copying creates a separate message copy.

Do not use the two methods interchangeably without considering how the resulting message should appear to the recipient.

### Sending Media

Bauson provides separate methods for different media types:

- `send_photo`
- `send_audio`
- `send_document`
- `send_video`
- `send_animation`
- `send_voice`

These methods share several common parameters, but they are not merely different names for one generic upload operation. The media type determines how Bale interprets the content and which media-specific behavior is available.

#### The `file` Argument

The `file` value may represent a supported file source, such as a local path or an existing Bale file identifier. When the value is a local filesystem path, set `is_local_file=True` where that parameter is available.

For example:

```python
await bot.send_photo(
    file="images/example.jpg",
    chat_id=123456789,
    caption="Example image",
    is_local_file=True
)
```

A local path is interpreted by the Python process running the bot. It is not a path on Bale's servers and is not automatically available on another machine.

An existing Bale file ID represents a file already known to the platform. It is not the same as a local filename.

If the application stores file paths in a database, remember that a path is meaningful only in the environment where that file exists. Moving the bot to another server may require moving the file as well.

#### `caption`

Media methods commonly accept a caption. A caption is text associated with the media item, not a separate text message.

Use `send_message` when the content should be a standalone text message. Use a media method with `caption` when the text belongs to the image, audio, document, video, animation, or voice message.

#### `reply_to_message_id` and `markup`

Media methods may also accept a reply target and keyboard markup. These options do not change the media source; they control the message relationship and attached interaction.

#### `send_photo`

`send_photo` is intended for a photo message. Its `file` value identifies the photo source, while `caption` supplies optional text associated with that photo.

When `file` is a local path, set `is_local_file=True`. If the source is already a Bale file identifier, do not mark it as a local path. `from_chat_id` is available when the photo is being reused from another chat.

Use this method when the media should be treated as a photo. If the file should be delivered as a general-purpose attachment, `send_document` is the more appropriate method.

#### `send_audio`

`send_audio` sends an audio file. Its optional caption is associated with the audio message. The `is_local_file` argument indicates whether the supplied file value is a local filesystem path.

Use this method when the content is intended to be an audio message rather than a generic document. The audio's title, duration, and other metadata are represented by the corresponding media model when available.

#### `send_document`

`send_document` sends a document attachment. It accepts a file path or Bale file identifier, an optional caption, and the common destination/reply/markup parameters.

Use it when the recipient should receive the file as a document rather than as a photo, audio, video, or voice message. A document may still contain an image or audio file; the method determines how the file is delivered.

#### `send_video`

`send_video` sends video media. It accepts a file source, optional caption, destination, reply target, markup, and the local-file flag.

Use this method when the content should be represented as a video message. The returned `SendMediaResult` describes the API result, not a local video-processing result.

#### `send_animation`

`send_animation` sends animation media. It has a similar argument structure to `send_video`, but it represents animation content as its own media type.

Do not select the method only from the filename extension. Choose the method based on how the media should be represented to the recipient and what the API supports for that media.

#### `send_voice`

`send_voice` sends a voice message. It accepts a voice file source and the common destination, caption, reply, markup, and local-file options.

A voice message and an audio file are separate media categories in the API. If the application intends to send a recorded voice message, use `send_voice`; if it intends to send an ordinary audio file, use `send_audio`.

### Working with Media Groups

#### `send_media_group`

`send_media_group` sends 2 to 10 photo and/or video items as one API operation. Unlike sending several separate messages, the items are delivered together as a media group.

The current dictionary format makes the media type and file source explicit. Import `MediaType` from `bauson.enums` and use its lowercase members:

- `MediaType.photo` for a photo.
- `MediaType.video` for a video.

Each dictionary must contain `type` and `media`. It can also contain `is_local_file` and `caption`.

```python
from bauson.enums import MediaType

media = [
    {
        "type": MediaType.photo,
        "media": "images/one.jpg",
        "is_local_file": True,
        "caption": "First item"
    },
    {
        "type": MediaType.video,
        "media": "BALE_VIDEO_FILE_ID"
    }
]

await bot.send_media_group(media=media, chat_id=123456789)
```

`is_local_file` defaults to `False`. Set it to `True` only when `media` is a path on the machine running the bot. When it is `False`, `media` is passed as a remote reference or Bale file identifier.

The group may contain both photos and videos. The method validates that the collection contains 2 to 10 items, that each type is a supported `MediaType`, and that the media value is a non-empty string. A local path must also be openable by the running process.

`chat_id` is optional when the call is made inside an active update handler; Bauson resolves it from that update. Outside a handler, provide `chat_id` explicitly. `reply_to_message_id` can optionally associate the group with a message reply.

For backward compatibility, `InputMediaPhoto` objects are still accepted as photo items. The dictionary format is the recommended format when using both photos and videos or when explicitly specifying each file source.

Invalid group data or a local file opening failure raises `MediaError`, which inherits from `BausonError`.

A media group is not a keyboard row and is not a sequence of independent handler calls. It is one API operation whose payload contains several media entries.

### Location and Contact Messages

#### `send_location`

`send_location` sends a geographic point using `latitude` and `longitude`.

Latitude and longitude are separate coordinates. Do not swap them. `horizontal_accuracy`, when supplied, describes the accuracy radius of the location.

The method sends location data as a message. It does not look up an address or calculate a route.

#### `send_contact`

`send_contact` sends contact information. It requires a phone number and first name, while the last name is optional.

The optional `chat_id` follows the standard destination-resolution rule. The contact's phone number is contact data; it is not the user's Bale ID.

### Chat Actions

#### `send_action`

`send_action` sends a chat action or status, such as a typing indicator. It does not send the actual text or media content.

A chat action is a temporary indication of what the bot is doing. It should not be treated as proof that the corresponding operation has completed.

For example, sending a typing action does not send a message. The bot still needs to call `send_message` or `reply` to deliver the final text.

### Files and Downloads

#### `get_file`

`get_file` retrieves information about a file using its Bale file ID. It returns a `File` model containing fields such as the file ID, unique ID, size, and server-side path when available.

The file ID is the identifier used to refer to the file in subsequent file operations. The unique ID is a separate stable identifier and should not automatically be passed where a file ID is expected.

#### `download_file`

`download_file` downloads one Bale file or a collection of Bale files to local storage. Each source can be a file identifier or a `File` object. Passing a `File` object is convenient when the application has already called `get_file`.

For one file, `destination` is the complete output path. For multiple files, it can be a directory (the original server-side filenames are used) or a list/tuple of individual destination paths with one entry per file. `count_synchronic` controls the maximum number of files being downloaded at once and defaults to `3`.

The method displays terminal progress for active files, including each filename, a progress bar, transferred and total size when the server provides it, transfer speed, and completion state. It returns one `Path` for a single file or a list of `Path` objects for multiple files. A successful download gives the application local files; it does not automatically send them back to a chat.

#### Difference Between `download_file` and `download`

These methods operate on different kinds of source:

- `download_file` retrieves a file stored by Bale, using its Bale file identifier or `File` object.
- `download` retrieves content from a URL and saves it locally.

Choose the method based on where the file currently exists.

### Callback Queries

An inline keyboard button with `callback_data` can generate a callback query. The callback query contains an identifier and the data supplied by the button.

#### `answer_callback_query`

`answer_callback_query` acknowledges a callback query. Its `callback_id` must be the callback query identifier, not the message ID, chat ID, or user ID.

The optional `text` is the short response shown for the interaction. `show_alert` controls whether that response is presented as an alert.

Answering a callback query and sending a message are separate actions:

1. Answer the callback query to acknowledge the button interaction.
2. Send or edit a message if the bot also needs to change chat content.

A callback button with a URL is different: it opens the URL rather than sending callback data to the bot. A handler that expects a callback query should therefore be paired with a button that actually uses callback data.

#### `ask_review`

`ask_review` requests a review from a user after a delay. The documented delay range is 0 to 10 seconds.

This method is a specific Bale API operation. It is not a general scheduling system and should not be used as a replacement for application timers or background jobs.

### Chat and Member Management

Chat-management methods operate on two distinct entities: the chat and the member within that chat. The `chat_id` identifies where the operation takes place; the `user_id` identifies the member being affected.

This distinction is especially important in group chats, where multiple users share one `chat_id`.

#### `get_chat`

`get_chat` retrieves information about a chat and returns `ChatFullInfo`. It is useful when the application needs detailed chat information rather than only the chat ID present in an update.

When called inside an active handler, the current update can supply the chat ID if the argument is omitted. Outside that context, provide the chat ID explicitly.

#### `get_chat_administrators`

`get_chat_administrators` retrieves the administrators of a chat. The response is a collection-like `ChatAdministratorsResponse`, so it can be iterated over to inspect individual administrators.

This method is appropriate when the application needs to inspect the administrator list. It is different from `get_chat_member`, which retrieves information about one specific user.

#### `get_chat_member_count`

`get_chat_member_count` retrieves the number of members in a chat. Its result is a count, not a collection of member objects.

Use it when the application only needs the total number. If the application needs information about a particular person, use `get_chat_member`.

#### `get_chat_member`

`get_chat_member` retrieves the membership information for one user in a chat. It requires the `user_id`; the chat ID can be resolved from the active update when omitted in a handler.

The user ID and chat ID identify different parts of the lookup. A user can participate in more than one chat, so a user ID alone does not fully identify the membership record.

#### `ban_member` and `unban_member`

`ban_member` bans a user from a chat. `unban_member` removes a ban.

The optional `only_if_banned` argument controls whether the unban operation is conditional on the user currently being banned. Check the documented default for the version being used rather than assuming that every alias has the same default.

These operations affect the member's participation in the chat. They are not the same as changing the sending permissions of a member who remains in the chat.

#### `restrict_member`

`restrict_member` changes a member's permissions. The method exposes individual permission arguments for text messages, audio, documents, photos, videos, video notes, voice notes, polls, other messages, web page previews, chat information, invitations, and pinned messages.

Many permission arguments default to `None`. `None` should not casually be treated as equivalent to `False`: one represents an omitted/unspecified value, while the other explicitly supplies a boolean value.

`use_independent_chat_permissions` controls whether the permission fields are treated independently. `until_date` is a Unix timestamp describing when the restriction expires.

Because this method can change many permissions at once, pass only the values the application intends to control. Avoid building a large permission dictionary from unvalidated user input.

#### `promote_member`

`promote_member` promotes a member and assigns administrative permissions. The available permission fields include capabilities such as changing chat information, posting or editing messages where supported, deleting messages, managing video chats, inviting users, and restricting members.

Promotion is not the same as restriction. Use `restrict_member` to control member-level permissions and `promote_member` to assign administrative capabilities.

#### `leave_chat`

`leave_chat` requests that the bot leave a chat. It affects the bot's own participation; it does not ban another user or remove a member.

#### Chat Settings

The following methods change chat information:

- `set_chat_photo` changes the chat's profile photo.
- `delete_chat_photo` removes the current profile photo.
- `set_chat_description` sets the chat description.
- `set_chat_title` changes the chat title.

These are chat-management operations, not message-sending operations. For `set_chat_photo`, mark a local filesystem path with `is_local_file=True`.

#### `set_chat_photo`

`set_chat_photo` changes the profile photo of the target chat. Supply the photo through `file` or the keyword-only alias `photo`; do not pass both. If the value is a local filesystem path, set `is_local_file=True`. The method accepts either argument name so existing calls using `file` remain compatible.

This method changes the chat's profile image; it does not send a photo message to the chat. Use `send_photo` when the intention is to post an image as a message.

#### `delete_chat_photo`

`delete_chat_photo` removes the profile photo of the target chat. It does not delete photo messages previously sent in the conversation.

#### `set_chat_description`

`set_chat_description` sets the description of a chat. The description is chat metadata, not a message body. Use `send_message` if the intention is to publish text in the conversation.

#### `set_chat_title`

`set_chat_title` changes the chat's title. The `title` argument is the new title, while `chat_id` identifies the chat being modified.

The title and description are separate chat fields. Changing one does not imply that the other is changed.

#### `pin_message`

`pin_message` pins a specific message in the target chat. It requires a message ID. The message ID must belong to the chat identified by `chat_id`.

Pinning does not create a copy of the message or send a new message. It changes the chat's pinned-message state.

#### `unpin_message`

`unpin_message` unpins a selected message. Supply the message ID when one particular pinned message should be unpinned.

This is different from `unpin_all_message`, which removes all pinned messages in the chat.

#### `unpin_all_message`

`unpin_all_message` unpins all pinned messages in the target chat. Because it affects every pinned message, use it only when removing the full pinned-message set is intended.

#### Pinning Messages

`pin_message` pins a selected message. `unpin_message` unpins a selected message, while `unpin_all_message` removes all pinned messages.

A message ID should be interpreted together with its chat ID. A message ID alone is not a globally unique destination reference across every chat.

### Invite Links

#### `create_invite_link`

`create_invite_link` creates an invite link for a chat. The returned value is a link string or `None`.

Creating a link and exporting the primary link are different operations. Use this method when a new invite link is needed.

#### `revoke_invite_link`

`revoke_invite_link` revokes a previously created link. The link to revoke must be supplied explicitly.

Revoking a link is not the same as deleting the chat or removing an existing member. It affects the invitation represented by that link.

#### `export_invite_link`

`export_invite_link` exports the primary invite link for a chat. It retrieves the primary link rather than creating a separate invite link.

### Editing and Deleting Messages

Editing methods modify an existing message. They do not create a new message.

#### `edit_message`

`edit_message` edits the text of an existing message. It requires the target `message_id` and replacement text. It can also update the attached markup.

Use it when the message itself should remain the same logical message but its text or keyboard should change.

#### `edit_caption`

`edit_caption` edits the caption associated with a media message. It is the appropriate method when the media remains but its caption needs to change.

#### `edit_markup`

`edit_markup` changes the keyboard markup attached to an existing message. It is useful when the content should remain unchanged but the available buttons need to be replaced or removed.

Passing `None` as the markup is a way to express that no markup should be attached, where supported by the API.

#### `delete_message`

`delete_message` deletes a message identified by its message ID and chat. This is a destructive operation. Make sure that both identifiers point to the intended message before calling it.

### Payments and Transactions

Payment methods represent different stages of an invoice and payment flow. They should not be treated as ordinary message methods.

#### `LabeledPrice`

`LabeledPrice` represents one line item in an invoice. It contains a label and an amount. An invoice's `prices` value is a list of these objects.

The `send_invoice` and `create_invoice_link` methods validate that `prices` is a non-empty list of `LabeledPrice` values. Passing a plain string or an empty list does not satisfy that documented requirement.

#### `send_invoice`

`send_invoice` sends an invoice message to a chat. It requires a title, description, payload, provider token, and a non-empty `prices` list. Each item may be a `LabeledPrice` object or an API-shaped dictionary; objects exposing `to_dict()` are converted before sending.

The payload is defined by the bot application. It is useful for associating the payment flow with an order or internal record, but it should not be treated as proof that payment has succeeded.

`photo_url` can supply an invoice image. `reply_to_message_id` can associate the invoice with a message in the destination chat.

#### `create_invoice_link`

`create_invoice_link` creates a URL for an invoice without sending an invoice message. It uses the invoice information and returns a link string or `None`. Its `prices` argument accepts a non-empty list of `LabeledPrice` objects or API-shaped dictionaries, using the same conversion behavior as `send_invoice`.

The key difference is the delivery mechanism: `send_invoice` sends a message, while `create_invoice_link` creates a URL that the application can share separately.

#### `answer_pre_checkout_query`

`answer_pre_checkout_query` answers a pre-checkout query. It requires the pre-checkout query ID and an `ok` decision. An optional error message can explain why the query is rejected.

The query ID is not the invoice payload or transaction ID. Use the identifier from the `PreCheckoutQuery` object.

#### `inquire_transaction`

`inquire_transaction` retrieves information about a transaction using its transaction ID. It returns a dictionary containing the API response.

It is an information lookup. It does not create an invoice, initiate a payment, or answer a pre-checkout query.

### Referral Links

#### `create_referral_link`

`create_referral_link` creates a referral link using a payload supplied by the application. The payload is the value the bot wants to associate with the referral/start flow.

Choose a payload format that the application can interpret later. For example, an application might encode an internal campaign or referral record identifier. The format is an application-level choice.

#### `extract_referral_payload`

`extract_referral_payload` extracts a referral payload from text that may contain a referral link or payload. It returns a string or `None`.

This is a parsing operation. It does not create or validate a referral record in the application's database.

### Sticker Management

#### `upload_sticker_file`

`upload_sticker_file` uploads sticker file data for a user. It is a file-upload stage in the sticker workflow.

#### `create_new_sticker_set`

`create_new_sticker_set` creates a new sticker set for a user. It requires the owner user ID, a unique set name, a display title, and sticker data accepted by the implementation. Optional `sticker_format` and `sticker_type` values can be supplied when the sticker set requires an explicit format or type. A local sticker path is uploaded as file data rather than sent as a path string.

The set name and display title serve different purposes: the name identifies the set, while the title is the user-facing display label.

#### `add_sticker_to_set`

`add_sticker_to_set` adds sticker data to an existing sticker set. It needs the owner user ID, the set name, and the sticker data.

Uploading a sticker file, creating a set, and adding a sticker to a set are related but distinct operations. Use the operation that corresponds to the current stage of the workflow.

### Webhook Management

#### `set_webhook`

`set_webhook` configures the public HTTPS URL that receives updates. The method requires an absolute URL with the `https` scheme and rejects relative or non-HTTPS URLs before contacting Bale. The endpoint must also be reachable by Bale.

A local development address that only the bot's own computer can reach is not automatically a usable public webhook endpoint. Webhook hosting requires the network and server setup to make the configured endpoint reachable.

#### `delete_webhook`

`delete_webhook` removes the configured webhook. It is useful when changing the update-delivery method or removing an existing webhook configuration.

#### `get_webhook_info`

`get_webhook_info` retrieves information about the current webhook configuration. Use it to inspect the configured state rather than assuming that a previous `set_webhook` call is still valid.

### Bot Commands

#### `set_my_commands`

`set_my_commands` configures the command list shown for the bot. The `commands` argument contains command definitions accepted by the API.

The command list is a user-facing description of available commands. It does not register Python functions.

#### `get_my_commands`

`get_my_commands` retrieves the configured command list. An empty list means that no command list is available through this method.

#### `delete_my_commands`

`delete_my_commands` removes the configured command list. It does not remove the Python handler functions from the running program.

A command has two separate parts:

1. The command definition shown to users.
2. The handler logic that processes the corresponding update.

Both should be configured when the bot needs a visible command that also performs an action.

### Download Utilities

#### `create_download_link`

`create_download_link` creates a download link from a supplied file path and returns a string.

It is a helper for producing a link. It is not the same as downloading a remote URL or retrieving a Bale file by its file ID.

#### `download`

`download` accepts either one HTTPS URL string or a non-empty list/tuple of URLs. A single URL keeps the simple call form; multiple URLs are downloaded as a batch.

`file_name` can specify the output filename for one URL. For a batch, provide a list/tuple with one filename per URL. If it is omitted, Bauson derives each filename from the final component of that URL's path. The filenames must be names rather than directory paths.

`count_synchronic` sets the maximum number of downloads running concurrently and defaults to `3`. For example:

```python
await bot.download("https://example.com/archive.zip")

await bot.download(
    ["https://example.com/one.zip", "https://example.com/two.zip"],
    count_synchronic=2
)
```

The method renders a terminal progress display for each active download. It shows the filename, a progress bar, transferred/total size when known, transfer speed, and whether the file is still downloading or complete. The speed shown is the measured transfer speed for that file, not a separate measurement of the device's entire internet connection. A single download returns `True`; a batch returns a list of boolean results in input order.

### Compatibility Aliases

Some method names are convenience aliases for other methods. They do not represent separate API capabilities.

The documented aliases include:

| Alias | Equivalent method |
| --- | --- |
| `send_chat_action(action)` | `send_action` |
| `edit_message_text(message_id, text)` | `edit_message` |
| `edit_message_caption(message_id)` | `edit_caption` |
| `edit_message_reply_markup(message_id, reply_markup)` | `edit_markup` |
| `ban_chat_member(user_id)` | `ban_member` |
| `unban_chat_member(user_id, only_if_banned=False)` | `unban_member` |
| `promote_chat_member(user_id, **permissions)` | `promote_member` |
| `pin_chat_message(message_id)` | `pin_message` |
| `unpin_chat_message(message_id=None)` | `unpin_message` |
| `unpin_all_chat_messages(chat_id=None)` | `unpin_all_message` |
| `create_chat_invite_link(chat_id=None)` | `create_invite_link` |
| `revoke_chat_invite_link(invite_link)` | `revoke_invite_link` |

An alias is useful for compatibility with familiar naming conventions. When reading behavior or debugging a problem, follow the alias to the underlying method because that is where the actual operation is performed.

Do not assume that every alias has exactly the same default argument values as the method it calls. The documented alias signature may specify a default that differs from the target method's default.

### Waiting for User Input with `input`

`input()` is a conversation-oriented operation: it sends a prompt and waits for a matching response rather than merely sending a message and immediately returning.

Its arguments have distinct responsibilities:

- `text` is the prompt sent to the user. An empty string is valid when the application wants to wait without sending visible prompt text.
- `chat_id` identifies the chat where the prompt is sent.
- `wait_for` optionally selects the chat ID whose incoming response should satisfy the wait. If omitted, the current update's chat ID is used.
- `time_out` controls how long the operation waits. `None` means that the wait has no configured time limit.

The response is matched using both the selected chat ID and the sender ID from the current update. A response from another user in the same group does not satisfy the pending input operation.

`input()` must be called from an update handler whose update contains a known user ID. It cannot safely create a pending response for an unknown sender. When called in a group or channel, provide `chat_id` explicitly for the prompt destination; the current handler context supplies the expected sender identity.

If the configured `time_out` expires before a matching response arrives, `input()` raises Bauson's `TimeoutError`. When `time_out=None`, the operation waits indefinitely and does not raise `TimeoutError` merely because a timer expired.

Treat `input()` as a waiting operation, not as a replacement for `send_message` or `reply`. Use a regular sending method when no response is required; use an input-waiting operation when the next step of the application depends on receiving a response.

### Runtime Methods

Runtime methods control the lifetime of the bot. They are different from methods that send one API request.

#### `start`

`start` is the asynchronous entry point. It can be awaited from an application that already manages an asyncio event loop.

Its `polling` argument selects the update-delivery mode: `True` uses polling, while `False` starts in webhook mode. Additional keyword arguments are forwarded by the implementation.

Use `start` when Bauson is one component of a larger asynchronous application.

#### `stop`

`stop` asynchronously requests that the bot stop. It is a lifecycle operation rather than an API message operation.

Calling `stop` is a request to stop the bot's runtime. It should not be confused with closing the HTTP session and cleaning up all resources.

#### `close`

`close` stops the bot's running tasks and closes its HTTP session. It is the cleanup operation for the client resources.

When an application is responsible for its own lifecycle, it should ensure that the client is properly closed when it is no longer needed.

#### `run`

`run` is the synchronous entry point for a typical standalone bot script.

Its documented options include:

| Parameter | Default | Purpose |
| --- | --- | --- |
| `timeout` | `15` | Polling timeout |
| `sleep` | `0.7` | Delay between polling cycles |
| `webhook_path` | `"/webhook"` | Local path used by the webhook server |
| `host` | `"0.0.0.0"` | Host address for the webhook server |
| `port` | `8000` | Port for the webhook server |
| `webhook_url` | `None` | Public webhook URL used in webhook mode |
| `webhook_secret` | `None` | Secret used to validate webhook requests |
| `professional` | `False` | Enables per-update performance reports |

`run` manages the event loop for a standalone application. It cannot be called from an already-running event loop. Use `await bot.start()` when another part of the application already owns the loop. Both `run()` and `start()` accept `professional=True` to enable per-update performance reporting.

The `timeout` and `sleep` options have different purposes. `timeout` configures polling behavior; `sleep` configures the delay between polling cycles.

#### Choosing Between `run` and `start`

| Method | Call style | Intended use |
| --- | --- | --- |
| `run()` | Synchronous | Normal standalone execution |
| `run(professional=True)` | Synchronous | Standalone execution with a performance report after every processed update |
| `await start()` | Asynchronous | Integration into an existing event loop |

Do not call `run()` from inside an active event loop. Do not use `start()` without awaiting it.

## Filters

Filters decide which updates are eligible for a registered handler. A filter does not send a response, change a message, or perform the handler's main business logic. It expresses a condition that an update must satisfy before the handler is selected.

For the full list of filter factories and their exact parameters, see [Filters](filters.md).

### How Filter Evaluation Works

Each filter factory returns a `Filter` object. The object represents a condition that can be evaluated against an update.

For example:

```python
@bot.on_update(filters.text())
async def handle_text(update):
    await bot.reply("This update contains text.")
```

The filter does not call `handle_text` by itself. It is part of the handler registration. When an update is received, Bauson evaluates the registered condition and determines whether the handler should process that update.

This separation makes it possible to keep routing logic outside the handler body.

### Combining Conditions

Bauson filters support three composition operators:

| Operator | Meaning | Result |
| --- | --- | --- |
| `&` | AND | Both conditions must pass |
| `|` | OR | At least one condition must pass |
| `~` | NOT | Reverses the condition result |

For example:

```python
@bot.on_update(filters.private() & filters.text())
async def private_text(update):
    await bot.reply("Private text received.")
```

This handler accepts updates that satisfy both conditions.

An OR expression accepts either condition:

```python
@bot.on_update(filters.photo() | filters.video())
async def media(update):
    await bot.reply("Media received.")
```

A NOT expression reverses a condition:

```python
@bot.on_update(~filters.private())
async def non_private(update):
    await bot.reply("This is not a private chat.")
```

Use parentheses when combining multiple operators. Parentheses make the intended grouping visible and prevent readers from having to infer how the expression should be interpreted.

```python
@bot.on_update(
    filters.private() & (filters.text() | filters.photo())
)
async def private_content(update):
    await bot.reply("Private text or photo received.")
```

### Text Matching and Commands

The text-related filters have different matching intentions.

#### `filters.text`

`filters.text()` checks for text. When a pattern is supplied, the text is checked against the given regular expression.

Use the no-argument form when any text message is acceptable. Use a pattern when the handler should accept only text matching a particular structure.

#### `filters.caption`

`filters.caption()` checks whether a caption is present. A caption is text attached to media, not the same field as the message's ordinary text.

If the application needs to handle both ordinary text and media captions, it should account for both cases rather than assuming they are one field.

#### `filters.equals`

`filters.equals(text)` checks whether the message text exactly matches the supplied string.

This is suitable for exact choices such as a fixed menu option. It is not a partial search and should not be used when additional text or arguments are expected.

#### `filters.regex`

`filters.regex(pattern)` is an alias for `filters.text(pattern)`. It checks message text against a regular expression.

Use it when the handler needs pattern matching rather than exact equality. Remember that regular-expression syntax has its own rules for escaping, anchors, and grouping.

#### `filters.command`

`filters.command()` accepts text beginning with `/` as a command. If a command name is supplied, the name must match exactly, with or without arguments.

The command name should be supplied without the leading slash. The filter raises `ValueError` if the provided name begins with `/`.

For example:

```python
@bot.on_update(filters.command("start"))
async def start(update):
    await bot.reply("Welcome.")
```

A command filter identifies the command form of the update. The handler remains responsible for interpreting any arguments that follow the command.

#### `filters.is_referral`

`filters.is_referral()` checks whether the message is a `/start` command followed by an additional payload.

This distinguishes a plain start command from a start command carrying referral data. The filter does not replace the application's own interpretation or storage of that payload.

### Chat Type Filters

The chat-type filters distinguish where the update occurred:

- `filters.private()` accepts updates whose chat type is `private`.
- `filters.group()` accepts updates whose chat type is `group`.
- `filters.channel()` accepts updates whose chat type is `channel`.

These filters concern the chat, not the identity of the sender. A user ID filter and a chat type filter answer different questions.

For example, `filters.private()` does not mean that a particular user sent the message. It means that the update belongs to a private chat.

### Chat and User Identification

#### `filters.user_id`

`filters.user_id(id)` accepts updates from the specified numeric user ID. A numeric string is also accepted. A non-numeric value raises `ValueError`.

This filter identifies the sender, not the destination chat.

#### `filters.chat_id`

`filters.chat_id(id)` accepts updates from the specified numeric chat ID. A numeric string is also accepted. A non-numeric value raises `ValueError`.

This filter identifies the conversation. In a group, it can accept updates from multiple users because they share the same chat.

Do not replace one with the other when the requirement is specifically about an individual user or a particular group.

### Member and Membership Events

#### `filters.new_member`

`filters.new_member()` checks whether `new_chat_members` is not `None`. It is used for updates that contain new chat members.

The field represents a collection of users who joined. If an application needs to greet or record each new member, it should inspect the collection rather than assume that exactly one person joined.

#### `filters.left_member`

`filters.left_member()` checks whether `left_chat_member` is not `None`. It is used for updates that report a member leaving.

The field identifies the user who left. It is not the same as a membership-status lookup for the current sender.

### Membership Checks

The membership filters query a user's status in a chat. Unlike simple field checks, they are asynchronous because the status check is performed through chat-member information.

#### `filters.is_joined`

`filters.is_joined(*chat_ids)` checks whether the user is a member, creator, or administrator in all supplied chats.

The filter accepts one or more numeric chat IDs or chat usernames beginning with `@`. It raises `ValueError` if no chat IDs are supplied or if an ID is neither numeric nor prefixed with `@`.

The word *all* matters: when several chats are supplied, the condition concerns every specified chat.

#### `filters.not_is_joined`

`filters.not_is_joined(*chat_ids)` checks whether the user is not a member, creator, or administrator in all specified chats.

It has the same input validation requirements as `is_joined`. Do not assume it means “not joined to at least one of these chats”; the documented behavior refers to all supplied chats.

#### `filters.is_admin`

`filters.is_admin()` checks whether the user has either the `administrator` or `creator` status in the current non-private chat. The check is performed through `get_chat_member`.

It is therefore a chat-context membership check, not a global property of the user. A person can have administrator status in one chat and not in another.

#### `filters.is_member`

`filters.is_member()` checks whether the user has member status in the current non-private chat.

#### `filters.is_creator`

`filters.is_creator()` checks whether the user has creator status in the current non-private chat.

#### `filters.is_restricted`

`filters.is_restricted()` checks whether the user has restricted status in the current non-private chat.

These status filters should not be treated as interchangeable. Each one represents a distinct status. Choose the filter that matches the authorization rule the handler needs.

### Update Content Filters

Content filters inspect the type of data present in an update.

| Filter | What it checks |
| --- | --- |
| `filters.callback_query()` | A callback query is present; optional `button_data` must match exactly |
| `filters.pre_checkout_query()` | A pre-checkout query is present |
| `filters.contact()` | A contact is present; optional `phone_number` must match exactly |
| `filters.location()` | A location is present |
| `filters.forward()` | A forwarded message is present, based on `forward_date` |
| `filters.reply()` | The update is a reply to another message |
| `filters.document()` | A document is present |
| `filters.audio()` | An audio file is present |
| `filters.photo()` | A photo is present |
| `filters.voice()` | A voice message is present |
| `filters.video()` | A video is present |
| `filters.animation()` | An animation is present |
| `filters.sticker()` | A sticker is present |
| `filters.successful_payment()` | A successful payment is present |
| `filters.invoice()` | An invoice is present |
| `filters.entity()` | Message entities are present |

The purpose of these filters is to route updates by the kind of content they contain. They do not download files, parse media contents, or perform payment processing.

For example, `filters.document()` only identifies an update containing a document. The handler still needs to access the document model, inspect its properties, and call `get_file` or `download_file` if it needs the actual file contents.

### Asynchronous Filters

Some filters can decide using fields already present in the update. Other filters need to retrieve external information or state.

Membership filters and `filters.at_state` are asynchronous. They must be evaluated with asynchronous execution because they perform work that may require waiting.

When an asynchronous filter is combined with another filter, the whole expression may require asynchronous evaluation. This is normal and should be handled by Bauson's update-processing system.

Do not manually call an asynchronous filter and treat its result as an immediate boolean. An asynchronous operation produces an awaitable result, not the final boolean value at the moment the function is called.

### State Filters

`filters.at_state(manager, state=None)` checks the state associated with the update's user using the supplied `StateManager`.

The `manager` argument identifies which state manager should be queried. The optional `state` argument identifies the state name to match. If `state` is omitted, the filter accepts any non-`None` state.

The filter is asynchronous because it retrieves state information.

A state filter is useful when a conversation has multiple steps. It allows handlers to be selected according to the user's current step instead of requiring every handler to manually inspect state before doing anything.

The state manager and the state value must refer to the same state system used by the application. A filter cannot infer a state that the application never stored.

### Filter Design Guidelines

A filter should describe the conditions under which a handler is relevant. The handler should then perform the operation.

A practical design usually follows these rules:

1. Use a filter to route by update type, chat type, user, command, or state.
2. Keep the handler focused on the work for that category.
3. Check optional model fields before accessing them.
4. Use asynchronous filters only where the condition needs an asynchronous lookup.
5. Avoid repeating the same long condition in many handlers when a clear helper or shared filter expression would make the code easier to read.
6. Do not assume a filter validates every value the handler later uses.

A filter passing means that its condition matched. It does not guarantee that a later API request will succeed or that the handler's application logic is correct.

## Models

Bauson models represent incoming update data, messages, users, chats, media, keyboard structures, and API responses. They provide structured access to data returned by Bale.

Most response models are created automatically by `BotClient` methods. In ordinary application code, the developer generally receives these objects from an update or API call instead of manually constructing response models.

For the exact field catalogue, see [Models](models.md).

### Models Are Structured API Data

A model is not merely a renamed dictionary. It represents a particular kind of object with fields that belong to that object.

For example:

- `Update` represents an incoming event.
- `User` represents a user account.
- `Chat` represents a conversation.
- `ReplyMessage` represents message data.
- `File` represents file information returned by a file lookup.
- `MessageResponse` represents the result of sending a message.

The type of object matters because the same field name can have different meanings in different contexts.

### The Update Object

`Update` represents an incoming update received from Bale. It may contain a new message, an edited message, a channel post, a callback query, a payment-related query, or other supported data.

Important fields include:

| Field | Meaning |
| --- | --- |
| `update_id` | Unique identifier of the update |
| `message_id` | Message ID, if available |
| `date` | Message date as a Unix timestamp |
| `text` | Message text |
| `caption` | Caption of a media message |
| `author` | User who sent the message |
| `chat` | Chat where the update occurred |
| `message` | New incoming message as a `ReplyMessage` |
| `edited_message` | Edited message as a `ReplyMessage` |
| `channel_post` | New channel post as a `ReplyMessage` |
| `edited_channel_post` | Edited channel post as a `ReplyMessage` |
| `reply_to_message` | Message being replied to |
| `document`, `audio`, `voice`, `photo`, `video`, `animation`, `sticker` | Attached media data |
| `location` | Shared location |
| `contact` | Shared contact |
| `entities` | Text entities |
| `caption_entities` | Entities in the caption |
| `callback_query` | Callback query information |
| `pre_checkout_query` | Payment pre-checkout information |
| `forward_origin` | Information about the original sender of a forwarded message |
| `forward_from` | Original sender, when available |
| `forward_date` | Forwarded message date |
| `new_chat_members` | Users who joined the chat |
| `left_chat_member` | User who left the chat |
| `successful_payment` | Successful payment information |
| `invoice` | Invoice information |
| `sender_chat` | Chat that sent the message on behalf of a user |
| `user_id` | ID of the user associated with the update |
| `chat_id` | ID of the chat associated with the update |
| `chat_type` | Type of the chat |

Not every field is present in every update. The model can expose several possible event fields, but an individual event normally concerns only one relevant event category.

This is why code such as `update.text.upper()` is unsafe unless the handler has already established that `text` exists and is a string.

A safer pattern is:

```python
@bot.on_update()
async def handle(update):
    if update.text is not None:
        await bot.reply(update.text.upper())
```

The check is not redundant. It protects the handler from updates that contain media, callbacks, membership events, or other data instead of text.

#### `update_id` Is Not `message_id`

An update ID identifies the update delivered by the API. A message ID identifies a message.

A single message-related update can carry both identifiers. They serve different purposes and should not be substituted for one another.

Use `update_id` when dealing with update retrieval and update positions. Use `message_id` when editing, deleting, pinning, or replying to a message.

#### `chat_id` Is Not `user_id`

The chat ID identifies the conversation. The user ID identifies the user associated with the update.

In a private conversation, the values may appear related, but in a group many users share one chat ID. Any application feature that tracks individual users should use a user identifier rather than relying only on the group chat ID.

### Message and ReplyMessage

`ReplyMessage` represents message information. Its documented fields include message ID, date, text, caption, author, chat, and media attachments such as audio, document, photo, voice, video, sticker, and animation.

`Message` is an alias for `ReplyMessage`.

A message model can contain different kinds of content. A text message may have `text`; a media message may have a caption and media object. The handler should use the fields that correspond to the message's actual content.

The `reply_to_message` field on an update refers to the message being replied to. It is not the current message itself.

### User and Chat

#### `User`

`User` represents a Bale user. Its documented attributes include:

- `id`
- `is_bot`
- `first_name`
- `last_name`
- `full_name`
- `username`

The `id` is the numeric user identifier. The `username` is the public username value. `full_name` is a display-oriented name assembled from name fields.

A user object represents the account. It does not identify the chat where a particular message was sent.

#### `Chat`

`Chat` represents the conversation. It can describe a private chat, group, or channel, depending on the update.

The chat object provides the context for operations that target a conversation. The `chat_id` is the identifier that sending and chat-management methods expect when they need a destination.

Do not use a `User` object where a `Chat` object is expected merely because both expose an `id`.

### Media and File Identifiers

Media models expose file-related information such as IDs, size, dimensions, duration, MIME type, and filenames depending on the media type.

A file ID and a unique file ID are distinct:

- `id` is the file identifier used to refer to the file in API operations.
- `unique_id` is a separate unique identifier and should not be substituted for `id` when an API method expects a file ID.

The models include:

- `Document`
- `Audio`
- `Voice`
- `Media`
- `Sticker`
- `Thumb`
- `Photo`
- `PhotoSize`

#### Photo Is a Collection

`Photo` represents a collection of photo sizes. It supports indexing, iteration, and `len()`.

Each item is a `PhotoSize` with its own file ID, unique ID, width, height, and size.

This means `update.photo` is not necessarily a single `PhotoSize`. To select one available size, access an item from the collection:

```python
if update.photo:
    selected_photo = update.photo[-1]
    file_id = selected_photo.id
```

The example checks that the collection exists before indexing it.

#### File and Download Workflow

A common file workflow is:

1. Receive an update containing a media model.
2. Read the media's file ID.
3. Call `get_file` to retrieve file information.
4. Call `download_file` to save the file locally.
5. Process the local file in the application.

The model's file ID is not itself the downloaded file contents. A local path is created only after the download operation writes the file to the destination.

### Collections and Nested Objects

Some models represent collections rather than one object. The documented examples include `Photo`, `Entities`, and `ChatAdministratorsResponse`. These objects support operations such as indexing, iteration, and `len()`.

For example:

```python
administrators = await bot.get_chat_administrators()

for administrator in administrators:
    print(administrator.user.username)
```

A collection should be handled as a collection. Do not assume it has the same attributes as one of its items.

Some models also contain nested objects. For example, a callback query has an associated message and author; a chat administrator has a user object. Accessing nested values requires following the object relationship.

### Text Entities

`Entities` represents a collection of text entities. It supports indexing, iteration, and `len()`.

An `Entity` represents one text entity and exposes:

- `type`
- `offset`
- `length`

The offset and length describe a position in the associated text. They are not independent message IDs or character values.

Entities are useful when the application needs to inspect structured text information such as formatting or other entity types represented by Bale.

### Forward Information

`ForwardOrigin` represents information about the original sender of a forwarded message. Its documented fields include the origin type, date, and original sender as a `User` object when available.

Forward metadata may not always include the same sender information. The `sender_user` field is documented as available when present, so code should not assume it is always populated.

### Callback and Payment Models

#### `CallbackQuery`

`CallbackQuery` represents an inline keyboard callback. Its fields include:

- `id`: callback query identifier.
- `data`: callback data supplied by the button.
- `chat_instance`: global identifier of the chat instance.
- `message`: associated message as a `CallbackMessage`.
- `author`: user who pressed the button.

The callback ID is used to answer the callback query. The callback data is the value used by application logic to decide what the button means.

#### `CallbackMessage`

`CallbackMessage` represents the message associated with a callback query. It contains message ID, date, text, author, and chat.

It is not the same as the callback query itself. The callback query describes the interaction; the callback message describes the message to which the button was attached.

#### `PreCheckoutQuery`

`PreCheckoutQuery` represents a payment pre-checkout query. It includes the query ID, currency, total amount, invoice payload, and author.

Use the query ID when calling `answer_pre_checkout_query`. The payload is application-defined information associated with the invoice.

#### `SuccessfulPayment`

`SuccessfulPayment` represents information about a successful payment. Its fields include currency, total amount, invoice payload, and payment charge identifiers.

It is a payment result model, not a pre-checkout request. The application should distinguish the stage represented by the model.

#### `Invoice`

`Invoice` represents invoice information such as title, description, start parameter, currency, and total amount.

It describes invoice data. It does not by itself prove that the payment has been completed.

### Response Models

API methods can return different model types depending on the operation.

#### `File`

`File` represents the result of a file information request. It includes success/error information and file identifiers, size, and server-side path.

#### `GetMeResponse`

`GetMeResponse` represents the result of `get_me()`. It includes the API status fields and bot identity fields such as ID, username, and name.

#### `MessageResponse`

`MessageResponse` represents the result of sending a message or invoice. It includes status information, the sent message ID, author, date, destination chat, text, forward date, and invoice data when present.

The returned message ID is useful when a later operation needs to edit, delete, or pin the message.

#### `ChatAdministratorsResponse`

`ChatAdministratorsResponse` represents the result of `get_chat_administrators()`. It contains an administrators collection and supports indexing, iteration, and `len()`.

#### Other API Response Models

Methods that modify chat information or perform an API action may return an `ApiResponse` or another documented result type. Check the method's return type instead of assuming that every method returns a `MessageResponse`.

## Keyboards and Input Files

Keyboard classes describe the controls attached to a message. They define how the user can interact with the bot, but they do not replace the update handlers that process those interactions.

For the complete class constructors and parameters, see [Keyboards](keyboards.md).

### Reply Keyboard or Inline Keyboard

The most important distinction is where the keyboard appears and what kind of update its buttons generate.

#### Reply Keyboard

A reply keyboard appears in the chat input area. Its buttons can send text or request supported user data, such as a contact or location.

The reply keyboard is useful for presenting a small set of choices that should be sent as ordinary user input.

#### Inline Keyboard

An inline keyboard is attached to a message. Its buttons can open a URL, send callback data, provide copy text, or use supported web-app information.

An inline keyboard button with `callback_data` generates a callback query. A URL button opens a URL and does not generate the same callback interaction.

This distinction determines which handler the bot needs:

- Use a callback-query filter for buttons that send callback data.
- Use a normal message filter when the user is expected to send a text response through a reply keyboard.
- Do not expect a URL button to call a callback handler.

### Button Actions

`KeyboardButton` supports text, callback data, additional attributes, contact requests, location requests, URLs, style, disabled state, and web-app information.

`InLineButton` supports text, URL, callback data, copy text, web-app information, style, and disabled state. Its documented class style attributes include `Red`, `Green`, and `Blue`.

The button's visible text is not necessarily the data returned to the bot. For a callback button, the application should inspect callback data. For a reply keyboard button, the user interaction may arrive as message text.

Keep callback values stable and unambiguous. If several buttons use similar callback data, the handler may not be able to distinguish which action was selected.

### Keyboard Rows and Layout

A keyboard is assembled from rows. A row groups buttons horizontally; the outer keyboard combines rows into the final layout.

The reply keyboard uses `KeyboardRow` and `Keyboard`. The inline keyboard uses `InLineRow` and `InLine`.

`Keyboard` supports options such as `one_time` and `resize`. `one_time` requests that the keyboard be hidden after use; `resize` requests automatic resizing to fit the screen.

These are display preferences. They do not control whether a handler is registered or whether an update is accepted.

### Removing a Keyboard

`ReplyKeyboardRemove` requests removal of the currently displayed reply keyboard. Its `selective` option controls whether the removal is selective.

Removing a reply keyboard does not delete the message that displayed it. It also should not be confused with editing an inline keyboard attached to a particular message; use `edit_markup` for that operation.

### InputFile and File Sources

`InputFile` represents a file input using one of three source types:

| Constructor | Meaning | Example |
| --- | --- | --- |
| `InputFile.path(value)` | Local filesystem path | `InputFile.path("photo.jpg")` |
| `InputFile.url(value)` | HTTP URL | `InputFile.url("https://example.com/photo.jpg")` |
| `InputFile.id(value)` | Existing Bale file ID | `InputFile.id("BALE_FILE_ID")` |

The object exposes `kind` and `value`. `kind` identifies which source form is being used; `value` stores the supplied string.

These source types should not be confused:

- A local path is resolved by the Python process.
- A URL identifies remote content.
- A Bale file ID identifies content already stored by Bale.

Choosing the correct source representation helps avoid treating a URL as a local path or treating a file ID as a filename.

### `InputMediaPhoto` and `MediaType`

`InputMediaPhoto` is the legacy model for a photo item in `send_media_group`. It remains supported for backward compatibility, but the dictionary format with `MediaType` is recommended for new code.

`MediaType` is an enum defined in `bauson.enums`:

```python
from bauson.enums import MediaType

MediaType.photo
MediaType.video
```

Use these enum members as the `type` value in each media dictionary. Do not pass the strings `"photo"` or `"video"` in place of the enum members.

A media dictionary has this structure:

```python
{
    "type": MediaType.photo,
    "media": "images/photo.jpg",
    "is_local_file": True,
    "caption": "Optional caption"
}
```

`type` and `media` are required. `is_local_file` defaults to `False`, and `caption` is optional. `MediaType` currently supports photos and videos for media groups.

### BotCommand

`BotCommand` represents a command name and its user-facing description.

It is a command definition, not a Python handler. A command can appear in the bot's command list while its actual behavior is implemented separately through `on_update` and a command filter.

### `CopyTextButton`

`CopyTextButton` represents the copy-text option of an inline keyboard button. Its `text` field contains the text offered for copying.

It is different from `callback_data`: copy text is provided for the user to copy, while callback data is sent to the bot as part of a callback query.

## Errors and Exception Handling

Errors can occur while Bauson is processing an update, while the application is executing a handler, or while the client is communicating with Bale. Understanding where the error occurred is the first step toward diagnosing it.

For the exception class reference, see [Errors](errors.md).

### Where Errors Can Occur

A typical update-processing flow contains several stages:

1. Bale delivers an update.
2. Bauson receives and prepares the update.
3. Registered filters are evaluated.
4. A matching handler is selected.
5. The handler executes application code.
6. The handler may call one or more Bot API methods.
7. The API response is processed and returned to the application.

An error at each stage can have a different cause. For example, a Python `NameError` in a handler is not the same kind of problem as a connection failure while sending a message.

### Application Errors

Application errors originate in the user's Python code. Examples include:

- Referencing a variable that does not exist.
- Accessing an attribute that is not present.
- Using a value with the wrong type.
- Assuming an optional field is always populated.
- Passing an invalid argument to a method.
- Performing an operation in the wrong execution context.

When an application error occurs, inspect the traceback and identify the exact line where the exception was raised. Then check the assumptions made by that line.

A common source of errors is assuming that every update contains text. An update may contain media, a callback query, a payment query, or another event instead. Check the relevant field before using it.

### API and Network Errors

API and network errors occur while communicating with Bale. They may be caused by connectivity problems, request timeouts, invalid API parameters, or an error response from the remote API.

A connection failure does not automatically mean that the handler's Python logic is wrong. Likewise, an API rejection may indicate that the request was received but its parameters or the bot's permissions were not acceptable.

When diagnosing an API failure, identify:

- Which method was being called.
- Which destination or object was involved.
- Whether the request reached Bale.
- The exception type or API error information.
- Whether the same operation succeeds with valid parameters and permissions.

Do not print the bot token or other credentials in diagnostic logs.

### TimeoutError

Bauson's `TimeoutError` represents a timeout in an operation that waits for a matching response. In particular, `input()` can raise it when the configured waiting period expires before a matching response arrives.

A timeout is not the same as a network error. A waiting operation may simply not receive the expected response within its allowed time.

When `timeout=None`, the waiting operation is configured to wait indefinitely. It should not raise `TimeoutError` merely because a timeout period elapsed, because no finite timeout was configured.

Handle a timeout as a normal outcome of a time-limited interaction when that is appropriate for the application. For example, the application may tell the user that the waiting period has ended or offer a way to restart the interaction.

### Handling Errors in Handlers

A handler should catch an exception when it can take a meaningful recovery action or provide a useful response. It should not silently suppress every exception.

A narrow exception handler makes the intended recovery behavior clear:

```python
try:
    result = await perform_operation()
except TimeoutError:
    await bot.reply("The waiting period has ended.")
```

This example illustrates the structure only; `perform_operation` represents an application operation.

Catching `Exception` broadly can hide programming errors if the exception is discarded. If broad handling is necessary at an application boundary, log the exception and preserve enough diagnostic information to understand what happened.

### Logging and Diagnostics

A useful error report should identify the exception type and preserve the traceback. The traceback helps locate the line where the failure occurred and shows the call path that led to it.

Avoid logging sensitive data such as bot tokens, private credentials, or unnecessary personal information from messages.

When the bot continues running after a handler error, that does not mean the handler succeeded. It means the runtime has isolated the failure sufficiently to continue processing other work. The failed operation may still need investigation.

## Runtime and Update Processing

Runtime behavior describes how the bot starts, receives updates, dispatches handlers, and shuts down. Understanding this flow is important because a handler's behavior depends partly on the context in which Bauson executes it.

### The Bot Lifecycle

A typical standalone bot follows this sequence:

1. Create a `BotClient`.
2. Register one or more handlers with `on_update`.
3. Start the runtime with `run`.
4. Receive updates from Bale.
5. Evaluate filters and execute matching handlers.
6. Stop the runtime when the application is finished.
7. Close client resources.

Handler registration should happen before the runtime begins receiving updates. This ensures that the handlers are available when updates arrive.

### Polling and Webhook

Bauson supports polling and webhook update delivery.

#### Polling

With polling, the bot requests updates from Bale. The bot initiates the requests and waits for updates to be returned.

Polling is often convenient for a standalone bot because the application does not need to expose a public inbound HTTP endpoint in the same way as a webhook server.

The polling timeout and the delay between polling cycles are separate settings in `run`.

#### Webhook

With webhook delivery, Bale sends updates to the configured public HTTPS endpoint.

A webhook requires a URL that Bale can reach. A local-only URL is not automatically accessible from the internet.

The webhook-related methods have separate responsibilities:

- `set_webhook` configures the endpoint.
- `get_webhook_info` inspects the current configuration.
- `delete_webhook` removes the configuration.

The `start(polling=False)` mode selects webhook operation, while the `run` method exposes webhook server options such as `webhook_path`, `host`, and `port`.

### Synchronous and Asynchronous Entry Points

Bauson offers synchronous entry points for standalone scripts and an asynchronous entry point for applications that already run an event loop.

#### Synchronous Execution

`run()` is a synchronous entry point. They manage the runtime from a normal synchronous script.

```python
bot.run()
```

`run(professional=True)` uses the same synchronous entry point and enables a report after each processed update.

#### Asynchronous Execution

`start()` is asynchronous and should be awaited:

```python
await bot.start()
```

Use it when the bot is integrated into another asynchronous application, such as a service that already owns the event loop.

Do not call `run()` from inside an already-running event loop. Starting a second event loop inside an active one is not the correct way to integrate an asynchronous client.

### Update Queues

`BotClient` exposes two queue-capacity settings:

- `global_queue_maxsize`: maximum configured size of the global update queue.
- `user_queue_maxsize`: maximum configured number of queued updates per user.

The global queue and per-user queues describe different scopes. The global value concerns the overall update flow; the per-user value concerns queued work associated with an individual user.

These settings are capacity controls. They do not guarantee a particular processing speed, and they do not make slow handlers faster.

If a bot receives updates faster than its handlers can complete them, inspect the work performed by the handlers and the queue configuration together. Long-running operations can affect how quickly later work is processed.

### Handler Context

Some methods can infer the current `chat_id` when they are called inside an active update handler. This is a convenience tied to the current update context.

The context should not be assumed to exist everywhere in the application. A helper function called directly by a handler may run within the handler's call path, but a detached background task or an operation executed after the handler has returned should not rely on an implicit destination.

When the destination is not unambiguously available from the current update, pass it explicitly.

### Per-User Workflows in Group Chats

A group chat has one shared chat ID and many user IDs. This matters when the bot tracks an interaction for one person.

For example, if one group member starts a multi-step workflow, the bot should associate that workflow with the intended user rather than treating the entire group as one participant.

A robust application keeps these concepts separate:

- The chat identifies where the interaction takes place.
- The user identifies who is participating.
- The state identifies which step that participant is currently completing.

This distinction prevents one member's response from accidentally being treated as another member's response.

### Graceful Shutdown

`stop()` requests that the bot stop running. `close()` stops running tasks and closes the HTTP session.

These methods are related but not identical. Stopping the runtime and releasing the client's resources are separate lifecycle concerns.

Applications that manage their own event loop should ensure that cleanup is performed when the bot is no longer needed. This avoids leaving network resources open after the application has finished with the client.

### Professional Mode

`run(professional=True)` enables a performance report after every processed update. The report includes processed-update and error counts, average and maximum update-processing times, average and maximum handler-execution times, CPU usage, and RAM usage.

Professional mode can help identify changes in performance over time. For example:

- A growing update-processing time may indicate that the overall update path is taking longer.
- A growing handler-execution time may indicate that application handlers are doing more work or waiting longer.
- An increase in errors may indicate a new application failure or a communication problem.
- CPU and RAM figures provide additional context about local resource usage.

A metric is an observation, not a diagnosis. The report does not automatically identify the exact line of code responsible for a slowdown. Use it together with logs and the handler code.

## State and Conversation Design

A multi-step bot conversation needs a way to remember what the user is currently doing. Without state, each incoming update is handled as an isolated event and the application must infer the conversation step from other stored information.

Bauson's `filters.at_state` is designed to route updates according to the state associated with the update's user and a supplied `StateManager`.



### StateManager API

`StateManager` stores a state for a user-and-chat pair taken from an `Update` object. Keeping both identifiers separate is important in group chats, where multiple users share the same chat. Create it with `StateManager(auto_clear=True)`; automatic expiry cleanup is enabled by default, and `expire` defaults to 300 seconds. An explicit `expire` value must be a finite, positive number; booleans, NaN, and infinity are not valid expiry durations.

```python
from bauson.state import StateManager

state = StateManager()
await state.set_state_for(update, "waiting_for_name", expire=60)
```

| Method | Parameters | Purpose |
|---|---|---|
| `set_state_for(update, state, expire=300)` | `Update`, state value, expiry in seconds | Stores the state using the update's user ID and chat ID. |
| `get_state_for(update)` | `Update` | Retrieves the state associated with the update's user and chat. Returns `None` if no active state exists. |
| `clear_state_for(update)` | `Update` | Clears the state associated with the update's user and chat. |
| `close()` | None | Cancels the automatic cleanup task and releases the manager's background resources. |

### A State Represents a Conversation Step

A state should describe what the application expects from the user next. For example, a registration flow might have states such as:

- Waiting for a name.
- Waiting for an age.
- Finished.

The state is not the user's answer itself. It identifies the stage of the workflow.

The answer should be stored separately as application data. This separation makes it possible to distinguish the current conversation step from the information collected during that step.

### State Manager and State Filter

`filters.at_state(manager, state=None)` reads the state associated with the update's user through the supplied manager.

If a specific `state` is supplied, the filter checks for that state name. If no state is supplied, it accepts any non-`None` state.

Because retrieving state is asynchronous, the filter is asynchronous as well.

### Keep User State Separate in Groups

In a group, the chat ID is shared by all members. A conversation state intended for an individual should therefore be associated with that individual rather than only with the group.

If the application stores state using the chat ID when it actually means user-specific progress, different members may collide with one another.

The correct key depends on the intended scope:

- Per-user workflow: identify the individual user.
- Per-chat workflow: identify the chat.
- Per-user-in-chat workflow: identify both the user and the chat.

The third form is useful when the same user can have separate workflows in multiple chats.

### Clear or Advance State Deliberately

When a user completes a step, update the state to the next step. When the workflow is finished or cancelled, remove or clear the state according to the application's state-management design.

Leaving an old state active can cause later messages to be interpreted as part of a conversation that the user already completed.

## Database Usage

Bauson does not require a particular database library. Database selection belongs to the application.

A database is useful when information needs to persist beyond the lifetime of the running Python process. If the bot does not need to retain information between executions, a database may not be necessary.

### What Should Be Stored

Common examples of application data include:

- User preferences.
- Workflow progress.
- Referral records.
- Order or invoice references.
- Application-specific settings.
- Records that need to be available after a restart.

The choice of schema and database depends on the application. Bauson does not impose a particular schema for these records.

### Choosing a Database

Choose a database based on the project's needs, expected data, deployment environment, and maintenance requirements.

Bauson does not require SQLite or SQLthon. Another database library or database system can be used.

### Using SQLthon Alongside Bauson

If SQLite is suitable for the project, [SQLthon](https://sqlthon.readthedocs.io/) is an optional Python library that can be used alongside Bauson.

Install it separately:

```bash
pip install sqlthon
```

The responsibilities are separate:

- **Bauson** communicates with the Bale messenger and processes bot updates.
- **SQLthon** provides functionality for working with SQLite databases.

SQLthon is not a required Bauson dependency. Using Bauson does not depend on installing SQLthon.

## Common Mistakes and Troubleshooting

### Calling an Async Method Without `await`

Methods that perform asynchronous work must be awaited.

Incorrect:

```python
bot.send_message("Hello", chat_id=123456789)
```

Correct:

```python
await bot.send_message("Hello", chat_id=123456789)
```

Without `await`, the asynchronous operation is not awaited as intended.

### Calling `run()` Inside an Existing Event Loop

`run()` is a synchronous entry point. They cannot be called from inside an already-running event loop.

Use `await bot.start()` when integrating Bauson into an asynchronous application.

### Omitting `chat_id` Outside a Handler

Automatic chat ID resolution depends on the active update context. A method called from a standalone function or independent background task may not have a current update from which to resolve the destination.

Pass `chat_id` explicitly when the method is not being called in a suitable handler context.

### Confusing User IDs and Chat IDs

A user ID identifies a person. A chat ID identifies a conversation. In groups, multiple users share one chat ID.

Use the identifier that matches the operation's purpose.

### Assuming Every Update Contains Text

An update may contain media, a callback query, a payment query, or a membership event. Check the relevant field before accessing it.

### Treating Callback Data as a Message

A callback query is generated by an inline keyboard interaction. Its `data` field is not the same as an ordinary text message.

Use a callback-query filter and answer the callback using its query ID.

### Treating a File ID as a Local Path

A Bale file ID is not a filename on the local filesystem. Use `download_file` when a Bale file needs to be saved locally. Use `is_local_file=True` or `InputFile.path(...)` when supplying a local file to an upload operation.

### Using a Chat ID for Per-User State

In a group, a chat ID is shared. If a workflow belongs to one person, track that person with a user ID or with a user-and-chat key, depending on the intended scope.

### Confusing Polling Timeout and Request Timeout

Polling timeout controls the update retrieval wait. HTTP request timeout controls how long the network request may wait. They are separate settings and should be configured according to their separate purposes.

### Silently Ignoring Exceptions

A handler that catches an exception and discards it may appear to keep running, but the underlying problem remains. Log the exception and preserve diagnostic details so the failure can be investigated.

### Assuming an API Call Succeeded Because No Local Error Was Raised

Use the documented return type and response fields for the method. Some methods return structured response models, some return strings or booleans, and some return other values. Do not assume every method returns the same object shape.

---

For exact signatures, parameter defaults, and the complete reference for each API area, continue to use the main [Bauson documentation](index.md).


## Updated Behavior Reference

This section gathers the important behavior and validation details introduced in the current maintenance update. It supplements the method, filter, model, and keyboard reference pages; it does not replace the existing API catalogue.

### Runtime and update processing

- `start(polling=True, professional=False, **kwargs)` is asynchronous. The `professional` argument is consumed by `start()` and is not forwarded to the internal runtime as an unknown keyword.
- `run(professional=True)` and `await start(professional=True)` enable performance reporting. This is a diagnostic mode; it does not change the bot's message or update semantics.
- Incoming channel posts, which may not have a normal user ID, are routed through the update-processing queue instead of being treated as an ordinary user message in the receiver path.
- Polling offsets are advanced only when an update contains a valid integer `update_id`.
- `get_updates()` validates the optional polling timeout, limit, and per-call request timeout before making the request.

### Message sending and routing

- `send_message(text, ...)` and `reply(text, ...)` require non-empty string text. Invalid text is rejected locally.
- `reply()` applies the client's configured `parse_mode`, just like `send_message()`.
- `forward_message(..., message_thread_id=None)` can target a destination topic/thread.
- `copy_message(..., reply_markup=None, message_thread_id=None)` can attach a keyboard and target a destination topic/thread.
- `send_media_group()` requires a non-empty list or tuple of media items.
- `edit_caption()` accepts an empty caption so an existing caption can be cleared.
- `set_chat_photo()` accepts either `file` or the keyword-only `photo` alias. Supplying both is an error.
- `send_chat_action()` delegates to `send_action()`; these are not separate action implementations.

### Input conversations

`input(text, chat_id=None, wait_for=None, time_out=10, type='text')` sends an optional prompt and waits for a matching response from the same sender in the selected chat. The `type` parameter accepts exactly `text`, `image`, `document`, or `video`. The default is `text`.

- In a private-chat handler, the current chat can be used automatically.
- In a group or channel handler, supply `chat_id` explicitly for the prompt destination.
- The expected sender ID comes from the active update. If the update has no known sender ID, `input()` rejects the operation instead of creating a waiter that could be satisfied by an unrelated user.
- `wait_for` selects the chat ID used to match the response; when omitted, the current update's chat ID is used.
- `time_out` is a non-negative number of seconds or `None`. On expiry, the method raises `TimeoutError`.
- `type='text'` returns the incoming text. `type='image'`, `type='document'`, and `type='video'` return the corresponding media value from the incoming update.
- Updates of a different content type do not complete the wait; Bauson keeps waiting for the requested type from the expected sender in the selected chat.

Example:

```python
name = await bot.input("Enter your name")
photo = await bot.input("Send an image", type="image")
file = await bot.input("Send a document", type="document")
clip = await bot.input("Send a video", type="video")
```

### Referral links

`create_referral_link(payload)` retrieves the bot username when it is not already known and URL-encodes the payload before placing it in the start link. `extract_referral_payload(text)` recognizes a start command with or without a bot mention, such as `/start payload` or `/start@botname payload`.

The payload is application data. Extraction does not verify that a referral exists or that it is valid for a particular user.

### Payments

Both `send_invoice()` and `create_invoice_link()` require a non-empty `prices` list. Each entry can be a `LabeledPrice` instance or a dictionary using the Bale API's expected price fields. A `LabeledPrice` is converted through `to_dict()`; dictionary entries are passed through.

`answer_pre_checkout_query()` requires a boolean `ok` value. When `ok=False`, a non-empty `error_message` must be supplied so the rejection has an explanation.

### Sticker uploads

`create_new_sticker_set()`, `add_sticker_to_set()`, and `upload_sticker_file()` upload local sticker paths as multipart file data. `PathLike` values are supported. `create_new_sticker_set()` additionally accepts optional `sticker_format` and `sticker_type` values.

### Webhooks and URL downloads

- `set_webhook(url)` requires an absolute HTTPS URL.
- `download(urls, file_name=None, count_synchronic=3)` accepts one HTTPS URL or a list/tuple of URLs. It rejects URL credentials and hosts that resolve to non-public IP addresses, and does not follow redirects.
- For multiple URLs, `file_name` can be a list/tuple with one filename per URL. When omitted, filenames are derived from each URL path rather than its query string. Explicit filenames must be filenames, not directory paths.
- `download_file(file, destination, count_synchronic=3)` accepts one Bale file identifier/`File` object or a list/tuple of them. For multiple files, `destination` can be a directory or a matching list/tuple of paths.
- Both download methods limit concurrent transfers with `count_synchronic` (default `3`) and display terminal progress bars with filenames, transferred size, percentage when total size is known, speed, and completion status.
- A single `download()` returns `True`; multiple URLs return a list of boolean results. A single `download_file()` returns a `Path`; multiple files return a list of `Path` objects.

### Models and optional data

Update and response models can contain optional fields that are absent or explicitly `None`, depending on the update type and API response. Nested media and collection fields are created only when corresponding data is present. Check optional attributes before accessing nested properties or iterating over a collection.

`MessageResponse` also exposes returned content fields when present, including `photo`, `document`, `audio`, `video`, `animation`, `voice`, `sticker`, `location`, `contact`, `entities`, and `caption`.

### Filters and keyboards

- `filters.is_admin()` matches both `administrator` and `creator`. Use `filters.is_creator()` when the application needs to distinguish creators from administrators.
- A reply-keyboard `KeyboardButton` does not serialize `callback_data`. Callback data is an inline-keyboard interaction and is serialized by `InLineButton`.
- `KeyboardButton` and `InLineButton` are different button types; use the one that matches the keyboard being built.

### Request and file handling

Local file uploads use multipart file data rather than sending a local path as an ordinary form value. The shared API request path also recreates a closed HTTP session when necessary and handles API responses whose `ok` field is false or zero as unsuccessful responses.

These internal reliability changes do not introduce new public methods. They are described here so application authors know the resulting behavior without needing to depend on implementation details.
