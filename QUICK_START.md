# 🚀 Quick Start Guide - Newsletter System

Guida rapida per avviare il sistema in 5 minuti.

## ⚡ Setup Veloce

### 1. Prerequisiti

- ✅ Docker Desktop installato e in esecuzione
- ✅ Git installato

### 2. Clone e Setup (2 minuti)

```powershell
# Clone repository
git clone https://github.com/nmilella/Kiro_newsletter_app.git
cd Kiro_newsletter_app

# Copia file ambiente
copy .env.example .env

# Genera chiave di crittografia
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"

# Copia la chiave generata e modifica .env
notepad .env
```

Nel file `.env`, sostituisci `your_encryption_key_here` con la chiave generata.

### 3. Avvio (1 minuto)

```powershell
# Build e avvio
docker-compose up -d --build

# Verifica che sia partito
docker-compose ps

# Visualizza log
docker-compose logs -f
```

### 4. Accesso (30 secondi)

Apri il browser: **http://localhost:8501**

### 5. Configurazione Minima (2 minuti)

#### A. Aggiungi Topic
1. Sidebar → **Macro Arguments**
2. Inserisci: `Technology`
3. Click **Add Macro Argument**

#### B. Abilita API Source
1. Sidebar → **API Sources**
2. Trova **ANSA (Italian News)**
3. Toggle **Enabled** → ON
4. Click **Save Changes**

#### C. Genera Newsletter
1. Sidebar → **Dashboard**
2. Click **📰 Generate Newsletter**
3. Attendi 10-30 secondi
4. Scarica il PDF generato

🎉 **Fatto!** Hai generato la tua prima newsletter.

---

## 🔧 Configurazione Completa (Opzionale)

### API Keys Gratuite

Per più fonti di notizie, registrati e ottieni API keys gratuite:

#### NewsAPI.org
1. Vai su https://newsapi.org/register
2. Registrati (gratis)
3. Copia la API Key
4. In app: **API Sources** → NewsAPI.org → Inserisci key → Save

#### GNews.io
1. Vai su https://gnews.io/register
2. Registrati (gratis)
3. Copia la API Key
4. In app: **API Sources** → GNews.io → Inserisci key → Save

#### The Guardian
1. Vai su https://open-platform.theguardian.com/access/
2. Registrati (gratis)
3. Copia la API Key
4. In app: **API Sources** → The Guardian → Inserisci key → Save

### Email Setup (Gmail)

1. **Abilita 2FA** su Gmail
2. **Genera App Password**:
   - Vai su https://myaccount.google.com/apppasswords
   - Seleziona "Mail" e "Windows Computer"
   - Copia la password generata (16 caratteri)

3. **Configura in app**:
   - Sidebar → **Email Settings**
   - SMTP Server: `smtp.gmail.com`
   - Port: `587`
   - Username: `tua-email@gmail.com`
   - Password: `[app password generata]`
   - Click **Test Connection**
   - Se OK, abilita **Auto-send emails**

### Mailing List

1. Sidebar → **Mailing List**
2. Aggiungi destinatari:
   - Name: `Mario Rossi`
   - Email: `mario.rossi@example.com`
   - Click **Add Recipient**
3. Ripeti per ogni destinatario

### Pianificazione Automatica

1. Sidebar → **Schedule**
2. Abilita **Enable Automatic Generation**
3. Seleziona giorno: `Monday`
4. Imposta ora: `09:00`
5. Click **Save Schedule**

Ora la newsletter verrà generata e inviata automaticamente ogni lunedì alle 9:00.

---

## 📋 Comandi Utili

### Gestione Container

```powershell
# Stato container
docker-compose ps

# Log in tempo reale
docker-compose logs -f

# Log ultimi 100 righe
docker-compose logs --tail=100

# Riavvia
docker-compose restart

# Ferma
docker-compose down

# Ferma e rimuovi volumi
docker-compose down -v
```

### Aggiornamento

```powershell
# Pull ultime modifiche
git pull

# Rebuild e riavvio
docker-compose down
docker-compose up -d --build
```

### Backup Dati

```powershell
# Backup database
copy data\newsletter.db data\newsletter.db.backup

# Backup PDF
xcopy pdfs pdfs_backup /E /I
```

### Pulizia

```powershell
# Rimuovi container e volumi
docker-compose down -v

# Pulisci immagini inutilizzate
docker system prune -a
```

---

## 🐛 Troubleshooting Rapido

### Container non si avvia

```powershell
# Verifica log
docker-compose logs

# Rebuild completo
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

### Porta 8501 occupata

Modifica `docker-compose.yml`:
```yaml
ports:
  - "8502:8501"  # Usa 8502
```

Poi accedi a: http://localhost:8502

### Errori SSL (Proxy Aziendale)

✅ **Già risolto!** Il codice disabilita la verifica SSL per proxy aziendali.

Se persiste:
```powershell
docker-compose down
docker-compose up -d --build
```

### Nessuna notizia trovata

1. Verifica che almeno una API Source sia abilitata
2. Verifica che ci siano Macro Arguments configurati
3. Prova con ANSA (non richiede API key)
4. Controlla i log per errori specifici

### Database locked

```powershell
docker-compose down
del data\*.lock
docker-compose up -d
```

---

## 📊 Verifica Installazione

### Checklist

- [ ] Docker Desktop in esecuzione
- [ ] Container `newsletter-system` running
- [ ] Accesso a http://localhost:8501
- [ ] Almeno 1 Macro Argument configurato
- [ ] Almeno 1 API Source abilitata
- [ ] Newsletter generata con successo
- [ ] PDF scaricato e visualizzato

### Test Completo

```powershell
# 1. Verifica container
docker-compose ps
# Output atteso: newsletter-system Up

# 2. Verifica health
docker-compose exec newsletter python -c "print('OK')"
# Output atteso: OK

# 3. Verifica database
docker-compose exec newsletter ls -la /app/data/
# Output atteso: newsletter.db presente

# 4. Verifica PDF directory
docker-compose exec newsletter ls -la /app/pdfs/
# Output atteso: directory vuota o con PDF
```

---

## 🎯 Prossimi Passi

Dopo il setup base:

1. **Personalizza Topic**: Aggiungi più Macro Arguments rilevanti
2. **Aggiungi API Keys**: Ottieni più fonti di notizie
3. **Configura Email**: Setup SMTP per invio automatico
4. **Pianifica**: Imposta generazione automatica settimanale
5. **AWS S3** (opzionale): Backup cloud dei PDF

---

## 📚 Documentazione Completa

- **README.md** - Documentazione completa
- **DOCKER_HUB_PUBLISH.md** - Pubblicazione Docker Hub
- **SSL_FIX_SUMMARY.md** - Fix proxy aziendale
- **S3_CONFIGURATION_GUIDE.md** - Setup AWS S3
- **PROJECT_SUMMARY.md** - Panoramica progetto

---

## 💡 Tips & Tricks

### Numero Articoli

Nella Dashboard, puoi configurare quanti articoli includere (1-100):
- **5-10**: Newsletter concisa
- **20-30**: Newsletter completa
- **50+**: Rassegna estesa

### Topic Efficaci

Topic generici funzionano meglio:
- ✅ `Technology`, `Finance`, `Healthcare`
- ❌ `Quantum Computing`, `DeFi`, `mRNA vaccines`

### Performance

Per generazioni più veloci:
- Usa meno API sources
- Riduci numero articoli
- Usa topic specifici

### Sicurezza

- ✅ Non committare `.env` su Git
- ✅ Usa App Password per Gmail
- ✅ Ruota API keys periodicamente
- ✅ Backup regolare del database

---

## 🆘 Supporto

### Log Dettagliati

```powershell
# Log completi
docker-compose logs -f > logs.txt

# Log solo errori
docker-compose logs -f 2>&1 | findstr /i "error"

# Log specifici
docker-compose logs -f | findstr /i "newsletter"
```

### Informazioni Sistema

```powershell
# Versione Docker
docker --version
docker-compose --version

# Info container
docker inspect newsletter-system

# Risorse usate
docker stats newsletter-system
```

### Reset Completo

```powershell
# ATTENZIONE: Cancella tutti i dati!
docker-compose down -v
del /Q data\*
del /Q pdfs\*
docker-compose up -d --build
```

---

## ✅ Checklist Produzione

Prima di usare in produzione:

- [ ] Backup automatico database configurato
- [ ] AWS S3 configurato per backup cloud
- [ ] Email SMTP testato e funzionante
- [ ] Mailing list completa e verificata
- [ ] Schedule configurato correttamente
- [ ] Monitoring/alerting configurato
- [ ] Documentazione interna creata
- [ ] Team formato sull'uso

---

**Tempo totale setup**: ~10 minuti  
**Difficoltà**: ⭐⭐☆☆☆ (Facile)  
**Supporto**: GitHub Issues

🎉 **Buona generazione di newsletter!**
