# 🐳 Pubblicazione su Docker Hub

Questa guida spiega come pubblicare l'immagine Docker su Docker Hub.

## Prerequisiti

1. Account Docker Hub: https://hub.docker.com/
2. Docker Desktop installato e in esecuzione
3. Login effettuato a Docker Hub

## Passo 1: Login a Docker Hub

```bash
docker login
```

Inserisci username e password quando richiesto.

## Passo 2: Build dell'Immagine

```bash
# Build con tag per Docker Hub
docker build -t nmilella/mynewsletterapp:latest .

# Opzionale: Build con versione specifica
docker build -t nmilella/mynewsletterapp:v1.2.0 .
```

## Passo 3: Test Locale (Opzionale)

```bash
# Testa l'immagine localmente
docker run -d -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/pdfs:/app/pdfs \
  -e ENCRYPTION_KEY=your-key-here \
  nmilella/mynewsletterapp:latest

# Verifica che funzioni
curl http://localhost:8501

# Ferma il container di test
docker stop $(docker ps -q --filter ancestor=nmilella/mynewsletterapp:latest)
```

## Passo 4: Push su Docker Hub

```bash
# Push dell'immagine latest
docker push nmilella/mynewsletterapp:latest

# Opzionale: Push della versione specifica
docker push nmilella/mynewsletterapp:v1.2.0
```

## Passo 5: Verifica su Docker Hub

1. Vai su https://hub.docker.com/r/nmilella/mynewsletterapp
2. Verifica che l'immagine sia stata caricata
3. Controlla la dimensione e i tag

## Uso dell'Immagine Pubblicata

### Da Docker Compose

Il file `docker-compose.yml` è già configurato per usare l'immagine:

```yaml
services:
  newsletter:
    image: nmilella/mynewsletterapp:latest
    # ... resto della configurazione
```

Avvia con:
```bash
docker-compose pull
docker-compose up -d
```

### Da Docker Run

```bash
docker pull nmilella/mynewsletterapp:latest

docker run -d \
  --name newsletter-system \
  -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/pdfs:/app/pdfs \
  -e ENCRYPTION_KEY=your-key-here \
  nmilella/mynewsletterapp:latest
```

## Aggiornamento dell'Immagine

Quando fai modifiche al codice:

```bash
# 1. Rebuild con nuovo tag
docker build -t nmilella/mynewsletterapp:v1.2.1 .
docker build -t nmilella/mynewsletterapp:latest .

# 2. Push entrambi i tag
docker push nmilella/mynewsletterapp:v1.2.1
docker push nmilella/mynewsletterapp:latest

# 3. Aggiorna i container in esecuzione
docker-compose pull
docker-compose up -d
```

## Best Practices

### Tagging delle Versioni

Usa semantic versioning:
- `latest` - Ultima versione stabile
- `v1.2.0` - Versione specifica
- `v1.2` - Minor version
- `v1` - Major version

```bash
# Tag multipli per la stessa immagine
docker tag nmilella/mynewsletterapp:latest nmilella/mynewsletterapp:v1.2.0
docker tag nmilella/mynewsletterapp:latest nmilella/mynewsletterapp:v1.2
docker tag nmilella/mynewsletterapp:latest nmilella/mynewsletterapp:v1

# Push di tutti i tag
docker push nmilella/mynewsletterapp:v1.2.0
docker push nmilella/mynewsletterapp:v1.2
docker push nmilella/mynewsletterapp:v1
docker push nmilella/mynewsletterapp:latest
```

### Ottimizzazione Dimensione Immagine

L'immagine usa già `python:3.11-slim` per ridurre le dimensioni.

Verifica dimensione:
```bash
docker images nmilella/mynewsletterapp
```

### Multi-Platform Build (Opzionale)

Per supportare ARM64 (Apple Silicon, Raspberry Pi):

```bash
# Setup buildx
docker buildx create --use

# Build multi-platform
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t nmilella/mynewsletterapp:latest \
  --push .
```

## Troubleshooting

### Errore: "denied: requested access to the resource is denied"

Soluzione:
```bash
# Verifica di essere loggato
docker login

# Verifica il nome dell'immagine (deve corrispondere al tuo username)
docker images | grep mynewsletterapp
```

### Errore: "http: server gave HTTP response to HTTPS client"

Questo è il problema del proxy aziendale. Soluzione già implementata nel codice con `verify=False`.

### Immagine troppo grande

```bash
# Pulisci build cache
docker builder prune

# Rebuild senza cache
docker build --no-cache -t nmilella/mynewsletterapp:latest .
```

## Automazione con GitHub Actions (Opzionale)

Crea `.github/workflows/docker-publish.yml`:

```yaml
name: Docker Publish

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Login to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}
      
      - name: Build and push
        uses: docker/build-push-action@v4
        with:
          context: .
          push: true
          tags: |
            nmilella/mynewsletterapp:latest
            nmilella/mynewsletterapp:${{ github.ref_name }}
```

## Link Utili

- Docker Hub Repository: https://hub.docker.com/r/nmilella/mynewsletterapp
- Docker Documentation: https://docs.docker.com/
- Docker Hub Documentation: https://docs.docker.com/docker-hub/

---

**Nota:** Ricorda di non includere dati sensibili (API keys, password) nell'immagine Docker. Usa sempre variabili d'ambiente.
