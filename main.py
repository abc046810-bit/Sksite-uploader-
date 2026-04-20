import requests
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

BOT_TOKEN = os.getenv("BOT_TOKEN")
PIXELDRAIN_API_KEY = os.getenv("PIXELDRAIN_API_KEY")

async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_text("Downloading...")

    try:
        file = await update.message.video.get_file()
        path = await file.download_to_drive()

        await msg.edit_text("Uploading...")

        with open(path, 'rb') as f:
            response = requests.post(
                "https://pixeldrain.com/api/file",
                files={"file": f},
                auth=("", PIXELDRAIN_API_KEY)
            )

        data = response.json()

        if "id" not in data:
            await msg.edit_text("Upload failed")
            return

        file_id = data["id"]
        link = f"https://pixeldrain.com/u/{file_id}"

        await msg.edit_text(f"Done:\n{link}")

    except Exception as e:
        await msg.edit_text(f"Error: {e}")

app = ApplicationBuilder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.VIDEO, handle_video))

app.run_polling()
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import os

PORT = int(os.environ.get("PORT", 10000))

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot Running")

def run_web():
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    server.serve_forever()

threading.Thread(target=run_web).start()
