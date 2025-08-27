import logging
import json
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, ContextTypes, filters

# --- KONFIGURASI ---
# Ganti dengan token bot Anda langsung di sini untuk tes ini
TOKEN = "7971078279:AAF8qekFrkYw_MVRKrIaEQOnFjjptFEAx0A" 

# --- LOGGING ---
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- FUNGSI UTAMA UNTUK TES ---
async def check_status_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Fungsi ini hanya akan mengecek dan mencetak status pengirim pesan."""
    if not update.message or not update.effective_user or not update.effective_chat:
        return
        
    user = update.effective_user
    chat = update.effective_chat

    print("\n\n===== PESAN BARU TERDETEKSI =====")
    print(f"Pengirim: {user.full_name} (ID: {user.id})")
    print(f"Chat: {chat.title} (ID: {chat.id})")

    try:
        member = await context.bot.get_chat_member(chat_id=chat.id, user_id=user.id)
        
        # Ini adalah output yang paling penting
        print(f"-> STATUS ANDA YANG TERBACA OLEH BOT: '{member.status}'")
        
        # Kirim balasan ke grup untuk konfirmasi
        await update.message.reply_text(f"Status terdeteksi untuk {user.full_name}: {member.status}")

    except Exception as e:
        print(f"-> GAGAL MENDAPATKAN STATUS: {e}")
        await update.message.reply_text(f"Gagal mendapatkan status Anda. Error: {e}")
        
    print("=================================\n\n")

# --- FUNGSI MAIN ---
def main():
    app = ApplicationBuilder().token(TOKEN).build()

    # Bot hanya akan merespons semua pesan teks
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, check_status_handler))

    logger.info("Bot debug sedang berjalan... Kirim pesan apapun ke grup untuk tes.")
    app.run_polling()

if __name__ == "__main__":
    main()
