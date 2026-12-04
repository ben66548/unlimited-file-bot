import os, json, uuid
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes

TOKEN = os.environ.get("BOT_TOKEN")
DB_FILE = "files.json"

def load_db():
    try:
        with open(DB_FILE) as f: return json.load(f)
    except: return {}

def save_db(db):
    with open(DB_FILE, "w") as f: json.dump(db, f)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Send me any file and I will give you a code to download it anytime.\n\nTo get a file, send /get CODE")

async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    file = msg.document or msg.video or msg.audio or msg.photo[-1] if msg.photo else None
    if not file:
        await msg.reply_text("Send a file please")
        return
    code = str(uuid.uuid4())[:8]
    db = load_db()
    db[code] = file.file_id
    save_db(db)
    await msg.reply_text(f"Saved! ✅\nYour code: `{code}`\nGet it anytime with: /get {code}", parse_mode="Markdown")

async def get_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Usage: /get CODE")
        return
    code = context.args[0]
    db = load_db()
    file_id = db.get(code)
    if not file_id:
        await update.message.reply_text("Code not found ❌")
        return
    await update.message.reply_document(file_id)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("get", get_file))
app.add_handler(MessageHandler(filters.Document.ALL | filters.Video.ALL | filters.Audio.ALL | filters.Photo.ALL, handle_file))
app.run_polling()
