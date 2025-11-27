# 🔒 Risoluzione Problema SSL Certificate - Proxy Aziendale

## Problema Riscontrato

Quando si clicca su "Generate Newsletter", l'applicazione fallisce con questo errore:

```
Network error fetching from NewsAPI.org: HTTPSConnectionPool(host='newsapi.org', port=443): 
Max retries exceeded with url: /v2/everything?q=generative+ai&apiKey=...
(Caused by SSLError(SSLCertVerificationError(1, '[SSL: CERTIFICATE_VERIFY_FAILED] 
certificate verify failed: self-signed certificate in certificate chain (_ssl.c:1016)')))
```

### Causa

Il proxy aziendale di AXA intercetta le connessioni HTTPS e presenta un certificato self-signed, che Python rifiuta per motivi di sicurezza.

## Soluzione Implementata

### Modifiche a `app/services/news_service.py`

#### 1. Import di urllib3
```python
import urllib3

# Disable SSL warnings for corporate proxy environments
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
```

#### 2. Configurazione nella classe
```python
def __init__(self):
    """Initialize the news aggregation service."""
    self.timeout = 30  # seconds
    self.similarity_threshold = 0.8  # for deduplication
    self.verify_ssl = False  # Disable SSL verification for corporate proxies
```

#### 3. Aggiornamento chiamate HTTP
Tutte le chiamate `requests.get()` ora includono `verify=self.verify_ssl`:

```python
# NewsAPI
response = requests.get(url, params=params, timeout=self.timeout, verify=self.verify_ssl)

# GNews
response = requests.get(url, params=params, timeout=self.timeout, verify=self.verify_ssl)

# The Guardian
response = requests.get(url, params=params, timeout=self.timeout, verify=self.verify_ssl)
```

## Configurazione Docker

### docker-compose.yml

Aggiunto il nome dell'immagine Docker Hub:

```yaml
services:
  newsletter:
    image: nmilella/mynewsletterapp:latest
    build:
      context: .
      dockerfile: Dockerfile
    container_name: newsletter-system
    # ... resto della configurazione
```

## Come Usare

### Opzione 1: Build Locale

```bash
# Ricostruisci il container con le modifiche
docker-compose down
docker-compose up --build -d

# Verifica i log
docker-compose logs -f
```

### Opzione 2: Pull da Docker Hub (quando pubblicato)

```bash
# Pull dell'immagine aggiornata
docker-compose pull

# Avvia il container
docker-compose up -d

# Verifica i log
docker-compose logs -f
```

## Test della Soluzione

1. Avvia l'applicazione
2. Vai alla Dashboard
3. Clicca su "📰 Generate Newsletter"
4. Verifica che le notizie vengano scaricate correttamente
5. Controlla i log per confermare l'assenza di errori SSL

### Log Attesi (Successo)

```
INFO - Fetched 20 articles from NewsAPI.org for query 'technology'
INFO - Fetched 15 articles from GNews.io for query 'technology'
INFO - Deduplicated 35 articles to 28
INFO - Newsletter generated successfully
```

## Pubblicazione su Docker Hub

### Script PowerShell Automatico

```powershell
# Pubblica versione specifica
.\docker-publish.ps1 -Version "v1.2.1"

# Pubblica solo latest (con test)
.\docker-publish.ps1

# Pubblica senza test locale
.\docker-publish.ps1 -SkipTest
```

### Comandi Manuali

```bash
# Login
docker login

# Build
docker build -t nmilella/mynewsletterapp:latest .

# Push
docker push nmilella/mynewsletterapp:latest
```

## Note di Sicurezza

### ⚠️ Importante

La disabilitazione della verifica SSL (`verify=False`) è **accettabile** in questi scenari:

✅ **Ambienti aziendali con proxy HTTPS**
- Il proxy aziendale usa certificati self-signed
- La connessione è comunque crittografata
- Il proxy è gestito dall'IT aziendale

❌ **NON usare in produzione su internet pubblico**
- Espone a attacchi man-in-the-middle
- Compromette la sicurezza delle connessioni
- Viola le best practices di sicurezza

### Soluzione Alternativa (Più Sicura)

Per un ambiente di produzione, considera:

1. **Installare i certificati aziendali nel container**
   ```dockerfile
   COPY corporate-ca-cert.crt /usr/local/share/ca-certificates/
   RUN update-ca-certificates
   ```

2. **Usare variabile d'ambiente per controllo**
   ```python
   import os
   self.verify_ssl = os.getenv('VERIFY_SSL', 'true').lower() == 'true'
   ```

3. **Configurare proxy con certificati validi**
   - Contattare IT aziendale
   - Richiedere certificati CA aziendali
   - Configurare Python per usarli

## Troubleshooting

### Problema: Errore persiste dopo rebuild

```bash
# Pulisci tutto e ricostruisci
docker-compose down -v
docker system prune -f
docker-compose build --no-cache
docker-compose up -d
```

### Problema: Warning SSL nei log

I warning sono normali e vengono soppressi da `urllib3.disable_warnings()`. Se li vedi ancora:

```python
import warnings
warnings.filterwarnings('ignore', message='Unverified HTTPS request')
```

### Problema: Altre API falliscono

Se hai altri servizi che fanno chiamate HTTPS, applica la stessa soluzione:

```python
# In ogni servizio che usa requests
import urllib3
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Nelle chiamate
response = requests.get(url, verify=False)
```

## File Modificati

- ✅ `app/services/news_service.py` - Fix SSL verification
- ✅ `docker-compose.yml` - Aggiunto image name
- ✅ `README.md` - Aggiornate istruzioni Docker
- ✅ `DOCKER_HUB_PUBLISH.md` - Guida pubblicazione
- ✅ `docker-publish.ps1` - Script automatico
- ✅ `SSL_FIX_SUMMARY.md` - Questo documento

## Prossimi Passi

1. ✅ Testare la generazione newsletter
2. ⏳ Pubblicare su Docker Hub
3. ⏳ Testare pull da Docker Hub
4. ⏳ Aggiornare documentazione deployment

## Link Utili

- **Docker Hub**: https://hub.docker.com/r/nmilella/mynewsletterapp
- **Guida Pubblicazione**: [DOCKER_HUB_PUBLISH.md](DOCKER_HUB_PUBLISH.md)
- **README**: [README.md](README.md)

---

**Data Fix**: 26 Novembre 2025  
**Versione**: v1.2.1  
**Autore**: Kiro AI Assistant
