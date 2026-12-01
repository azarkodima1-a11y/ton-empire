# TON EMPIRE — demo starter

Telegram bot starter built with aiogram 3 and SQLite.

## Included
- `/start` menu
- virtual demo credits and profile
- three demo cases (Bronze, Gold, Diamond)
- admin command `/credit USER_ID AMOUNT`
- admin gets 100 demo credits on first registration

## Important safety notes
- Credits are virtual test points only; they have no TON or cash value.
- Deposits, withdrawals, wallet connection, and real-money betting are not implemented.
- Never put a Telegram bot token in source code or send it in chat. Add it only as a secret variable on your hosting provider.
- Never share a seed phrase or private key.

## Run locally
1. Install Python 3.11+
2. `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set `BOT_TOKEN`
4. `python bot.py`

## Hosting
Create a worker service from this repository and set `BOT_TOKEN`, `ADMIN_IDS`, and `ADMIN_START_CREDITS` as environment secrets/variables. For persistent SQLite storage, attach a persistent volume and point `DB_PATH` to it. PostgreSQL is recommended before production.

This is a prototype, not a production-ready gambling or payment system.
