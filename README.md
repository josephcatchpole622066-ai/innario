# 📖 Innario - Script Automatico PDF + Email

Script automatico per scaricare scansioni di innario da Google Drive, creare un PDF ordinato e inviarlo via email.

## ✨ Funzionalità

- ✅ **Scaricamento automatico** da Google Drive (senza limite di file)
- ✅ **Sincronizzazione intelligente** - scarica solo file nuovi/modificati (tramite checksum MD5)
- ✅ **Ordine automatico** - ordina le immagini per numero nel nome file
- ✅ **Creazione PDF** - assembla un PDF unico ordinato
- ✅ **Invio email** - invia il PDF a un indirizzo email
- ✅ **Metadati persistenti** - salva checksums in `.drive_metadata.json`

## 🚀 Avvio Rapido

### 1. Setup iniziale (una sola volta)

```bash
./setup_and_run.sh
```

Lo script:

- Crea un ambiente virtuale Python
- Installa le dipendenze
- Scarica le immagini da Drive
- Crea il PDF
- Invia l'email

### 2. Esecuzioni successive

Se vuoi rieseguire senza setup:

```bash
python download_and_ocr.py
```

## 📧 Configurare l'invio email (Resend - GRATIS, MODERNO e AFFIDABILE)

**Resend offre:**

- ✅ 100 email/giorno GRATIS
- ✅ Niente carta di credito
- ✅ Niente credenziali Gmail personali
- ✅ Piattaforma moderna e affidabile
- ✅ Perfetto per script automatici

### Passaggi:

1. **Iscriviti gratis su Resend:**

   - Vai a: https://resend.com/
   - Registrati con qualsiasi email (non deve essere la tua Gmail)

2. **Genera una chiave API:**

   - Accedi al tuo account
   - Vai a: `API Keys`
   - Clicca `Create API Key`
   - Copia la chiave (es: `re_abc123xyz...`)

3. **Configura la variabile d'ambiente:**

**Su Git Bash/Linux:**

```bash
export RESEND_API_KEY="re_abc123xyz..."
./setup_and_run.sh
```

**Su PowerShell:**

```powershell
$env:RESEND_API_KEY="re_abc123xyz..."
.\setup_and_run.ps1
```

**Permanente (Linux/Mac):**
Aggiungi al file `~/.bashrc` o `~/.zshrc`:

```bash
export RESEND_API_KEY="re_abc123xyz..."
```

4. **Pronto!** Lo script invierà automaticamente il PDF a `catchpolejosiah2@gmail.com`

## 📁 Struttura dei file

```
innario/
├── download_and_ocr.py          # Script principale
├── setup_and_run.sh             # Script di setup (Bash)
├── setup_and_run.ps1            # Script di setup (PowerShell)
├── requirements.txt             # Dipendenze Python
├── .drive_metadata.json         # Metadati dei file scaricati (auto-generato)
├── immagini_scaricate/          # Cartella con le immagini (auto-creata)
└── innario_completo.pdf         # PDF generato (auto-creato)
```

## 🔄 Come funziona la sincronizzazione?

1. **Primo avvio:**

   - Scarica tutte le immagini
   - Calcola il checksum MD5 di ogni file
   - Salva i metadati in `.drive_metadata.json`

2. **Avvii successivi:**
   - Legge i metadati salvati
   - Confronta i checksum dei file locali con quelli memorizzati
   - ⏭️ Salta i file già scaricati e identici
   - ⬇️ Scarica solo i file nuovi o modificati
   - ✅ Velocissimo! (legge solo metadati, non scarica file interi)

## ⚙️ Configurazione

Modifica le seguenti variabili in `download_and_ocr.py`:

```python
DRIVE_FOLDER_ID = "1JYNSZL8J0e6WUbShUYhnzvvc2d0MCFnl"  # ID della cartella Drive
EMAIL_ADDRESS = "catchpolejosiah2@gmail.com"            # Email destinataria
```

## 📊 Output

Ogni esecuzione produce:

- 📥 Log completo di download
- 🔄 Indicazione di file nuovi/aggiornati/skippati
- 📖 `innario_completo.pdf` - il PDF finale
- 📧 Email con il PDF allegato

## ⚠️ Requisiti

- Python 3.7+
- Connessione internet
- Cartella Google Drive **condivisa pubblicamente**
- Gmail account (per l'invio email)

## 🐛 Troubleshooting

### "Module not found: gdown"

```bash
pip install -r requirements.txt
```

### "Email not sent - Authentication error"

- Verifica che la password app sia corretta
- Assicurati di usare una **password app** di Google, non la password dell'account

### "No images found"

- Controlla che la cartella Drive sia condivisa pubblicamente
- Verifica che contenga file `.jpg`, `.png`, `.bmp` o `.tiff`

## 📝 Note

- I file vengono cercati ricorsivamente nella cartella Drive
- Le immagini vengono ordinate per numero nel nome file (es: scan_001.jpg, scan_002.jpg)
- Il PDF mantiene le dimensioni originali delle immagini
- I metadati dei file sono salvati in `.drive_metadata.json` per future sincronizzazioni

---

**Creato per automatizzare la creazione di PDF da scansioni di innari** 📖
