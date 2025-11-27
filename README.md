# 📰 Weekly Newsletter System

Sistema automatizzato per la generazione e distribuzione di newsletter settimanali con integrazione AWS S3 e supporto per notizie italiane.

[![Docker](https://img.shields.io/badge/Docker-Ready-blue.svg)](https://www.docker.com/)
[![Python](https://img.shields.io/badge/Python-3.11-green.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red.svg)](https://streamlit.io/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

---

## 📋 Indice

- [Panoramica](#-panoramica)
- [Caratteristiche Principali](#-caratteristiche-principali)
- [Requisiti](#-requisiti)
- [Installazione Rapida](#-installazione-rapida)
- [Configurazione](#-configurazione)
- [Utilizzo](#-utilizzo)
- [Architettura](#-architettura)
- [Documentazione](#-documentazione)
- [Troubleshooting](#-troubleshooting)
- [Contribuire](#-contribuire)
- [Licenza](#-licenza)

---

## 🎯 Panoramica

Il **Weekly Newsletter System** è una soluzione completa per automatizzare la creazione e distribuzione di newsletter aziendali. Il sistema aggrega notizie da fonti multiple, genera PDF professionali con branding personalizzato e li distribuisce via email secondo una pianificazione configurabile.

### Cosa Fa Questo Sistema?

1. **Aggrega Notizie** da fonti multiple (NewsAPI, GNews, The Guardian, ANSA)
2. **Filtra Contenuti** in base a topic configurabili
3. **Genera PDF** professionali con layout personalizzato
4. **Distribuisce via Email** a liste di destinatari configurabili
5. **Backup su Cloud** con integrazione AWS S3
6. **Pianifica Automaticamente** generazioni settimanali

---

## ✨ Caratteristiche Principali

### 🌐 Aggregazione Multi-Fonte
- Supporto per **4+ fonti di notizie** (NewsAPI, GNews, The Guardian, ANSA)
- **Deduplicazione automatica** degli articoli
- **Classificazione per topic** con keyword matching
- **Ranking intelligente** per rilevanza e recency

### 📄 Generazione PDF Professionale
- Layout personalizzabile con **branding aziendale**
- Organizzazione per **sezioni tematiche**
- **URL completi** senza troncamento
- **Numero configurabile** di articoli (1-100)
- Formato ottimizzato per stampa e lettura digitale

### 📧 Distribuzione Email
- Invio via **SMTP configurabile**
- **Crittografia password** con Fernet
- **Gestione errori** per destinatari multipli
- **Log dettagliati** di ogni invio
- Abilitazione/disabilitazione con un click

### ☁️ Backup Cloud (AWS S3)
- **Upload automatico** su AWS S3
- **Crittografia server-side** (AES-256)
- **Organizzazione gerarchica** dei file
- **Test connessione** integrato
- Storage locale + cloud per **ridondanza**

### ⏰ Pianificazione Automatica
- **Generazione settimanale** automatica
- Configurazione **giorno e ora**
- **APScheduler** per affidabilità
- Trigger manuale sempre disponibile

### 🖥️ Interfaccia Web Intuitiva
- **Dashboard Streamlit** responsive
- **6 pagine di configurazione** dedicate
- **Validazione input** in tempo reale
- **Feedback visivo** per ogni operazione
- **Gestione completa** senza codice

### 🔒 Sicurezza
- **Crittografia credenziali** SMTP e AWS
- **Validazione input** per prevenire injection
- **Container non-root** per sicurezza
- **Query parametrizzate** per database
- **Gestione sicura** delle API key

---

## 📦 Requisiti

### Software Necessario

- **Docker** 20.10+ o Docker Desktop
- **Docker Compose** 2.0+
- Almeno **512MB RAM** disponibile
- Almeno **1GB spazio disco** disponibile

### Servizi Esterni (Opzionali)

- **API Key** per fonti notizie (NewsAPI, GNews, The Guardian)
- **Server SMTP** per invio email
- **Account AWS** per backup S3 (opzionale)

---

## 🚀 Installazione Rapida

### 1. Clona il Repository

```bash
git clone https://github.com/nmilella/Kiro_newsletter_app.git
cd Kiro_newsletter_app
```

### 2. Configura le Variabili d'Ambiente

```bash
# Copia il file di esempio
cp .env.example .env

# Genera una chiave di crittografia
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Modifica .env e inserisci la chiave generata
nano .env  # o usa il tuo editor preferito
```

**Contenuto `.env`:**
```env
ENCRYPTION_KEY=your-generated-key-here
DATABASE_PATH=/app/data/newsletter.db
PDF_OUTPUT_PATH=/app/pdfs
```

### 3. Avvia con Docker

```bash
# Opzione A: Build locale e avvio
docker-compose up -d --build

# Opzione B: Pull da Docker Hub e avvio
docker-compose pull
docker-compose up -d

# Visualizza i log
docker-compose logs -f
```

### 4. Accedi all'Applicazione

Apri il browser e vai su:
```
http://localhost:8501
```

🎉 **Fatto!** Il sistema è ora in esecuzione.

---

## ⚙️ Configurazione

### Configurazione Iniziale (Passo-Passo)

#### 1. Macro Arguments (Topic)
- Vai su **"Macro Arguments"** nella sidebar
- Aggiungi i topic di interesse (es: "Technology", "Finance", "Healthcare")
- Clicca su **"Add Macro Argument"**

#### 2. API Sources (Fonti Notizie)
- Vai su **"API Sources"**
- Abilita le fonti desiderate
- Inserisci le **API Key** necessarie
- Testa la connessione

**API Key Gratuite:**
- [NewsAPI](https://newsapi.org/) - 100 richieste/giorno gratis
- [GNews](https://gnews.io/) - 100 richieste/giorno gratis
- [The Guardian](https://open-platform.theguardian.com/) - 5000 richieste/giorno gratis
- ANSA - Nessuna key richiesta

#### 3. Mailing List (Destinatari)
- Vai su **"Mailing List"**
- Aggiungi gli indirizzi email dei destinatari
- Inserisci nome e email
- Clicca su **"Add Recipient"**

#### 4. Email Settings (SMTP)
- Vai su **"Email Settings"**
- Configura il server SMTP:
  - **Server**: smtp.gmail.com (per Gmail)
  - **Port**: 587 (TLS) o 465 (SSL)
  - **Username**: tua-email@gmail.com
  - **Password**: password o app password
- Testa la connessione
- Abilita **"Auto-send emails"** se desiderato

**Nota Gmail:** Usa una [App Password](https://support.google.com/accounts/answer/185833) invece della password normale.

#### 5. Schedule (Pianificazione)
- Vai su **"Schedule"**
- Abilita **"Enable Automatic Generation"**
- Seleziona **giorno della settimana**
- Imposta **ora** (formato 24h)
- Salva la configurazione

#### 6. S3 Settings (Backup Cloud - Opzionale)
- Vai su **"S3 Settings"**
- Inserisci credenziali AWS:
  - **Access Key ID**
  - **Secret Access Key**
  - **Region** (es: eu-south-1)
  - **Bucket Name**
  - **Path Prefix** (es: newsletters/)
- Testa la connessione
- Abilita **"Enable S3 Upload"**

📖 **Guida completa S3:** Vedi [S3_CONFIGURATION_GUIDE.md](S3_CONFIGURATION_GUIDE.md)

---

## 💻 Utilizzo

### Generazione Manuale

1. Vai alla **Dashboard**
2. Configura il **numero massimo di articoli** (default: 5)
3. Clicca su **"📰 Generate Newsletter"**
4. Attendi il completamento
5. Visualizza il PDF generato nella sezione **"Recent Newsletters"**

### Generazione Automatica

Una volta configurato lo schedule:
- Il sistema genera automaticamente la newsletter nel giorno/ora impostati
- I PDF vengono salvati localmente in `pdfs/`
- Se configurato, vengono caricati su S3
- Se abilitato, vengono inviati via email

### Visualizzare i Log

```bash
# Tutti i log
docker-compose logs -f

# Solo log S3
docker-compose logs -f | grep -i s3

# Solo log email
docker-compose logs -f | grep -i email

# Ultimi 100 righe
docker-compose logs --tail=100
```

### Fermare/Riavviare il Sistema

```bash
# Ferma il container
docker-compose down

# Riavvia il container
docker-compose restart

# Riavvia con rebuild
docker-compose down
docker-compose up -d --build
```

---

## 🏗️ Architettura

### Struttura del Progetto

```
Kiro_newsletter_app/
├── app/
│   ├── database/          # Gestione database SQLite
│   ├── models/            # Data models (Article, APISource, etc.)
│   ├── services/          # Business logic services
│   └── utils/             # Utility functions
├── pages/                 # Streamlit pages (UI)
├── data/                  # Database persistence
├── pdfs/                  # Generated newsletters
├── .kiro/specs/           # Formal specifications
├── main.py                # Application entry point
├── Dockerfile             # Docker image configuration
├── docker-compose.yml     # Docker orchestration
├── requirements.txt       # Python dependencies
└── README.md              # This file
```

### Stack Tecnologico

| Componente | Tecnologia | Versione |
|------------|-----------|----------|
| **Backend** | Python | 3.11 |
| **Web Framework** | Streamlit | 1.28+ |
| **Database** | SQLite | 3 |
| **PDF Generation** | ReportLab | 4.0+ |
| **Task Scheduling** | APScheduler | 3.10+ |
| **Cloud Storage** | AWS S3 (boto3) | 1.28+ |
| **Encryption** | Cryptography | 41.0+ |
| **Container** | Docker | 20.10+ |
| **Testing** | Hypothesis | 6.82+ |

### Diagramma Architettura

```
┌─────────────────────────────────────────────────────────┐
│                    Docker Container                      │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │         Streamlit Web Interface                │    │
│  │  (Dashboard, Config Pages, Settings)           │    │
│  └──────────────────┬─────────────────────────────┘    │
│                     │                                    │
│  ┌──────────────────▼─────────────────────────────┐    │
│  │          Application Services                  │    │
│  │  • Newsletter Generation                       │    │
│  │  • News Aggregation                            │    │
│  │  • PDF Generation                              │    │
│  │  • Email Distribution                          │    │
│  │  • S3 Upload                                   │    │
│  │  • Scheduler                                   │    │
│  └──────────────────┬─────────────────────────────┘    │
│                     │                                    │
│  ┌──────────────────▼─────────────────────────────┐    │
│  │          SQLite Database                       │    │
│  │  (Config, History, Recipients)                 │    │
│  └────────────────────────────────────────────────┘    │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │          File System (Volumes)                 │    │
│  │  • /app/data  → Database                       │    │
│  │  • /app/pdfs  → Generated PDFs                 │    │
│  └────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────┘
         │                              │
         ▼                              ▼
  External APIs              AWS S3 + SMTP Server
  (News Sources)             (Cloud Backup + Email)
```

---

## 📚 Documentazione

### Guide Dettagliate

- **[PROJECT_SUMMARY.md](PROJECT_SUMMARY.md)** - Panoramica completa del progetto
- **[DOCKER_DEPLOYMENT.md](DOCKER_DEPLOYMENT.md)** - Guida deployment Docker
- **[S3_CONFIGURATION_GUIDE.md](S3_CONFIGURATION_GUIDE.md)** - Configurazione AWS S3
- **[STORAGE_CONFIGURATION_GUIDE.md](STORAGE_CONFIGURATION_GUIDE.md)** - Gestione storage
- **[FEATURE_MAX_ARTICLES.md](FEATURE_MAX_ARTICLES.md)** - Feature articoli configurabili

### Specifiche Tecniche

- **[requirements.md](.kiro/specs/weekly-newsletter-system/requirements.md)** - Requisiti formali
- **[design.md](.kiro/specs/weekly-newsletter-system/design.md)** - Design dettagliato
- **[tasks.md](.kiro/specs/weekly-newsletter-system/tasks.md)** - Task di implementazione

### Changelog

- **[CHANGELOG_MAX_ARTICLES.md](CHANGELOG_MAX_ARTICLES.md)** - Changelog feature articoli
- **[S3_FEATURE_SUMMARY.md](S3_FEATURE_SUMMARY.md)** - Summary integrazione S3
- **[PDF_URL_FIX_SUMMARY.md](PDF_URL_FIX_SUMMARY.md)** - Fix URL nei PDF

---

## 🔧 Troubleshooting

### Problema: Container non si avvia

**Soluzione:**
```bash
# Controlla i log
docker-compose logs

# Verifica le variabili d'ambiente
cat .env

# Ricostruisci l'immagine
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Problema: Porta 8501 già in uso

**Soluzione:**
```bash
# Modifica la porta in docker-compose.yml
ports:
  - "8502:8501"  # Usa 8502 invece di 8501

# Riavvia
docker-compose up -d
```

### Problema: Database locked

**Soluzione:**
```bash
# Ferma tutti i container
docker-compose down

# Rimuovi file di lock
rm data/*.lock

# Riavvia
docker-compose up -d
```

### Problema: Upload S3 fallisce

**Soluzione:**
1. Verifica le credenziali AWS nella pagina S3 Settings
2. Testa la connessione con il pulsante "Test Connection"
3. Controlla i permessi IAM dell'utente AWS
4. Verifica che il bucket esista nella regione specificata
5. Consulta [S3_CONFIGURATION_GUIDE.md](S3_CONFIGURATION_GUIDE.md)

### Problema: Email non vengono inviate

**Soluzione:**
1. Verifica la configurazione SMTP in Email Settings
2. Testa la connessione SMTP
3. Per Gmail, usa una [App Password](https://support.google.com/accounts/answer/185833)
4. Controlla che "Auto-send emails" sia abilitato
5. Verifica i log per errori specifici

### Problema: Nessuna notizia trovata

**Soluzione:**
1. Verifica che le API Sources siano abilitate
2. Controlla che le API Key siano valide
3. Verifica che i Macro Arguments siano configurati
4. Controlla i limiti di rate delle API gratuite
5. Prova con topic più generici (es: "technology" invece di "quantum computing")

---

## 🧪 Testing

### Test Integrazione

```bash
# Esegui tutti i test
python test_integration.py
python test_newsletter_complete.py
python test_s3_integration.py
python test_local_storage_config.py
python test_max_articles_feature.py
python test_pdf_url_wrapping.py
```

### Test Manuali

1. **Test Generazione PDF**
   - Dashboard → Generate Newsletter
   - Verifica PDF in `pdfs/`

2. **Test Upload S3**
   - S3 Settings → Test Connection
   - Genera newsletter
   - Verifica su AWS Console

3. **Test Email**
   - Email Settings → Test Connection
   - Genera newsletter con auto-send abilitato
   - Controlla inbox destinatari

---

## 🤝 Contribuire

Contributi sono benvenuti! Per contribuire:

1. **Fork** il repository
2. Crea un **branch** per la tua feature (`git checkout -b feature/AmazingFeature`)
3. **Commit** le modifiche (`git commit -m 'Add some AmazingFeature'`)
4. **Push** al branch (`git push origin feature/AmazingFeature`)
5. Apri una **Pull Request**

### Linee Guida

- Segui lo stile di codice esistente
- Aggiungi test per nuove feature
- Aggiorna la documentazione
- Usa commit messages descrittivi

---

## 📝 Licenza

Questo progetto è distribuito sotto licenza MIT. Vedi il file `LICENSE` per dettagli.

---

## 👥 Autori

- **Nicola Milella** - [@nmilella](https://github.com/nmilella)

---

## 🙏 Ringraziamenti

- **Streamlit** per il framework web
- **ReportLab** per la generazione PDF
- **AWS** per i servizi cloud
- **NewsAPI, GNews, The Guardian, ANSA** per le fonti notizie

---

## 📞 Supporto

Per domande, problemi o suggerimenti:

- 🐛 **Issues**: [GitHub Issues](https://github.com/nmilella/Kiro_newsletter_app/issues)
- 📧 **Email**: Contatta il maintainer
- 📖 **Docs**: Consulta la documentazione nella cartella `docs/`

---

## 🔄 Aggiornamenti Recenti

### v1.2.0 (Novembre 2025)
- ✨ Integrazione AWS S3 per backup cloud
- ✨ Supporto notizie italiane (ANSA)
- ✨ Numero articoli configurabile (1-100)
- ✨ URL completi nei PDF (no troncamento)
- 🐛 Fix vari e miglioramenti stabilità

### v1.1.0 (Novembre 2025)
- ✨ Storage locale configurabile
- ✨ Miglioramenti UI/UX
- 📚 Documentazione estesa

### v1.0.0 (Novembre 2025)
- 🎉 Release iniziale
- ✨ Tutte le feature core implementate
- 🐳 Docker deployment ready

---

<div align="center">

**⭐ Se questo progetto ti è utile, lascia una stella! ⭐**

Made with ❤️ by [Nicola Milella](https://github.com/nmilella)

</div>
