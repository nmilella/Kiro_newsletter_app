# Feature: Numero Massimo di Articoli Configurabile

## Panoramica

È stata implementata una nuova funzionalità che consente di configurare il numero massimo di articoli da includere in ogni newsletter. Il valore predefinito è **5 articoli** (top 5 news).

## Modifiche Implementate

### 1. Schema del Database
**File:** `app/database/schema.py`

Aggiunto il campo `max_articles_per_newsletter` alla tabella `system_config`:
```sql
max_articles_per_newsletter INTEGER DEFAULT 5
```

### 2. Migrazione del Database
**File:** `migrate_add_max_articles.py`

Creato script di migrazione per aggiungere il nuovo campo ai database esistenti:
- Verifica se la colonna esiste già
- Aggiunge la colonna con valore predefinito 5
- Gestisce errori e rollback

**Esecuzione:**
```bash
python migrate_add_max_articles.py
```

### 3. Configuration Service
**File:** `app/services/config_service.py`

Aggiunti due nuovi metodi:

#### `set_max_articles_per_newsletter(max_articles: int) -> bool`
- Imposta il numero massimo di articoli
- Valida che il valore sia > 0
- Aggiorna il database
- Restituisce True se l'operazione ha successo

#### `get_max_articles_per_newsletter() -> int`
- Recupera il numero massimo di articoli configurato
- Restituisce 5 come valore predefinito se non configurato

#### `_ensure_system_config_exists()`
- Aggiornato per includere `max_articles_per_newsletter = 5` nei valori predefiniti

### 4. Newsletter Generation Service
**File:** `app/services/newsletter_service.py`

Modificato il metodo `generate()`:
- Recupera `max_articles` dalla configurazione
- Limita gli articoli al numero massimo configurato dopo il fetch
- Utilizza solo i top N articoli (già ordinati per rilevanza)
- Logga il numero di articoli utilizzati

```python
max_articles = self.config_service.get_max_articles_per_newsletter()
# ...
if len(articles) > max_articles:
    logger.info(f"Limiting articles from {len(articles)} to top {max_articles}")
    articles = articles[:max_articles]
```

### 5. Dashboard UI
**File:** `pages/1_dashboard.py`

Aggiunto controllo nella sezione "Manual Generation":
- Campo numerico per configurare il numero massimo di articoli
- Range: 1-100 articoli
- Valore predefinito: 5
- Aggiornamento automatico quando il valore cambia
- Feedback visivo (success/error)

## Funzionalità

### Configurazione
1. Aprire la pagina **Dashboard**
2. Nella sezione "Manual Generation", trovare il campo "📊 Max Articles per Newsletter"
3. Inserire il numero desiderato (1-100)
4. Il valore viene salvato automaticamente

### Comportamento
- Durante la generazione della newsletter, il sistema:
  1. Recupera tutti gli articoli dalle API
  2. Li ordina per rilevanza e recency
  3. Seleziona solo i primi N articoli (dove N = max_articles_per_newsletter)
  4. Genera il PDF con gli articoli selezionati

### Valori Predefiniti
- **Default:** 5 articoli (top 5 news)
- **Minimo:** 1 articolo
- **Massimo:** 100 articoli

### Validazione
- Il sistema rifiuta valori ≤ 0
- Il sistema rifiuta valori non numerici
- Messaggi di errore chiari in caso di input non valido

## Test

### Test Automatici
**File:** `test_max_articles_feature.py`

Test suite completa che verifica:
1. ✅ Valore predefinito (5)
2. ✅ Impostazione di un nuovo valore
3. ✅ Persistenza del valore nel database
4. ✅ Rifiuto di valori non validi (0)
5. ✅ Rifiuto di valori negativi
6. ✅ Ripristino del valore predefinito

**Esecuzione:**
```bash
python test_max_articles_feature.py
```

### Test Manuali
1. Avviare l'applicazione
2. Navigare alla Dashboard
3. Modificare il valore "Max Articles per Newsletter"
4. Generare una newsletter
5. Verificare che il PDF contenga il numero corretto di articoli

## Compatibilità

### Database Esistenti
- La migrazione è **retrocompatibile**
- I database esistenti vengono aggiornati automaticamente
- Il valore predefinito (5) viene applicato ai database esistenti

### Docker
- Nessuna modifica richiesta al Dockerfile o docker-compose.yml
- La funzionalità è disponibile immediatamente dopo il rebuild

## Logging

Il sistema logga le seguenti informazioni:
```
Configuration: ... max_articles=5
Limiting articles from 25 to top 5
Using 5 articles for newsletter
Max articles per newsletter set to: 10
```

## Esempi d'Uso

### Scenario 1: Newsletter Breve (Top 3)
```
Configurazione: max_articles = 3
Risultato: PDF con le 3 notizie più rilevanti
```

### Scenario 2: Newsletter Standard (Top 5) - Default
```
Configurazione: max_articles = 5 (default)
Risultato: PDF con le 5 notizie più rilevanti
```

### Scenario 3: Newsletter Completa (Top 20)
```
Configurazione: max_articles = 20
Risultato: PDF con le 20 notizie più rilevanti
```

## Benefici

1. **Flessibilità:** Gli utenti possono personalizzare la lunghezza della newsletter
2. **Performance:** Limitare gli articoli riduce il tempo di generazione del PDF
3. **Leggibilità:** Newsletter più brevi sono più facili da leggere
4. **Controllo:** Gli amministratori hanno pieno controllo sul contenuto

## Note Tecniche

### Ordine degli Articoli
Gli articoli sono già ordinati per:
1. Rilevanza (basata sui macro arguments)
2. Recency (articoli più recenti prima)

Il sistema seleziona i primi N articoli da questa lista ordinata, garantendo che vengano incluse le notizie più rilevanti e recenti.

### Persistenza
Il valore è memorizzato nella tabella `system_config` e persiste tra:
- Riavvii dell'applicazione
- Riavvii del container Docker
- Generazioni multiple di newsletter

## Troubleshooting

### Problema: Il valore non viene salvato
**Soluzione:** Verificare i permessi del database e i log dell'applicazione

### Problema: Il PDF contiene più articoli del configurato
**Soluzione:** Verificare che la configurazione sia stata salvata correttamente e riavviare la generazione

### Problema: Errore durante la migrazione
**Soluzione:** Eseguire manualmente lo script di migrazione e verificare i log

## Prossimi Passi

Possibili miglioramenti futuri:
- Configurazione diversa per generazione manuale vs automatica
- Limite per categoria/topic
- Configurazione via variabile d'ambiente
- Interfaccia per visualizzare l'anteprima prima della generazione

---

**Versione:** 1.0  
**Data:** 20 Novembre 2025  
**Autore:** Kiro AI Assistant
