Perfecto — ahora lo llevamos a nivel más **profesional**:
tu bot no solo recibe el `.zip`, sino que lo **descomprime**, **detecta carpetas con imágenes** y responde con un **resumen estructurado** ✅

---

# 🧠 Flujo completo (PRO)

1. Usuario → `/upload`
2. Bot → “Envíame el .zip”
3. Usuario → sube `.zip`
4. Bot:

   * Guarda archivo
   * Lo descomprime
   * Busca carpetas
   * Detecta imágenes
   * Responde con:

     * ✅ recibido
     * 📁 nombres de carpetas
     * 🖼 cantidad de imágenes por carpeta

---

# 🤖 Código completo (PRO)

```python
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters, ContextTypes
import os
import zipfile

UPLOAD_FOLDER = "uploads"
EXTRACT_FOLDER = "extracted"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(EXTRACT_FOLDER, exist_ok=True)

user_waiting_for_file = {}

# 📌 /start
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Hola 👋 usa /upload para subir un archivo .zip con imágenes")

# 📌 /upload
async def upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_waiting_for_file[update.effective_user.id] = True
    await update.message.reply_text("📤 Envíame el archivo .zip")

# 📌 Procesar ZIP
def process_zip(zip_path, extract_to):
    folder_summary = {}

    with zipfile.ZipFile(zip_path, 'r') as zip_ref:
        zip_ref.extractall(extract_to)

    for root, dirs, files in os.walk(extract_to):
        folder_name = os.path.basename(root)

        image_count = 0
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg')):
                image_count += 1

        if image_count > 0:
            folder_summary[folder_name] = image_count

    return folder_summary

# 📌 Manejo de documentos
async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id

    if not user_waiting_for_file.get(user_id):
        await update.message.reply_text("Usa /upload primero")
        return

    document = update.message.document

    # Validar ZIP
    if not document.file_name.endswith(".zip"):
        await update.message.reply_text("❌ Solo archivos .zip")
        return

    # Guardar archivo
    file = await document.get_file()
    zip_path = os.path.join(UPLOAD_FOLDER, document.file_name)
    await file.download_to_drive(zip_path)

    # Carpeta única para extracción
    extract_path = os.path.join(EXTRACT_FOLDER, str(user_id))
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
        await update.message.reply_text(f"❌ Error procesando ZIP: {str(e)}")

    user_waiting_for_file[user_id] = False

# 🚀 Inicializar bot
app = ApplicationBuilder().token("TU_TOKEN_AQUI").build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("upload", upload))
app.add_handler(MessageHandler(filters.Document.ALL, handle_document))

app.run_polling()
```

---

# 📦 Ejemplo de respuesta del bot

```
✅ Archivo recibido y procesado

📁 Carpetas encontradas:
• gatos → 15 imágenes
• perros → 22 imágenes
• autos → 8 imágenes
```

---

# 🔥 Nivel MÁS PRO (mejoras reales)

Si quieres hacerlo aún más serio:

### 🔐 Seguridad

* Limitar tamaño del ZIP
* Evitar ZIP maliciosos (Zip Slip)

### 🧹 Limpieza automática

```python
import shutil
shutil.rmtree(extract_path)
```

### 📊 Validaciones

* Verificar que TODAS las carpetas tengan imágenes
* Rechazar ZIP vacío

### 🧠 Integración ML (tu caso)

* Cada carpeta = clase
* Entrenar modelo automáticamente

---

# 🚀 Si quieres subir de nivel (te lo hago)

Puedo ayudarte a convertir esto en:

✅ API con **FastAPI + Docker**
✅ Flujo automático con **n8n + Telegram**
✅ Entrenamiento ML directo desde el ZIP
✅ Subida a la nube (Drive / AWS)

Solo dime:
👉 “hazlo nivel producción” y te lo armo completo 🔥
