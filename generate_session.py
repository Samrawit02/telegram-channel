
from telethon.sync import TelegramClient
from telethon.sessions import StringSession

api_id = int(input("Telegram API ID: "))
api_hash = input("Telegram API Hash: ")

with TelegramClient(
    StringSession(),
    api_id,
    api_hash
) as client:

    print("\nYour Telegram session string:\n")
    print(client.session.save())
