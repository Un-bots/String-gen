import os
import config
import time
import logging
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pyrogram import Client, idle
import asyncio
from pyrogram import filters
from pyrogram.handlers import MessageHandler
from pyrogram.errors import ApiIdInvalid, ApiIdPublishedFlood, AccessTokenInvalid

logging.basicConfig(
    level=logging.WARNING, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)



class _Health(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")

    do_HEAD = do_GET

    def log_message(self, *args):
        pass


def _keep_alive():
    port = int(os.environ.get("PORT", "10000"))
    HTTPServer(("0.0.0.0", port), _Health).serve_forever()


# ---- built-in replacement for pyromod's Client.ask ----
_waiters = {}


async def _ask(self, chat_id, text, filters=None, timeout=None, **kwargs):
    await self.send_message(chat_id, text, **kwargs)
    fut = asyncio.get_running_loop().create_future()
    _waiters[chat_id] = (fut, filters)
    try:
        return await asyncio.wait_for(fut, timeout)
    finally:
        _waiters.pop(chat_id, None)


async def _catch_reply(client, message):
    waiter = _waiters.get(message.chat.id)
    if not waiter:
        return
    fut, flt = waiter
    if fut.done():
        return
    if flt is None or await flt(client, message):
        fut.set_result(message)
        message.stop_propagation()


Client.ask = _ask
# --------------------------------------------------------

StartTime = time.time()
app = Client(
    "Anonymous",
    api_id=config.API_ID,
    api_hash=config.API_HASH,
    bot_token=config.BOT_TOKEN,
    in_memory=True,
    plugins=dict(root="StringGenBot"),
)


if __name__ == "__main__":
    app.add_handler(MessageHandler(_catch_reply, filters.private), group=-1)
    threading.Thread(target=_keep_alive, daemon=True).start()
    print("𝐒𝐭𝐚𝐫𝐭𝐢𝐧𝐠 𝐘𝐨𝐮𝐫 𝐒𝐭𝐫𝐢𝐧𝐠 𝐁𝐨𝐭...")
    try:
        app.start()
    except (ApiIdInvalid, ApiIdPublishedFlood):
        raise Exception("Your API_ID/API_HASH is not valid.")
    except AccessTokenInvalid:
        raise Exception("Your BOT_TOKEN is not valid.")
    uname = app.get_me().username
    print(f"@{uname} 𝐒𝐓𝐀𝐑𝐓𝐄𝐃 𝐒𝐔𝐂𝐄𝐒𝐒𝐅𝐔𝐋𝐋𝐘. hehehehehehe 𝐌𝐀𝐃𝐄 𝐁𝐘 @un-bots")
    idle()
    app.stop()
    print("𝗕𝗢𝗧 𝗦𝗧𝗢𝗣𝗣𝗘𝗗!")
