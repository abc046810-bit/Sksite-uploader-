import os
import threading
import tempfile
import requests
from http.server import BaseHTTPRequestHandler, HTTPServer

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    MessageHandler,
    CommandHandler,
    filters,
    ContextTypes,
)

# ================= CONFIG =================
BOT_TOKEN = os.getenv("BOT_TOKEN")
PIXELDRAIN_API_KEY = os.getenv("PIXELDRAIN_API_KEY")
PORT = int(os.environ.get("PORT", 10000))

# ================= DUMMY WEB SERVER =================
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot Running")

def run_web():
    server = HTTPServer(("0.0.0.0", PORT), Handler)
    server.serve_forever()

threading.Thread(target=run_web, daemon=True).start()

# ================= START COMMAND =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "✅ Bot Working\n\n📤 Send Video (Max ~250MB)"
    )

# ================= VIDEO HANDLER =================
async def handle_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = await update.message.reply_text("📥 Downloading...")

    try:
        video = update.message.video

        # File size check (250MB)
        max_size = 250 * 1024 * 1024

        if video.file_size > max_size:
            await msg.edit_text("❌ File too big\n\nMax limit: 250MB")
            return

        tg_file = await video.get_file()

        # Temporary file
        temp_dir = tempfile.gettempdir()
        temp_path = os.path.join(temp_dir, f"{video.file_unique_id}.mp4")

        # Download from Telegram
        await tg_file.download_to_drive(temp_path)

        await msg.edit_text("☁ Uploading to Pixeldrain...")

        # Upload to Pixeldrain
        with open(temp_path, "rb") as f:
            response = requests.post(
                "https://pixeldrain.com/api/file",
                files={"file": f},
                auth=("", PIXELDRAIN_API_KEY),
                timeout=1800
            )

        data = response.json()

        # Delete temp file
        try:
            os.remove(temp_path)
        except:
            pass

        if "id" not in data:
            await msg.edit_text("❌ Upload failed")
            return

        link = f"https://pixeldrain.com/u/{data['id']}"

        await msg.edit_text(
            f"✅ Uploaded Successfully!\n\n🎬 {link}"
        )

    except Exception as e:
        await msg.edit_text(f"❌ Error:\n{e}")

# ================= MAIN =================
if not BOT_TOKEN:
    print("BOT_TOKEN missing")
    exit()

if not PIXELDRAIN_API_KEY:
    print("PIXELDRAIN_API_KEY missing")
    exit()

print("🚀 Bot Running...")

app = ApplicationBuilder().token(BOT_TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(MessageHandler(filters.VIDEO, handle_video))

app.run_polling(drop_pending_updates=True)
