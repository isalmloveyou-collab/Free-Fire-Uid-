FREE FIRE RECOVERY ASSISTANT BOT
=================================

Included files:
- main.py
- requirements.txt
- Procfile
- railway.toml

WHAT THIS BOT DOES
------------------
This is a support-request assistant. It collects:
1. Free Fire Player UID
2. Account region
3. A short description of the access/recovery issue

It forwards the request to the Telegram admin configured in ADMIN_ID.

IMPORTANT
---------
This bot does NOT recover accounts automatically and cannot access Garena systems.
A UID alone is not enough to restore an account. The account owner must use
Garena's official support process.

Never ask users for or collect:
- Passwords
- OTPs or verification codes
- Facebook/Google login codes
- Recovery codes

OFFICIAL GARENA SUPPORT
-----------------------
https://ffsupport.garena.com/hc/en-us

SETUP
-----
1. Open @BotFather in Telegram.
2. Send /newbot and follow the instructions.
3. Copy the bot token.
4. Find your numeric Telegram user ID. This will be the admin ID.
5. Upload all files in this ZIP to a new Railway project.
6. In Railway -> Variables, add:
   BOT_TOKEN = your BotFather token
   ADMIN_ID = your numeric Telegram user ID
7. Deploy. The service should start with: python main.py
8. Open your bot and send /start.
9. To test admin forwarding, submit a sample request from another Telegram account.

SECURITY
--------
Do not share your BOT_TOKEN. If it is exposed, revoke it with @BotFather and create
a new one. Do not put secrets directly into main.py.
