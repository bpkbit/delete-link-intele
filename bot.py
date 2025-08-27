import logging
import json
import re
import os
from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

# ================= KONFIGURASI =================
try:
    with open("config.json", "r") as f:
        CONFIG = json.load(f)
except FileNotFoundError:
    print("ERROR: File 'config.json' tidak ditemukan. Pastikan file tersebut ada.")
    CONFIG = {}

#TOKEN = CONFIG.get("TOKEN")
TOKEN = os.environ.get("7971078279:AAF8qekFrkYw_MVRKrIaEQOnFjjptFEAx0A")
STATUS_FILE = "bot_status.json"


STATUS_FILE = "bot_status.json"

if not TOKEN:
    raise ValueError("TOKEN tidak ditemukan di config.json. Skrip dihentikan.")

URL_REGEX = re.compile(r"(https?://\S+)", re.IGNORECASE)

# ================= LOGGING =================
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- Fungsi untuk memuat dan menyimpan status bot ---
def load_status():
    try:
        with open(STATUS_FILE, "r") as f:
            status_data = json.load(f)
            return {int(k): v for k, v in status_data.items()}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_status(status_dict):
    with open(STATUS_FILE, "w") as f:
        json.dump(status_dict, f, indent=4)

chat_is_active = load_status()

# ================= FUNGSI CEK ADMIN / CREATOR =================
async def is_user_admin(chat: 'Chat', user_id: int, context: ContextTypes.DEFAULT_TYPE) -> bool:
    if chat.type == 'private':
        return True
    try:
        member = await context.bot.get_chat_member(chat_id=chat.id, user_id=user_id)
        return member.status in ('creator', 'administrator')
    except Exception as e:
        logger.error(f"Gagal mengecek status member di chat {chat.id}: {e}")
        return False

# ================= HANDLER PERINTAH =================
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Mengirim pesan panduan lengkap saat perintah /start dijalankan."""
    await update.message.reply_text(
        "👋 **Halo! Saya Bot Anti-Link.**\n\n"
        "Tujuan saya adalah menjaga grup agar tetap bersih dari link yang dikirim oleh anggota biasa.\n\n"
        "**PENTING: Semua perintah harus dijalankan di dalam grup, bukan di sini (chat pribadi).**\n\n"
        "--- **PANDUAN PENGATURAN** ---\n\n"
        "Agar saya bisa bekerja, **Admin Grup** harus melakukan langkah-langkah berikut:\n\n"
        "1.  **Tambahkan Saya ke Grup Anda**\n"
        "    • Buka profil saya ini, lalu ketuk tombol **'Tambahkan ke Grup'** dan pilih grup yang Anda inginkan.\n\n"
        "2.  **Jadikan Saya Admin Grup**\n"
        "    • Setelah saya ditambahkan, buka Profil Grup -> Kelola Grup (Edit).\n"
        "    • Pilih 'Administrator' -> 'Tambah Administrator'.\n"
        "    • Cari nama saya dan pilih saya.\n\n"
        "3.  **Aktifkan Izin 'Delete Messages'**\n"
        "    • Saat menjadikan saya admin, pastikan tombol di sebelah **'Delete Messages' (Hapus Pesan)** dalam posisi **ON (Aktif)**.\n\n"
        "--- **PERINTAH BOT DI GRUP** ---\n\n"
        "Gunakan perintah berikut **di dalam obrolan grup**:\n\n"
        "• `/aktif` - Untuk mengaktifkan penghapusan link.\n"
        "• `/nonaktif` - Untuk menonaktifkan penghapusan link.\n\n"
        "by:©anas",
        parse_mode='Markdown'
    )

async def activate_bot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Perintah /aktif untuk mengaktifkan bot."""
    user = update.effective_user
    chat = update.effective_chat
    if chat.type == 'private':
        await update.message.reply_text("❌ Perintah ini harus digunakan di dalam grup.")
        return
    if await is_user_admin(chat, user.id, context):
        chat_is_active[chat.id] = True
        save_status(chat_is_active)
        await update.message.reply_text("✅ **Bot Aktif.**\nSaya akan mulai menghapus link dari non-admin.")
    else:
        await update.message.reply_text("❌ Perintah ini hanya untuk admin dan pemilik grup.")

async def deactivate_bot(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Perintah /nonaktif untuk menonaktifkan bot."""
    user = update.effective_user
    chat = update.effective_chat
    if chat.type == 'private':
        await update.message.reply_text("❌ Perintah ini harus digunakan di dalam grup.")
        return
    if await is_user_admin(chat, user.id, context):
        chat_is_active[chat.id] = False
        save_status(chat_is_active)
        await update.message.reply_text("☑️ **Bot Nonaktif.**\nSaya akan berhenti menghapus pesan.")
    else:
        await update.message.reply_text("❌ Perintah ini hanya untuk admin dan pemilik grup.")

# ================= HANDLER PESAN UTAMA & MENTION =================
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menangani pesan biasa untuk menghapus link."""
    chat = update.effective_chat
    if not chat_is_active.get(chat.id, False):
        return
    if not update.message or not update.message.from_user:
        return
    user = update.message.from_user
    text = update.message.text or update.message.caption or ""
    has_link = bool(URL_REGEX.search(text)) or any(e.type in ['url', 'text_link'] for e in (update.message.entities or []))
    if has_link and not await is_user_admin(chat, user.id, context):
        try:
            await update.message.delete()
            logger.info(f"Pesan link dari non-admin {user.id} berhasil dihapus.")
        except Exception as e:
            logger.warning(f"Gagal menghapus pesan: {e}")

async def handle_mention(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menangani saat bot di-mention untuk memberikan info perintah."""
    if not update.message or not update.message.entities:
        return
    
    bot_username = f"@{context.bot.username}"
    mentioned = False
    for entity in update.message.entities:
        if entity.type == 'mention':
            mention_text = update.message.text[entity.offset:entity.offset+entity.length]
            if mention_text == bot_username:
                mentioned = True
                break
    
    if mentioned:
        await update.message.reply_text(
            "👋 Halo! Saya bot anti-link.\n\n"
            "**Perintah (Hanya untuk Admin):**\n"
            "• `/aktif` - Mengaktifkan penghapusan link.\n"
            "• `/nonaktif` - Menonaktifkan penghapusan link.\n\n"
            "by:©anas",
            parse_mode='Markdown'
        )

# ================= FUNGSI MAIN =================
def main():
    app = ApplicationBuilder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("aktif", activate_bot))
    app.add_handler(CommandHandler("nonaktif", deactivate_bot))
    
    app.add_handler(MessageHandler(filters.Entity("mention"), handle_mention))
    
    app.add_handler(MessageHandler(filters.ALL & ~filters.COMMAND, handle_message))
    
    logger.info("Bot mulai berjalan...")
    app.run_polling()

if __name__ == "__main__":
    main()
