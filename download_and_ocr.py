#!/usr/bin/env python3
"""
Script per scaricare immagini da Google Drive, ordinarle e creare un PDF
Con sincronizzazione intelligente e invio email
"""

import os
import sys
import re
import json
import hashlib
import base64
from pathlib import Path
from PIL import Image
import fitz  # PyMuPDF
import requests
from datetime import datetime

try:
    from google.colab import auth
    from googleapiclient.discovery import build
    from googleapiclient.http import MediaIoBaseDownload
    import io
except ImportError:
    # Se non siamo su Colab, usiamo il metodo alternativo
    auth = None
    build = None
    MediaIoBaseDownload = None

# Configurazione
DRIVE_FOLDER_ID = "1JYNSZL8J0e6WUbShUYhnzvvc2d0MCFnl"
DOWNLOAD_DIR = Path("./immagini_scaricate")
OUTPUT_PDF = Path("./innario_completo.pdf")
METADATA_FILE = Path("./.drive_metadata.json")

# Email - Usa Resend - gratuito, moderno, affidabile
# API_KEY gratuita: https://resend.com/ (100 email/giorno)
RESEND_API_KEY = "re_cwTS2sgX_9KsfafQajAfnSmifZYTpxSRi"  # Chiave API Resend
EMAIL_ADDRESS = "joseph_catchpole.622066@unifg.it"  # Email di testing Resend


def load_metadata():
    """Carica i metadati dei file scaricati"""
    if METADATA_FILE.exists():
        try:
            with open(METADATA_FILE, "r") as f:
                return json.load(f)
        except:
            return {}
    return {}


def save_metadata(metadata):
    """Salva i metadati dei file"""
    with open(METADATA_FILE, "w") as f:
        json.dump(metadata, f, indent=2)


def get_file_checksum(filepath):
    """Calcola il checksum MD5 di un file"""
    md5 = hashlib.md5()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            md5.update(chunk)
    return md5.hexdigest()


def extract_number(filename):
    """Estrae il numero dal nome del file per ordinamento"""
    match = re.search(r"\d+", filename)
    return int(match.group()) if match else 0


def get_files_from_drive_folder(folder_id):
    """Ottiene lista file dalla cartella Drive via scraping JSON"""
    print("   🔍 Ricerca file nella cartella Drive...")

    try:
        # Prova con pydrive2 se disponibile
        try:
            from pydrive.auth import GoogleAuth
            from pydrive.drive import GoogleDrive

            gauth = GoogleAuth()
            gauth.LocalWebserverAuth()
            drive = GoogleDrive(gauth)

            file_list = drive.ListFile(
                {"q": f"'{folder_id}' in parents and trashed=false"}
            ).GetList()
            result = []
            for file in file_list:
                if "image" in file["mimeType"]:
                    result.append((file["id"], file["title"]))

            print(f"   ✅ Trovati {len(result)} file immagine via PyDrive")
            return result
        except:
            pass

        # Fallback: usare pagine multiple di requests
        print("   📥 Scraping pagine della cartella...")
        folder_url = f"https://drive.google.com/drive/folders/{folder_id}"

        all_ids = set()
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }

        # Prova a fare multiple richieste
        for attempt in range(3):
            try:
                response = requests.get(folder_url, headers=headers, timeout=10)
                html = response.text

                # Estrai tutti gli ID file (33 caratteri alphanumerici con - e _)
                import re as regex

                pattern = r'"([a-zA-Z0-9\-_]{33})"'
                ids = regex.findall(pattern, html)
                all_ids.update(ids)

                print(f"   📄 Tentativo {attempt+1}: trovati {len(ids)} ID")

                if len(all_ids) > 50:
                    break

            except Exception as e:
                print(f"   ⚠️  Tentativo {attempt+1} fallito: {str(e)[:50]}")

        # Rimuovi l'ID della cartella
        if folder_id in all_ids:
            all_ids.discard(folder_id)

        file_ids = list(all_ids)
        print(f"   ✅ Trovati {len(file_ids)} file ID totali")

        # Ritorna come coppie (id, id)
        return [(fid, fid) for fid in file_ids]

    except Exception as e:
        print(f"   ⚠️  Errore ricerca file: {str(e)[:100]}")
        return []


def download_from_drive(folder_id):
    """Scarica immagini da Drive - download diretto senza gdown"""
    print(f"📥 Scaricamento immagini da Drive...")
    DOWNLOAD_DIR.mkdir(exist_ok=True)

    metadata = load_metadata()
    image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".tiff"}

    # Prendi lista file
    file_list = get_files_from_drive_folder(folder_id)

    if not file_list:
        print("   ❌ Non riesco a trovare i file")
        return False

    print(f"   📊 Trovati {len(file_list)} file, inizio download...")

    downloaded = 0
    skipped = 0

    for idx, (file_id, filename) in enumerate(file_list, 1):
        try:
            # Skip file non immagine
            if not filename or Path(filename).suffix.lower() not in image_extensions:
                continue

            # Crea path sicuro
            safe_name = "".join(c for c in filename if c.isalnum() or c in ".-_ ")
            filepath = DOWNLOAD_DIR / safe_name

            # Controlla se esiste già
            if safe_name in metadata and filepath.exists():
                current_checksum = get_file_checksum(filepath)
                if current_checksum == metadata[safe_name].get("checksum"):
                    print(f"   ⏭️  [{idx}/{len(file_list)}] Già scaricato: {safe_name}")
                    skipped += 1
                    continue

            print(f"   ⬇️  [{idx}/{len(file_list)}] Scaricamento: {safe_name}")

            # Download via Google Drive direct link
            url = f"https://drive.google.com/uc?export=download&id={file_id}"

            session = requests.Session()
            response = session.get(url, timeout=30, allow_redirects=True, stream=True)
            response.raise_for_status()

            # Salva file
            with open(filepath, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)

            # Salva metadati
            checksum = get_file_checksum(filepath)
            metadata[safe_name] = {
                "checksum": checksum,
                "size": filepath.stat().st_size,
                "downloaded": datetime.now().isoformat(),
            }
            downloaded += 1

        except Exception as e:
            print(f"      ⚠️  Errore {file_id}: {str(e)[:50]}")
            continue

    save_metadata(metadata)

    if downloaded > 0 or skipped > 0:
        print(f"✅ {downloaded} nuove immagini, {skipped} già presenti")
        return True
    else:
        print("   ❌ Nessuna immagine scaricata")
        return False


def compress_pdf(pdf_path, quality=2):
    """Comprime un PDF ridimensionando le immagini a ultra bassa risoluzione"""
    print(f"   📦 Compressione PDF in corso...")

    try:
        doc = fitz.open(pdf_path)
        output_path = pdf_path.parent / f"{pdf_path.stem}_compressed.pdf"

        # Crea un nuovo PDF con immagini ridimensionate
        new_doc = fitz.open()

        for page_num in range(len(doc)):
            page = doc[page_num]

            # Ridimensiona la pagina al 25% della risoluzione originale (4x più piccolo)
            zoom = 0.25
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat, alpha=False)

            # Crea una nuova pagina con l'immagine ridimensionata
            new_page = new_doc.new_page(width=pix.width, height=pix.height)
            new_page.insert_image(fitz.Rect(0, 0, pix.width, pix.height), pixmap=pix)

        doc.close()

        # Salva il PDF compresso con massima compressione
        new_doc.save(output_path, deflate=True, garbage=4)
        new_doc.close()

        # Calcola il risparmio
        original_size = pdf_path.stat().st_size / (1024 * 1024)  # MB
        compressed_size = output_path.stat().st_size / (1024 * 1024)  # MB
        ratio = (1 - compressed_size / original_size) * 100

        print(
            f"   ✅ Compressione completata: {original_size:.1f}MB → {compressed_size:.1f}MB (-{ratio:.0f}%)"
        )

        # Sostituisci il file originale
        pdf_path.unlink()
        output_path.rename(pdf_path)

        return True
    except Exception as e:
        print(f"   ⚠️  Errore compressione: {e}")
        return False


def send_email_with_pdf(email_to, pdf_path):
    """Invia il PDF via email usando Resend API con allegato"""
    print(f"\n📧 Invio email a {email_to}...")

    if not RESEND_API_KEY:
        print("   ⚠️  Variabile RESEND_API_KEY non configurata")
        print("   📌 Per inviare email gratis senza credenziali personali:")
        print("      1. Iscritti gratuitamente su: https://resend.com/")
        print("      2. Genera una chiave API in: API Keys")
        print("      3. Imposta la variabile: export RESEND_API_KEY='re_abc123...'")
        print("   📝 Resend offre 100 email/giorno gratis, affidabile al 100%!")
        return False

    if not pdf_path.exists():
        print(f"   ❌ File PDF non trovato: {pdf_path}")
        return False

    # Comprimi il PDF prima di inviare
    compress_pdf(pdf_path)

    try:
        # Leggi il file PDF in base64
        with open(pdf_path, "rb") as f:
            pdf_base64 = base64.b64encode(f.read()).decode("utf-8")

        file_size_mb = pdf_path.stat().st_size / (1024 * 1024)

        # Conta le immagini
        jpg_count = len(list(DOWNLOAD_DIR.glob("*.[jJ][pP][gG]")))
        png_count = len(list(DOWNLOAD_DIR.glob("*.[pP][nN][gG]")))
        tiff_count = len(list(DOWNLOAD_DIR.glob("*.[tT][iI][fF][fF]")))
        total_images = jpg_count + png_count + tiff_count

        # Corpo dell'email con link al PDF
        html_body = f"""
<html>
  <body>
    <h2>📖 Innario Completo</h2>
    <p>Ciao,</p>
    <p>L'innario è pronto! Vedi allegato il PDF completo.</p>
    <hr>
    <ul>
      <li><strong>File:</strong> {pdf_path.name}</li>
      <li><strong>Dimensione:</strong> {file_size_mb:.1f}MB</li>
      <li><strong>Data:</strong> {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</li>
      <li><strong>Immagini totali:</strong> {total_images}</li>
    </ul>
    <hr>
    <p><em>Generato automaticamente dallo script innario.</em></p>
  </body>
</html>
"""

        # Prepara la richiesta per Resend
        headers = {
            "Authorization": f"Bearer {RESEND_API_KEY}",
            "Content-Type": "application/json",
        }

        payload = {
            "from": "Innario Script <onboarding@resend.dev>",
            "to": email_to,
            "subject": f"📖 Innario PDF - {datetime.now().strftime('%d/%m/%Y %H:%M')}",
            "html": html_body,
            "attachments": [{"filename": pdf_path.name, "content": pdf_base64}],
        }

        # Invia via API Resend
        print("   🔐 Invio tramite Resend API...")
        response = requests.post(
            "https://api.resend.com/emails", json=payload, headers=headers, timeout=30
        )

        if response.status_code == 200:
            print(f"✅ Email inviata a {email_to}")
            return True
        else:
            print(
                f"   ❌ Errore Resend (status {response.status_code}): {response.text}"
            )
            return False

    except Exception as e:
        print(f"   ❌ Errore invio email: {e}")
        return False


def get_sorted_images():
    """Recupera e ordina le immagini"""
    image_extensions = {".jpg", ".jpeg", ".png", ".bmp", ".tiff"}
    images = [f for f in DOWNLOAD_DIR.iterdir() if f.suffix.lower() in image_extensions]

    # Ordina per numero nel nome file
    images.sort(key=lambda x: extract_number(x.name))

    print(f"📋 Trovate {len(images)} immagini:")
    for img in images:
        print(f"   - {img.name}")

    return images


def create_pdf_from_images(images):
    """Crea un PDF dalle immagini in ordine"""
    print(f"\n🔄 Creazione PDF...")

    doc = fitz.open()  # Documento PDF vuoto

    for idx, img_path in enumerate(images, 1):
        print(f"   Elaborando immagine {idx}/{len(images)}: {img_path.name}")

        try:
            # Apri l'immagine per ottenere dimensioni
            img = Image.open(img_path)
            img_width, img_height = img.size

            # Crea pagina PDF con dimensioni dell'immagine
            pdf_page = doc.new_page(width=img_width, height=img_height)

            # Inserisci l'immagine nella pagina
            rect = fitz.Rect(0, 0, img_width, img_height)
            pdf_page.insert_image(rect, filename=str(img_path))

        except Exception as e:
            print(f"   ⚠️  Errore elaborazione {img_path.name}: {e}")
            continue

    # Salva il PDF
    doc.save(str(OUTPUT_PDF))
    doc.close()

    print(f"✅ PDF creato: {OUTPUT_PDF}")
    return True


def main():
    """Funzione principale"""
    print("=" * 50)
    print("  CONVERTITORE INNARIO - PDF + EMAIL")
    print("=" * 50)

    # Scarica immagini
    if not download_from_drive(DRIVE_FOLDER_ID):
        return False

    # Recupera immagini ordinate
    images = get_sorted_images()
    if not images:
        print("❌ Nessuna immagine trovata!")
        return False

    # Crea PDF
    if not create_pdf_from_images(images):
        return False

    # Invia email
    send_email_with_pdf(EMAIL_ADDRESS, OUTPUT_PDF)

    print("\n" + "=" * 50)
    print("✅ ELABORAZIONE COMPLETATA!")
    print("=" * 50)
    return True


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
