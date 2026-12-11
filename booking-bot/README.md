# Booking bot (Telegram, aiogram 3)

Accepts appointments 24/7: service choice, date/time, contact, then sends a ready request to the owner. Answers FAQ buttons (prices, address, cancellation).

```
pip install -r requirements.txt
set BOT_TOKEN=<token from @BotFather>
set OWNER_ID=<owner's Telegram id>
py bot.py
```

Business data (name, services, prices, FAQ) lives in the `CONFIG` block at the top of `bot.py`; adapting to a new client takes minutes.
