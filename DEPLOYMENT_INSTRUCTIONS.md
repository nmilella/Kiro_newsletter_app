# Istruzioni per il Deployment - Funzionalità Max Articles

## Prerequisiti

- Docker e Docker Compose installati
- Accesso al repository del progetto
- Database esistente (se applicabile)

## Opzione 1: Deployment con Database Esistente

### Passo 1: Backup del Database
```bash
# Creare backup del database esistente
cp data/newsletter.db data/newsletter.db.backup
```

### Passo 2: Eseguire la Migrazione
```bash
# Eseguire lo script di migrazione
python migrate_add_max_articles.py
```

Output atteso:
```
Adding max_articles_per_newsletter column...
✅ Migration successful: max_articles_per_newsletter column added with default value 5
```

### Passo 3: Verificare la Migrazione
```bash
# Verificare che la colonna sia stata aggiunta
python -c "import sqlite3; conn = sqlite3.connect('data/newsletter.db'); cursor = conn.cursor(); cursor.execute('PRAGMA table_info(system_config)'); print([col[1] for col in cursor.fetchall()]); conn.close()"
```

Output atteso (deve includere `max_articles_per_newsletter`):
```
['id', 'auto_email_enabled', 'schedule_enabled', 'schedule_day_of_week', 'schedule_hour', 'schedule_minute', 'max_articles_per_newsletter', 'created_at', 'updated_at']
```

### Passo 4: Ricostruire il Container Docker
```bash
# Fermare il container esistente
docker-compose down

# Ricostruire l'immagine
docker-compose build --no-cache

# Avviare il container
docker-compose up -d
```

### Passo 5: Verificare il Deployment
```bash
# Verificare che il container sia in esecuzione
docker-compose ps

# Verificare i log
docker-compose logs -f newsletter
```

### Passo 6: Test Funzionale
1. Aprire il browser: `http://localhost:8501`
2. Navigare alla Dashboard
3. Verificare la presenza del campo "📊 Max Articles per Newsletter"
4. Modificare il valore (es. da 5 a 10)
5. Verificare il messaggio di conferma: "✅ Max articles updated to 10"
6. Generare una newsletter di test
7. Verificare nei log: `Using 10 articles for newsletter`

## Opzione 2: Deployment con Nuovo Database

### Passo 1: Ricostruire il Container
```bash
# Fermare e rimuovere container esistente
docker-compose down

# Ricostruire l'immagine
docker-compose build --no-cache

# Avviare il container
docker-compose up -d
```

### Passo 2: Verificare il Database
Il nuovo schema include già il campo `max_articles_per_newsletter` con valore predefinito 5.

```bash
# Verificare la struttura del database
python -c "from app.database.db_manager import initialize_database; initialize_database(); print('Database initialized with new schema')"
```

### Passo 3: Test Funzionale
Seguire i passi 1-7 dell'Opzione 1, Passo 6.

## Opzione 3: Deployment Locale (Senza Docker)

### Passo 1: Aggiornare le Dipendenze
```bash
# Assicurarsi che tutte le dipendenze siano installate
pip install -r requirements.txt
```

### Passo 2: Eseguire la Migrazione
```bash
python migrate_add_max_articles.py
```

### Passo 3: Avviare l'Applicazione
```bash
streamlit run main.py
```

### Passo 4: Test Funzionale
1. Aprire il browser: `http://localhost:8501`
2. Seguire i passi di test dell'Opzione 1, Passo 6

## Verifica Post-Deployment

### Checklist di Verifica

- [ ] Container Docker in esecuzione
- [ ] Database contiene il campo `max_articles_per_newsletter`
- [ ] Dashboard mostra il campo "Max Articles per Newsletter"
- [ ] Valore predefinito è 5
- [ ] Modifica del valore funziona correttamente
- [ ] Messaggio di conferma appare dopo la modifica
- [ ] Generazione newsletter utilizza il valore configurato
- [ ] Log mostrano il numero corretto di articoli
- [ ] Valore persiste dopo riavvio

### Test di Regressione

Eseguire il test automatico:
```bash
python test_max_articles_feature.py
```

Output atteso:
```
Testing max articles per newsletter feature...
============================================================
1. Testing default value:
   ✅ Default value is correct (5)
2. Testing setting new value:
   ✅ Successfully set max articles to 10
3. Testing value persistence:
   ✅ Value persisted correctly: 10
4. Testing invalid value (0):
   ✅ Correctly rejected invalid value (0)
5. Testing invalid value (-5):
   ✅ Correctly rejected invalid value (-5)
6. Restoring default value:
   ✅ Default value restored successfully
============================================================
✅ All tests passed!
```

## Rollback (Se Necessario)

### Rollback del Database

```bash
# Ripristinare il backup del database
cp data/newsletter.db.backup data/newsletter.db

# Riavviare il container
docker-compose restart
```

### Rollback del Codice

```bash
# Tornare alla versione precedente
git checkout <previous-commit-hash>

# Ricostruire il container
docker-compose build --no-cache
docker-compose up -d
```

## Troubleshooting

### Problema: Migrazione Fallita

**Sintomo:** Errore durante l'esecuzione di `migrate_add_max_articles.py`

**Soluzione:**
1. Verificare i permessi del file database
2. Verificare che il database non sia in uso
3. Controllare i log per dettagli specifici
4. Ripristinare il backup e riprovare

### Problema: Campo Non Visibile nella UI

**Sintomo:** Il campo "Max Articles per Newsletter" non appare nella Dashboard

**Soluzione:**
1. Verificare che il container sia stato ricostruito
2. Pulire la cache del browser (Ctrl+F5)
3. Verificare i log del container per errori
4. Riavviare il container: `docker-compose restart`

### Problema: Valore Non Viene Salvato

**Sintomo:** Il valore cambia ma non persiste

**Soluzione:**
1. Verificare i permessi della cartella `data/`
2. Controllare i log per errori di database
3. Verificare che il database non sia in modalità read-only
4. Eseguire il test: `python test_max_articles_feature.py`

### Problema: Container Non Si Avvia

**Sintomo:** Errore durante `docker-compose up`

**Soluzione:**
1. Verificare i log: `docker-compose logs`
2. Verificare che la porta 8501 non sia in uso
3. Ricostruire senza cache: `docker-compose build --no-cache`
4. Verificare il file docker-compose.yml

## Monitoraggio Post-Deployment

### Log da Monitorare

```bash
# Monitorare i log in tempo reale
docker-compose logs -f newsletter | grep -E "max_articles|Limiting articles|Using.*articles"
```

Output atteso durante la generazione:
```
Configuration: ... max_articles=5
Limiting articles from 25 to top 5
Using 5 articles for newsletter
```

### Metriche da Verificare

1. **Tempo di generazione PDF**: Dovrebbe rimanere simile o migliorare
2. **Numero di articoli nei PDF**: Deve corrispondere al valore configurato
3. **Errori nel log**: Non dovrebbero esserci errori relativi a max_articles
4. **Utilizzo memoria**: Dovrebbe rimanere stabile

## Supporto

### Documentazione Disponibile

- **Guida Utente:** `README_CONFIGURAZIONE_ARTICOLI.md`
- **Documentazione Tecnica:** `FEATURE_MAX_ARTICLES.md`
- **Changelog:** `CHANGELOG_MAX_ARTICLES.md`
- **Test:** `test_max_articles_feature.py`

### Contatti

Per problemi o domande durante il deployment:
1. Consultare la documentazione sopra elencata
2. Verificare i log dell'applicazione
3. Eseguire i test automatici
4. Controllare lo stato del database

---

## Riepilogo Comandi Rapidi

### Deployment Completo (Database Esistente)
```bash
# Backup
cp data/newsletter.db data/newsletter.db.backup

# Migrazione
python migrate_add_max_articles.py

# Rebuild e restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Verifica
docker-compose logs -f
```

### Deployment Completo (Nuovo Database)
```bash
# Rebuild e restart
docker-compose down
docker-compose build --no-cache
docker-compose up -d

# Verifica
docker-compose logs -f
```

### Test Rapido
```bash
# Test automatico
python test_max_articles_feature.py

# Test manuale
# 1. Aprire http://localhost:8501
# 2. Dashboard > Modificare "Max Articles per Newsletter"
# 3. Generare newsletter
# 4. Verificare log
```

---

**Nota:** Assicurarsi di eseguire il backup del database prima di qualsiasi operazione di migrazione.

**Tempo Stimato per il Deployment:** 5-10 minuti

**Downtime Previsto:** 1-2 minuti (durante il restart del container)
