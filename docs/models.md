# **Models**

This module contains the data models used by Balthon to represent
incoming updates, messages, users, chats, media, keyboards, and Bale API
responses.

Most models are created automatically by `BotClient` methods. You
usually do not need to instantiate response models manually.

------------------------------------------------------------------------

# Update

Represents an incoming update received from Bale.

An update may contain a new message, an edited message, a channel post,
a callback query, or other supported data.

## Attributes

| Attribute             | Description                                                   |
|:----------------------|:--------------------------------------------------------------|
| `update_id`           | Unique identifier of the update.                              |
| `message_id`          | ID of the message, if available.                              |
| `date`                | Message date as a Unix timestamp.                             |
| `text`                | Message text.                                                 |
| `caption`             | Caption of a media message.                                   |
| `author`              | User who sent the message.                                    |
| `chat`                | Chat where the update occurred.                               |
| `message`             | New incoming message as a `ReplyMessage` object.              |
| `edited_message`      | Edited message as a `ReplyMessage` object.                    |
| `channel_post`        | New channel post as a `ReplyMessage` object.                  |
| `edited_channel_post` | Edited channel post as a `ReplyMessage` object.               |
| `reply_to_message`    | Message being replied to.                                     |
| `document`            | Attached document.                                            |
| `audio`               | Attached audio file.                                          |
| `voice`               | Attached voice message.                                       |
| `photo`               | Attached photo.                                               |
| `video`               | Attached video.                                               |
| `animation`           | Attached animation.                                           |
| `sticker`             | Attached sticker.                                             |
| `location`            | Shared location.                                              |
| `contact`             | Shared contact.                                               |
| `entities`            | Text entities in the message.                                 |
| `caption_entities`    | Entities in the message caption.                              |
| `callback_query`      | Callback query information.                                   |
| `pre_checkout_query`  | Payment pre-checkout information.                             |
| `forward_origin`      | Information about the original sender of a forwarded message. |
| `forward_from`        | Original sender, when available.                              |
| `forward_date`        | Forwarded message date.                                       |
| `new_chat_members`    | List of users who joined the chat.                            |
| `left_chat_member`    | User who left the chat.                                       |
| `successful_payment`  | Successful payment information.                               |
| `invoice`             | Invoice information.                                          |
| `sender_chat`         | Chat that sent the message on behalf of a user.               |
| `user_id`             | ID of the user associated with the update.                    |
| `chat_id`             | ID of the chat associated with the update.                    |
| `chat_type`           | Type of the chat.                                             |

### Example

``` python
@bot.on_update()
async def handle(update):
    print(update.text)
    print(update.author.username)
    print(update.chat_id)
```

------------------------------------------------------------------------

# User

Represents a Bale user.

## Attributes

| Attribute    | Description                   |
|:-------------|:------------------------------|
| `id`         | User ID.                      |
| `is_bot`     | Whether the user is a bot.    |
| `first_name` | User’s first name.            |
| `last_name`  | User’s last name.             |
| `full_name`  | Combined first and last name. |
| `username`   | User’s username.              |

------------------------------------------------------------------------

# Chat

Represents a chat.

## Attributes

| Attribute          | Description                                |
|:-------------------|:-------------------------------------------|
| `id`               | Chat ID.                                   |
| `type`             | Chat type.                                 |
| `username`         | Chat username, if available.               |
| `first_name`       | First name associated with a private chat. |
| `last_name`        | Last name associated with a private chat.  |
| `full_name`        | Combined first and last name.              |
| `title`            | Chat title.                                |
| `reply_to_message` | Replied-to message, if available.          |

------------------------------------------------------------------------

# ReplyMessage

Represents a message object.

This model is also used for messages contained in incoming updates.

## Attributes

| Attribute    | Description                        |
|:-------------|:-----------------------------------|
| `message_id` | Message ID.                        |
| `date`       | Message date.                      |
| `text`       | Message text.                      |
| `caption`    | Media caption.                     |
| `author`     | Message sender as a `User` object. |
| `chat`       | Chat as a `Chat` object.           |
| `audio`      | Attached audio.                    |
| `document`   | Attached document.                 |
| `photo`      | Attached photo.                    |
| `voice`      | Attached voice message.            |
| `video`      | Attached video.                    |
| `sticker`    | Attached sticker.                  |
| `animation`  | Attached animation.                |

`Message` is an alias for `ReplyMessage`.

------------------------------------------------------------------------

# CallbackQuery

Represents a callback query generated by an inline keyboard button.

## Attributes

| Attribute       | Description                                                         |
|:----------------|:--------------------------------------------------------------------|
| `id`            | Callback query ID.                                                  |
| `data`          | Callback data sent by the button.                                   |
| `chat_instance` | Global identifier of the chat instance.                             |
| `message`       | Message associated with the callback as a `CallbackMessage` object. |
| `author`        | User who pressed the button.                                        |

------------------------------------------------------------------------

# CallbackMessage

Represents the message associated with a callback query.

## Attributes

| Attribute    | Description                        |
|:-------------|:-----------------------------------|
| `message_id` | Message ID.                        |
| `date`       | Message date.                      |
| `text`       | Message text.                      |
| `author`     | Message sender as a `User` object. |
| `chat`       | Chat as a `Chat` object.           |

------------------------------------------------------------------------

# PreCheckoutQuery

Represents a payment pre-checkout query.

## Attributes

| Attribute         | Description                     |
|:------------------|:--------------------------------|
| `id`              | Pre-checkout query ID.          |
| `currency`        | Payment currency.               |
| `total_amount`    | Total payment amount.           |
| `invoice_payload` | Invoice payload.                |
| `author`          | User who initiated the payment. |

------------------------------------------------------------------------

# Location

Represents a geographic location.

## Attributes

| Attribute   | Description           |
|:------------|:----------------------|
| `latitude`  | Latitude coordinate.  |
| `longitude` | Longitude coordinate. |

------------------------------------------------------------------------

# Contact

Represents a shared contact.

## Attributes

| Attribute      | Description                    |
|:---------------|:-------------------------------|
| `phone_number` | Contact phone number.          |
| `first_name`   | Contact first name.            |
| `last_name`    | Contact last name.             |
| `user_id`      | Contact user ID, if available. |

------------------------------------------------------------------------

# Document

Represents a document sent to the bot.

## Attributes

| Attribute   | Description             |
|:------------|:------------------------|
| `id`        | File ID.                |
| `unique_id` | Unique file identifier. |
| `name`      | Original file name.     |
| `mime_type` | MIME type of the file.  |
| `size`      | File size in bytes.     |

------------------------------------------------------------------------

# Audio

Represents an audio file.

## Attributes

| Attribute   | Description                |
|:------------|:---------------------------|
| `id`        | File ID.                   |
| `unique_id` | Unique file identifier.    |
| `duration`  | Audio duration in seconds. |
| `title`     | Audio title.               |
| `name`      | Original file name.        |
| `mime_type` | MIME type.                 |
| `size`      | File size in bytes.        |

------------------------------------------------------------------------

# Voice

Represents a voice message.

## Attributes

| Attribute   | Description                        |
|:------------|:-----------------------------------|
| `id`        | File ID.                           |
| `unique_id` | Unique file identifier.            |
| `duration`  | Voice message duration in seconds. |
| `mime_type` | MIME type.                         |
| `size`      | File size in bytes.                |

------------------------------------------------------------------------

# Media

Represents video or animation media.

## Attributes

| Attribute   | Description                    |
|:------------|:-------------------------------|
| `id`        | File ID.                       |
| `unique_id` | Unique file identifier.        |
| `width`     | Media width.                   |
| `height`    | Media height.                  |
| `duration`  | Media duration in seconds.     |
| `mime_type` | MIME type.                     |
| `size`      | File size in bytes.            |
| `thumb`     | Thumbnail as a `Thumb` object. |

------------------------------------------------------------------------

# Sticker

Represents a sticker.

## Attributes

| Attribute     | Description                             |
|:--------------|:----------------------------------------|
| `id`          | File ID.                                |
| `unique_id`   | Unique file identifier.                 |
| `type`        | Sticker type.                           |
| `width`       | Sticker width.                          |
| `height`      | Sticker height.                         |
| `is_animated` | Whether the sticker is animated.        |
| `is_video`    | Whether the sticker is a video sticker. |
| `set_name`    | Sticker set name.                       |
| `size`        | File size in bytes.                     |
| `thumb`       | Sticker thumbnail as a `Thumb` object.  |

------------------------------------------------------------------------

# Thumb

Represents a media thumbnail.

## Attributes

| Attribute   | Description             |
|:------------|:------------------------|
| `id`        | File ID.                |
| `unique_id` | Unique file identifier. |
| `width`     | Thumbnail width.        |
| `height`    | Thumbnail height.       |
| `size`      | File size in bytes.     |

------------------------------------------------------------------------

# Photo

Represents a collection of photo sizes.

The object supports indexing, iteration, and `len()`.

## Attributes

| Attribute | Description                  |
|:----------|:-----------------------------|
| `photos`  | List of `PhotoSize` objects. |

### Example

``` python
@bot.on_update()
async def handle(update):
    if update.photo:
        photo = update.photo[-1]
        print(photo.id)
```

------------------------------------------------------------------------

# PhotoSize

Represents one available size of a photo.

## Attributes

| Attribute   | Description             |
|:------------|:------------------------|
| `id`        | File ID.                |
| `unique_id` | Unique file identifier. |
| `width`     | Photo width.            |
| `height`    | Photo height.           |
| `size`      | File size in bytes.     |

------------------------------------------------------------------------

# Entities

Represents a collection of text entities.

The object supports indexing, iteration, and `len()`.

## Attributes

| Attribute  | Description               |
|:-----------|:--------------------------|
| `entities` | List of `Entity` objects. |

------------------------------------------------------------------------

# Entity

Represents one text entity.

## Attributes

| Attribute | Description                           |
|:----------|:--------------------------------------|
| `type`    | Entity type.                          |
| `offset`  | Entity starting position in the text. |
| `length`  | Entity length.                        |

------------------------------------------------------------------------

# ForwardOrigin

Represents information about the original sender of a forwarded message.

## Attributes

| Attribute     | Description                                         |
|:--------------|:----------------------------------------------------|
| `type`        | Origin type.                                        |
| `date`        | Forward date.                                       |
| `sender_user` | Original sender as a `User` object, when available. |

------------------------------------------------------------------------

# SuccessfulPayment

Represents information about a successful payment.

## Attributes

| Attribute                    | Description                         |
|:-----------------------------|:------------------------------------|
| `currency`                   | Payment currency.                   |
| `total_amount`               | Total payment amount.               |
| `invoice_payload`            | Invoice payload.                    |
| `telegram_payment_charge_id` | Telegram payment charge identifier. |
| `provider_payment_charge_id` | Payment provider charge identifier. |

------------------------------------------------------------------------

# Invoice

Represents invoice information.

## Attributes

| Attribute         | Description              |
|:------------------|:-------------------------|
| `title`           | Invoice title.           |
| `description`     | Invoice description.     |
| `start_parameter` | Invoice start parameter. |
| `currency`        | Invoice currency.        |
| `total_amount`    | Total invoice amount.    |

------------------------------------------------------------------------

# Button

Represents a button in a reply keyboard.

## Parameters

| Parameter name     | Required/Optional | Description                                                  |
|:-------------------|:------------------|:-------------------------------------------------------------|
| `text`             | Required          | Button text.                                                 |
| `request_contact`  | Optional          | Requests the user’s contact when pressed. Default: `False`.  |
| `request_location` | Optional          | Requests the user’s location when pressed. Default: `False`. |

### Example

``` python
Button("Share contact", request_contact=True)
```

------------------------------------------------------------------------

# KeypadRow

Represents one row of reply keyboard buttons.

## Parameters

| Parameter name | Required/Optional | Description                          |
|:---------------|:------------------|:-------------------------------------|
| `buttons`      | Required          | List of `Button` objects or strings. |

### Example

``` python
KeypadRow([
    Button("Share contact", request_contact=True),
    "Cancel"
])
```

------------------------------------------------------------------------

# Keypad

Represents a reply keyboard.

## Parameters

| Parameter name | Required/Optional | Description                                                       |
|:---------------|:------------------|:------------------------------------------------------------------|
| `rows`         | Required          | List of `KeypadRow` objects.                                      |
| `one_time`     | Optional          | Requests that the keyboard be hidden after use. Default: `False`. |
| `resize`       | Optional          | Requests automatic keyboard resizing. Default: `True`.            |

### Example

``` python
keyboard = Keypad(
    rows=[
        KeypadRow([
            Button("Location", request_location=True)
        ]),
        KeypadRow(["Cancel"])
    ],
    resize=True
)

await bot.send_message("Choose an option:", markup=keyboard)
```

------------------------------------------------------------------------

# CopyTextButton

Represents the copy-text option of an inline keyboard button.

## Parameters

| Parameter name | Required/Optional | Description        |
|:---------------|:------------------|:-------------------|
| `text`         | Required          | Text to be copied. |

------------------------------------------------------------------------

# InlineButton

Represents a button in an inline keyboard.

## Parameters

| Parameter name  | Required/Optional | Description                                                   |
|:----------------|:------------------|:--------------------------------------------------------------|
| `text`          | Required          | Button text.                                                  |
| `url`           | Optional          | URL opened when the button is pressed.                        |
| `callback_data` | Optional          | Data sent through a callback query.                           |
| `copy_text`     | Optional          | A `CopyTextButton` object or dictionary containing copy text. |
| `web_app`       | Optional          | Web app information.                                          |

### Example

``` python
InlineButton(
    "Open website",
    url="https://example.com"
)
```

------------------------------------------------------------------------

# InlineRow

Represents one row of inline keyboard buttons.

## Parameters

| Parameter name | Required/Optional | Description                     |
|:---------------|:------------------|:--------------------------------|
| `buttons`      | Required          | List of `InlineButton` objects. |

### Example

``` python
InlineRow([
    InlineButton("Open", url="https://example.com"),
    InlineButton("Choose", callback_data="choose")
])
```

------------------------------------------------------------------------

# InlineKeypad

Represents an inline keyboard.

## Parameters

| Parameter name | Required/Optional | Description                  |
|:---------------|:------------------|:-----------------------------|
| `rows`         | Required          | List of `InlineRow` objects. |

### Example

``` python
keyboard = InlineKeypad([
    InlineRow([
        InlineButton("Open", url="https://example.com")
    ]),
    InlineRow([
        InlineButton("Confirm", callback_data="confirm")
    ])
])

await bot.send_message("Select an option:", markup=keyboard)
```

------------------------------------------------------------------------

# LabeledPrice

Represents one price item in an invoice.

## Parameters

| Parameter name | Required/Optional | Description       |
|:---------------|:------------------|:------------------|
| `label`        | Required          | Price item label. |
| `amount`       | Required          | Price amount.     |

### Example

``` python
prices = [
    LabeledPrice("Product", 100000)
]

await bot.send_invoice(
    title="Product",
    description="Product description",
    payload="order_1",
    provider_token="PROVIDER_TOKEN",
    prices=prices
)
```

------------------------------------------------------------------------

# InputMediaPhoto

Represents a photo item used when sending a media group.

## Parameters

| Parameter name  | Required/Optional | Description                                                |
|:----------------|:------------------|:-----------------------------------------------------------|
| `media`         | Required          | Photo URL, file identifier, or local file path.            |
| `caption`       | Optional          | Photo caption.                                             |
| `is_local_file` | Optional          | Whether `media` represents a local file. Default: `False`. |

### Example

``` python
media = [
    InputMediaPhoto("photo1.jpg", is_local_file=True),
    InputMediaPhoto("https://example.com/photo.jpg")
]

await bot.send_media_group(media)
```

------------------------------------------------------------------------

# ChatFullInfo

Represents the detailed information returned for a chat.

## Attributes

| Attribute             | Description                                                          |
|:----------------------|:---------------------------------------------------------------------|
| `ok`                  | Whether the API request succeeded.                                   |
| `error_code`          | API error code, if available.                                        |
| `error_description`   | API error description, if available.                                 |
| `id`                  | Chat ID.                                                             |
| `type`                | Chat type.                                                           |
| `title`               | Chat title.                                                          |
| `username`            | Chat username.                                                       |
| `accent_color_id`     | Chat accent color identifier.                                        |
| `max_reaction_count`  | Maximum reaction count.                                              |
| `photo`               | Chat photo as a `ChatFullInfoPhoto` object.                          |
| `accepted_gift_types` | Accepted gift types as a `ChatFullInfoSelfAcceptedGiftTypes` object. |
| `description`         | Chat description.                                                    |
| `invite_link`         | Chat invite link.                                                    |
| `first_name`          | First name associated with a private chat.                           |
| `bio`                 | Chat bio.                                                            |
| `linked_chat_id`      | ID of the linked chat, if available.                                 |

------------------------------------------------------------------------

# ChatFullInfoPhoto

Represents the photo information of a chat.

## Attributes

| Attribute         | Description                         |
|:------------------|:------------------------------------|
| `small_id`        | Small photo file ID.                |
| `small_unique_id` | Small photo unique file identifier. |
| `big_id`          | Big photo file ID.                  |
| `big_unique_id`   | Big photo unique file identifier.   |

------------------------------------------------------------------------

# ChatFullInfoSelfAcceptedGiftTypes

Represents the gift types accepted by a chat.

## Attributes

| Attribute              | Description                                 |
|:-----------------------|:--------------------------------------------|
| `unlimited_gifts`      | Whether unlimited gifts are accepted.       |
| `limited_gifts`        | Whether limited gifts are accepted.         |
| `unique_gifts`         | Whether unique gifts are accepted.          |
| `premium_subscription` | Whether premium subscriptions are accepted. |

------------------------------------------------------------------------

# File

Represents the result of a file information request.

## Attributes

| Attribute           | Description                          |
|:--------------------|:-------------------------------------|
| `ok`                | Whether the API request succeeded.   |
| `error_code`        | API error code, if available.        |
| `error_description` | API error description, if available. |
| `id`                | File ID.                             |
| `unique_id`         | Unique file identifier.              |
| `size`              | File size in bytes.                  |
| `path`              | File path on Bale servers.           |

------------------------------------------------------------------------

# GetMeResponse

Represents the result of the `get_me()` method.

## Attributes

| Attribute           | Description                          |
|:--------------------|:-------------------------------------|
| `ok`                | Whether the API request succeeded.   |
| `error_code`        | API error code, if available.        |
| `error_description` | API error description, if available. |
| `id`                | Bot ID.                              |
| `is_bot`            | Whether the account is a bot.        |
| `first_name`        | Bot first name.                      |
| `last_name`         | Bot last name.                       |
| `full_name`         | Combined first and last name.        |
| `username`          | Bot username.                        |

------------------------------------------------------------------------

# MessageResponse

Represents the result of sending a message or invoice.

## Attributes

| Attribute           | Description                                 |
|:--------------------|:--------------------------------------------|
| `ok`                | Whether the API request succeeded.          |
| `error_code`        | API error code, if available.               |
| `error_description` | API error description, if available.        |
| `message_id`        | Sent message ID.                            |
| `author`            | Message sender as a `User` object.          |
| `date`              | Message date.                               |
| `chat`              | Destination chat as a `Chat` object.        |
| `text`              | Message text.                               |
| `forward_date`      | Forward date, if available.                 |
| `invoice`           | Invoice as an `Invoice` object, if present. |

------------------------------------------------------------------------

# ChatAdministrator

Represents an administrator in a chat.

## Attributes

| Attribute                | Description                                            |
|:-------------------------|:-------------------------------------------------------|
| `status`                 | Administrator status.                                  |
| `user`                   | Administrator as a `User` object.                      |
| `is_anonymous`           | Whether the administrator is anonymous.                |
| `can_be_edited`          | Whether the administrator’s permissions can be edited. |
| `can_manage_chat`        | Whether the administrator can manage the chat.         |
| `can_delete_messages`    | Whether the administrator can delete messages.         |
| `can_manage_video_chats` | Whether the administrator can manage video chats.      |
| `can_restrict_members`   | Whether the administrator can restrict members.        |
| `can_promote_members`    | Whether the administrator can promote members.         |
| `can_change_info`        | Whether the administrator can change chat information. |
| `can_invite_users`       | Whether the administrator can invite users.            |
| `can_pin_messages`       | Whether the administrator can pin messages.            |
| `can_manage_topics`      | Whether the administrator can manage topics.           |

------------------------------------------------------------------------

# ChatAdministratorsResponse

Represents the result of the `get_chat_administrators()` method.

The object supports indexing, iteration, and `len()`.

## Attributes

| Attribute           | Description                          |
|:--------------------|:-------------------------------------|
| `ok`                | Whether the API request succeeded.   |
| `error_code`        | API error code, if available.        |
| `error_description` | API error description, if available. |
| `administrators`    | List of `ChatAdministrator` objects. |

### Example

``` python
administrators = await bot.get_chat_administrators()

for admin in administrators:
    print(admin.user.username)
```

------------------------------------------------------------------------

# ChatMember

Represents the result of the `get_chat_member()` method.

## Attributes

| Attribute           | Description                          |
|:--------------------|:-------------------------------------|
| `ok`                | Whether the API request succeeded.   |
| `error_code`        | API error code, if available.        |
| `error_description` | API error description, if available. |
| `status`            | Member status.                       |
| `user`              | Member as a `User` object.           |
| `is_anonymous`      | Whether the member is anonymous.     |

------------------------------------------------------------------------

# EditedMessage

Represents the result of editing a message.

## Attributes

| Attribute           | Description                          |
|:--------------------|:-------------------------------------|
| `ok`                | Whether the API request succeeded.   |
| `error_code`        | API error code, if available.        |
| `error_description` | API error description, if available. |
| `message_id`        | Edited message ID.                   |
| `author`            | Message sender as a `User` object.   |
| `date`              | Original message date.               |
| `edit_date`         | Edit date.                           |
| `chat`              | Chat as a `Chat` object.             |
| `reply_markup`      | Message reply markup.                |

------------------------------------------------------------------------

# WebhookInfo

Represents information about the bot webhook.

## Attributes

| Attribute                | Description                           |
|:-------------------------|:--------------------------------------|
| `ok`                     | Whether the API request succeeded.    |
| `error_code`             | API error code, if available.         |
| `error_description`      | API error description, if available.  |
| `url`                    | Webhook URL.                          |
| `has_custom_certificate` | Whether a custom certificate is used. |
| `pending_update_count`   | Number of pending updates.            |

------------------------------------------------------------------------

# SendMediaResult

Represents the result of sending a media item.

## Attributes

| Attribute           | Description                                         |
|:--------------------|:----------------------------------------------------|
| `ok`                | Whether the API request succeeded.                  |
| `error_code`        | API error code, if available.                       |
| `error_description` | API error description, if available.                |
| `message_id`        | Sent message ID.                                    |
| `author`            | Message sender as a `User` object.                  |
| `date`              | Message date.                                       |
| `chat`              | Destination chat as a `Chat` object.                |
| `photo`             | Sent photo as a `Photo` object, if present.         |
| `document`          | Sent document as a `Document` object, if present.   |
| `audio`             | Sent audio as an `Audio` object, if present.        |
| `video`             | Sent video as a `Media` object, if present.         |
| `animation`         | Sent animation as a `Media` object, if present.     |
| `voice`             | Sent voice message as a `Voice` object, if present. |
| `media_group_id`    | Media group identifier, if available.               |

------------------------------------------------------------------------

# SendMediaGroupResult

Represents the result of sending a media group.

The object supports indexing, iteration, and `len()`.

## Attributes

| Attribute           | Description                          |
|:--------------------|:-------------------------------------|
| `ok`                | Whether the API request succeeded.   |
| `error_code`        | API error code, if available.        |
| `error_description` | API error description, if available. |
| `messages`          | List of `SendMediaResult` objects.   |

### Example

``` python
result = await bot.send_media_group(media)

for message in result:
    print(message.message_id)
```

------------------------------------------------------------------------

# ApiResponse

Represents a general API response.

This model is returned by methods that do not use a more specific
response model.

## Attributes

| Attribute           | Description                          |
|:--------------------|:-------------------------------------|
| `ok`                | Whether the API request succeeded.   |
| `error_code`        | API error code, if available.        |
| `error_description` | API error description, if available. |

------------------------------------------------------------------------

# Additional Notes

- Most response and update models expose their original Bale JSON fields
  through dynamic attribute access. This means some fields not listed
  above may also be available when they exist in the API response.
- Fields that depend on the type of update or API response may be
  `None`.
- `Photo`, `Entities`, `ChatAdministratorsResponse`, and
  `SendMediaGroupResult` support iteration and indexing.
- `Message` is an alias for `ReplyMessage`.
- Keyboard models provide `to_dict()` or `to_list()` methods to convert
  their data into the structure expected by the Bale API.
