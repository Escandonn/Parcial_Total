from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import os
import zipfile
import shutil
from dotenv import load_dotenv

# 🔐 Cargar variables de entorno
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")

# 📁 Carpetas
UPLOAD_FOLDER = "uploads"
EXTRACT_FOLDER = "extracted"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(EXTRACT_FOLDER, exist_ok=True)

# 🧠 Estado de usuarios
user_waiting_for_file = {}

# 📌 /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Hola 👋\n\nUsa /upload para subir un archivo .zip con imágenes"
    )

# 📌 /upload
async def upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_waiting_for_file[update.effective_user.id] = True
    await update.message.reply_text("📤 Envíame el archivo .zip")

# 🔍 Procesar ZIP
def process_zip(zip_path, extract_to):
    folder_summary = {}

    # Seguridad anti Zip Slip
    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        for member in zip_ref.namelist():
            member_path = os.path.join(extract_to, member)
            if not os.path.abspath(member_path).startswith(os.path.abspath(extract_to)):
                raise ValueError(f"Ruta insegura en ZIP: {member}")

        zip_ref.extractall(extract_to)

    # Contar imágenes por carpeta
    for root, dirs, files in os.walk(extract_to):
        folder_name = os.path.basename(root)

        image_count = sum(
            1 for file in files
            if file.lower().endswith(('.png', '.jpg', '.jpeg'))
        )

        if image_count > 0:
            folder_summary[folder_name] = image_count

    return folder_summary

# 📌 Manejo de documentos
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    print("Usuario:", user_id)
    print("Esperando archivo:", user_waiting_for_file.get(user_id))

    if not user_waiting_for_file.get(user_id):
        await update.message.reply_text("⚠️ Usa /upload primero")
        return

    document = update.message.document

    print("Archivo recibido:", document.file_name)

    # Validar ZIP
    if not document.file_name.endswith(".zip"):
        await update.message.reply_text("❌ Solo archivos .zip")
        return

    # Limitar tamaño (50MB)
    if document.file_size > 50 * 1024 * 1024:
        await update.message.reply_text("❌ Archivo demasiado grande (máx 50MB)")
        return

    # Guardar archivo
    file = await document.get_file()
    zip_path = os.path.join(UPLOAD_FOLDER, document.file_name)
    await file.download_to_drive(zip_path)

    # Carpeta única por usuario
    extract_path = os.path.join(EXTRACT_FOLDER, str(user_id))

    # Limpiar antes de usar
    if os.path.exists(extract_path):
        shutil.rmtree(extract_path)

    os.makedirs(extract_path, exist_ok=True)

    # Procesar ZIP
    try:
        summary = process_zip(zip_path, extract_path)

        if not summary:
            await update.message.reply_text("⚠️ No se encontraron imágenes en el ZIP")
        else:
            response = "✅ Archivo recibido y procesado\n\n📁 Carpetas encontradas:\n"

            for folder, count in summary.items():
                response += f"• {folder} → {count} imágenes\n"

            await update.message.reply_text(response)

    except Exception as e:
        await update.message.reply_text(f"❌ Error procesando ZIP:\n{str(e)}")

    # Reset estado
    user_waiting_for_file[user_id] = False

    # Limpiar archivos
    if os.path.exists(extract_path):
        shutil.rmtree(extract_path)

    if os.path.exists(zip_path):
        os.remove(zip_path)

# 🚀 Ejecutar bot
def run_bot():
    app = ApplicationBuilder().token(TOKEN).build()

    # ✅ Comandos primero
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("upload", upload))

    # ✅ Archivos
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))

    # ✅ Texto normal (debug)
    app.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        lambda update, context: update.message.reply_text("⚠️ Usa /upload para comenzar")
    ))

    print("🤖 Bot corriendo...")
    app.run_polling()
# ▶️ MAIN
if __name__ == "__main__":
    run_bot()