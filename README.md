# Telegram Delete-Links Bot


1. Copy `config.example.json` -> `config.json` dan isi `TOKEN` dan `ADMINS` jika perlu.
2. (Opsional) isi `whitelist.json` dengan user_id yang dikecualikan.
3. `pip install -r requirements.txt`
4. Jalankan: `BOT_TOKEN=xxxxx python bot.py` atau sesuaikan `config.json`.
5. Tambahkan bot ke group, jadikan admin dengan permission `Delete messages`.
6. Cek log / debugging di console.


Perintah admin: `/whitelist_add <user_id>`, `/whitelist_remove <user_id>`, `/ping`.
