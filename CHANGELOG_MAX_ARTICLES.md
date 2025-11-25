# Changelog - Funzionalità Numero Massimo Articoli

## Versione 1.1 - 20 Novembre 2025

### ✨ Nuove Funzionalità

#### Numero Massimo di Articoli Configurabile
- Aggiunta possibilità di configurare il numero massimo di articoli per newsletter
- Valore predefinito: **5 articoli** (Top 5 News)
- Range configurabile: 1-100 articoli
- Interfaccia utente intuitiva nella Dashboard

### 📝 File Modificati

#### 1. Database Schema
- **File:** `app/database/schema.py`
- **Modifica:** Aggiunto campo `max_articles_per_newsletter INTEGER DEFAULT 5` alla tabella `system_config`

#### 2. Configuration Service
- **File:** `app/services/config_service.py`
- **Aggiunte:**
  - Metodo `set_max_articles_per_newsletter(max_articles: int) -> bool`
  - Metodo `get_max_articles_per_newsletter() -> int`
  - Aggiornato `_ensure_system_config_exists()` per includere il nuovo campo

#### 3. Newsletter Generation Service
- **File:** `app/services/newsletter_service.py`
- **Modifica:** Aggiunta logica per limitare gli articoli al numero massimo configurato
- **Comportamento:** Seleziona solo i top N articoli dopo il fetch e l'ordinamento

#### 4. Dashboard UI
- **File:** `pages/1_dashboard.py`
- **Aggiunta:** Campo numerico per configurare il numero massimo di articoli
- **Features:**
  - Input validation (1-100)
  - Auto-save on change
  - Visual feedback (success/error messages)

### 📦 Nuovi File

#### Script di Migrazione
- **File:** `migrate_add_max_articles.py`
- **Scopo:** Aggiorna database esistenti con il nuovo campo
- **Uso:** `python migrate_add_max_articles.py`

#### Test Suite
- **File:** `test_max_articles_feature.py`
- **Scopo:** Test completi della nuova funzionalità
- **Coverage:** 6 test cases (default, set, persist, validation)
- **Uso:** `python test_max_articles_feature.py`

#### Documentazione
- **File:** `FEATURE_MAX_ARTICLES.md`
- **Contenuto:** Documentazione tecnica completa della funzionalità

- **File:** `README_CONFIGURAZIONE_ARTICOLI.md`
- **Contenuto:** Guida utente in italiano per la configurazione

- **File:** `CHANGELOG_MAX_ARTICLES.md`
- **Contenuto:** Questo file - changelog delle modifiche

### 🔧 Modifiche Tecniche

#### Database
```sql
-- Nuovo campo aggiunto
ALTER TABLE system_config 
ADD COLUMN max_articles_per_newsletter INTEGER DEFAULT 5;
```

#### API Changes
```python
# Nuovi metodi pubblici in ConfigurationService
config_service.set_max_articles_per_newsletter(10)  # Imposta a 10
max_articles = config_service.get_max_articles_per_newsletter()  # Recupera valore
```

#### Logging
Nuovi log aggiunti:
```
Configuration: ... max_articles=5
Limiting articles from 25 to top 5
Using 5 articles for newsletter
Max articles per newsletter set to: 10
```

### ✅ Testing

#### Test Automatici
- ✅ Test del valore predefinito (5)
- ✅ Test di impostazione nuovo valore
- ✅ Test di persistenza nel database
- ✅ Test di validazione input (rifiuto valori ≤ 0)
- ✅ Test di ripristino valore predefinito

#### Test Manuali Eseguiti
- ✅ Configurazione via UI Dashboard
- ✅ Generazione newsletter con diversi valori (3, 5, 10, 20)
- ✅ Persistenza dopo riavvio applicazione
- ✅ Validazione input nella UI
- ✅ Messaggi di feedback corretti

### 🐛 Bug Fix
Nessun bug rilevato durante l'implementazione.

### 📊 Impatto

#### Performance
- ✅ Nessun impatto negativo sulle performance
- ✅ Possibile miglioramento con valori più bassi (meno articoli = PDF più veloce)

#### Compatibilità
- ✅ Retrocompatibile con database esistenti
- ✅ Migrazione automatica disponibile
- ✅ Nessuna modifica richiesta a Docker configuration

#### User Experience
- ✅ Interfaccia intuitiva
- ✅ Feedback immediato
- ✅ Validazione input chiara
- ✅ Documentazione completa in italiano

### 📚 Documentazione Aggiornata

#### File Aggiornati
- ✅ `PROJECT_SUMMARY.md` - Aggiunta sezione "Configurable Maximum Articles"
- ✅ `FEATURE_MAX_ARTICLES.md` - Documentazione tecnica completa
- ✅ `README_CONFIGURAZIONE_ARTICOLI.md` - Guida utente in italiano

#### Documentazione Disponibile
1. **Tecnica:** `FEATURE_MAX_ARTICLES.md`
2. **Utente:** `README_CONFIGURAZIONE_ARTICOLI.md`
3. **Changelog:** `CHANGELOG_MAX_ARTICLES.md` (questo file)
4. **Test:** `test_max_articles_feature.py` (con commenti)

### 🚀 Deployment

#### Passi per il Deployment

1. **Aggiornare il codice:**
   ```bash
   git pull
   ```

2. **Eseguire la migrazione del database:**
   ```bash
   python migrate_add_max_articles.py
   ```

3. **Ricostruire il container Docker:**
   ```bash
   docker-compose build --no-cache
   docker-compose up -d
   ```

4. **Verificare la funzionalità:**
   - Aprire Dashboard
   - Verificare presenza campo "Max Articles per Newsletter"
   - Testare modifica valore
   - Generare newsletter di test

### 🔮 Prossimi Sviluppi

Possibili miglioramenti futuri:
- [ ] Configurazione separata per generazione manuale vs automatica
- [ ] Limite per categoria/topic specifico
- [ ] Configurazione via variabile d'ambiente
- [ ] Anteprima articoli prima della generazione
- [ ] Statistiche sul numero di articoli per newsletter

### 📞 Supporto

Per domande o problemi:
1. Consultare `README_CONFIGURAZIONE_ARTICOLI.md`
2. Consultare `FEATURE_MAX_ARTICLES.md`
3. Verificare i log dell'applicazione
4. Eseguire `test_max_articles_feature.py` per diagnostica

---

## Riepilogo Modifiche

| Categoria | Modifiche |
|-----------|-----------|
| **File Modificati** | 4 |
| **Nuovi File** | 4 |
| **Nuovi Metodi** | 2 |
| **Test Aggiunti** | 6 |
| **Linee di Codice** | ~200 |
| **Documentazione** | 3 file |

## Stato

✅ **Implementazione Completa**  
✅ **Test Passati**  
✅ **Documentazione Completa**  
✅ **Pronto per il Deployment**

---

**Versione:** 1.1  
**Data Rilascio:** 20 Novembre 2025  
**Sviluppatore:** Kiro AI Assistant  
**Cliente:** AXA Italy
