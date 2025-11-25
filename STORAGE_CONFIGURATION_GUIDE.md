# Guida alla Configurazione dello Storage

## Panoramica

Il sistema Weekly Newsletter offre ora **flessibilità completa** nella gestione dello storage dei PDF generati:

- ✅ **Storage Locale**: Salva PDF sul file system locale
- ✅ **Storage S3**: Carica PDF su AWS S3
- ✅ **Dual Storage**: Combina entrambe le opzioni
- ✅ **Path Configurabile**: Personalizza dove salvare i PDF localmente

---

## Opzioni di Storage

### 1. Storage Locale (Default)

**Vantaggi:**
- ✅ Veloce e immediato
- ✅ Nessun costo cloud
- ✅ Accesso diretto ai file
- ✅ Nessuna configurazione richiesta

**Svantaggi:**
- ❌ Limitato allo spazio disco locale
- ❌ Nessun backup automatico
- ❌ Accessibile solo dal server

**Quando usarlo:**
- Ambiente di sviluppo/test
- Volumi bassi di newsletter
- Quando non serve backup cloud

### 2. Storage S3

**Vantaggi:**
- ✅ Backup automatico nel cloud
- ✅ Durabilità 99.999999999%
- ✅ Accessibile da qualsiasi luogo
- ✅ Scalabilità illimitata
- ✅ Crittografia automatica

**Svantaggi:**
- ❌ Richiede configurazione AWS
- ❌ Costi cloud (minimi)
- ❌ Dipende da connessione internet

**Quando usarlo:**
- Ambiente di produzione
- Backup critico richiesto
- Accesso multi-location

### 3. Dual Storage (Consigliato)

**Vantaggi:**
- ✅ Tutti i vantaggi di entrambi
- ✅ Ridondanza massima
- ✅ Accesso locale veloce + backup cloud

**Svantaggi:**
- ❌ Usa spazio locale E cloud
- ❌ Richiede configurazione S3

**Quando usarlo:**
- Ambiente di produzione
- Massima affidabilità richiesta
- Budget disponibile per S3

### 4. Nessuno Storage

**⚠️ Non Consigliato**

Se entrambe le opzioni sono disabilitate, i PDF non verranno salvati da nessuna parte!

---

## Configurazione Passo-Passo

### Passo 1: Accedere alla Pagina S3 Settings

1. Aprire il browser: `http://localhost:8501`
2. Navigare a "S3 Settings" nella barra laterale

### Passo 2: Configurare Storage Locale

**Abilitare/Disabilitare:**
1. Nella sezione "📁 Local Storage"
2. Attivare/disattivare il toggle "Enable Local Storage"
3. Default: **Abilitato**

**Configurare Path:**
1. Se local storage è abilitato, appare il campo "Local Storage Path"
2. Inserire il path desiderato:
   - `pdfs` (default)
   - `/app/pdfs` (path assoluto)
   - `newsletters/2025` (organizzazione per anno)
   - `output/weekly` (path personalizzato)
3. Cliccare "💾 Update Path"

### Passo 3: Configurare Storage S3

1. Nella sezione "☁️ S3 Upload"
2. Attivare/disattivare il toggle "Enable S3 Upload"
3. Se abilitato, configurare le credenziali AWS (vedi S3_CONFIGURATION_GUIDE.md)

### Passo 4: Verificare Configurazione

Il sistema mostra automaticamente lo stato:

- **Dual Storage**: "ℹ️ PDFs will be saved both locally and uploaded to S3"
- **Local Only**: "ℹ️ PDFs will be saved only to local storage"
- **S3 Only**: "ℹ️ PDFs will be uploaded to S3 only (temporary local file will be deleted)"
- **No Storage**: "⚠️ Warning: Both local storage and S3 upload are disabled. PDFs will not be saved!"

---

## Esempi di Configurazione

### Esempio 1: Sviluppo Locale

```
Local Storage: ✅ Enabled
Local Path: pdfs
S3 Upload: ❌ Disabled
```

**Risultato:** PDF salvati in `./pdfs/newsletter_*.pdf`

### Esempio 2: Produzione con Backup S3

```
Local Storage: ✅ Enabled
Local Path: /app/pdfs
S3 Upload: ✅ Enabled
S3 Bucket: axa-italy-newsletters
S3 Path: newsletters/
```

**Risultato:** 
- PDF salvati localmente in `/app/pdfs/newsletter_*.pdf`
- PDF caricati su `s3://axa-italy-newsletters/newsletters/newsletter_*.pdf`

### Esempio 3: Solo Cloud (S3)

```
Local Storage: ❌ Disabled
S3 Upload: ✅ Enabled
S3 Bucket: axa-italy-newsletters
S3 Path: newsletters/
```

**Risultato:**
- PDF generato temporaneamente
- PDF caricato su S3
- File temporaneo eliminato
- Nessun file locale permanente

### Esempio 4: Organizzazione per Anno

```
Local Storage: ✅ Enabled
Local Path: newsletters/2025
S3 Upload: ✅ Enabled
S3 Bucket: axa-italy-newsletters
S3 Path: newsletters/2025/
```

**Risultato:**
- PDF salvati in `./newsletters/2025/newsletter_*.pdf`
- PDF caricati su `s3://axa-italy-newsletters/newsletters/2025/newsletter_*.pdf`

---

## Path Locali: Best Practices

### Path Relativi vs Assoluti

**Path Relativi** (consigliati):
- `pdfs` → `./pdfs/`
- `newsletters/2025` → `./newsletters/2025/`
- `output/weekly` → `./output/weekly/`

**Path Assoluti**:
- `/app/pdfs` → Path assoluto nel container
- `C:\newsletters` → Path Windows (solo locale)
- `/home/user/pdfs` → Path Linux (solo locale)

### Organizzazione Consigliata

**Per Anno:**
```
newsletters/2025/
newsletters/2026/
```

**Per Anno e Mese:**
```
newsletters/2025/01/
newsletters/2025/02/
```

**Per Tipo:**
```
newsletters/weekly/
newsletters/monthly/
newsletters/special/
```

### Creazione Automatica Directory

Il sistema crea automaticamente le directory se non esistono:
- Se specifichi `newsletters/2025`, la directory verrà creata
- Nessuna configurazione manuale richiesta

---

## Comportamento del Sistema

### Con Local Storage Abilitato

1. Newsletter generata
2. PDF salvato nel path configurato
3. Se S3 abilitato, PDF caricato su S3
4. PDF rimane sul file system locale

### Con Solo S3 Abilitato

1. Newsletter generata
2. PDF salvato temporaneamente
3. PDF caricato su S3
4. **File temporaneo eliminato automaticamente**
5. Nessun file locale permanente

### Con Dual Storage

1. Newsletter generata
2. PDF salvato nel path locale configurato
3. PDF caricato su S3
4. PDF disponibile sia localmente che su S3

### Con Nessuno Storage

1. Newsletter generata
2. **Errore**: "PDF generation skipped: both local storage and S3 upload are disabled"
3. Nessun PDF salvato
4. Generazione fallisce

---

## Migrazione Database

Per aggiungere i nuovi campi al database esistente:

```bash
python migrate_add_local_storage_config.py
```

**Output atteso:**
```
Adding local_storage_enabled column to system_config...
✅ local_storage_enabled column added (default: enabled)
Adding local_storage_path column to system_config...
✅ local_storage_path column added (default: 'pdfs')

✅ Migration successful!
```

---

## Test

### Test Automatici

```bash
python test_local_storage_config.py
```

**Test eseguiti:**
- ✅ Enable/disable local storage
- ✅ Configure storage path
- ✅ Path validation
- ✅ Storage combinations (local, S3, dual, none)

### Test Manuale

1. **Test Local Storage:**
   - Abilitare local storage
   - Disabilitare S3
   - Generare newsletter
   - Verificare file in path locale

2. **Test S3 Only:**
   - Disabilitare local storage
   - Abilitare S3
   - Generare newsletter
   - Verificare upload su S3
   - Verificare che non ci siano file locali

3. **Test Dual Storage:**
   - Abilitare entrambi
   - Generare newsletter
   - Verificare file locale E su S3

---

## Troubleshooting

### Problema: PDF non salvato localmente

**Causa:** Local storage disabilitato

**Soluzione:**
1. Andare a S3 Settings
2. Abilitare "Enable Local Storage"
3. Rigenerare newsletter

### Problema: Directory non trovata

**Causa:** Path non valido o permessi insufficienti

**Soluzione:**
1. Verificare che il path sia corretto
2. Verificare permessi di scrittura
3. Usare path relativi invece di assoluti
4. Il sistema crea automaticamente directory mancanti

### Problema: File temporaneo non eliminato

**Causa:** Errore durante eliminazione (S3 only mode)

**Soluzione:**
- Il file rimarrà temporaneamente
- Verrà sovrascritto alla prossima generazione
- Nessun impatto sulla funzionalità

### Problema: Entrambi storage disabilitati

**Causa:** Configurazione errata

**Soluzione:**
1. Abilitare almeno uno storage
2. Consigliato: abilitare local storage
3. Il sistema mostra warning se entrambi disabilitati

---

## Variabili d'Ambiente

### PDF_OUTPUT_PATH (Opzionale)

Puoi configurare il path di default tramite variabile d'ambiente:

```bash
# .env file
PDF_OUTPUT_PATH=/app/pdfs
```

**Nota:** La configurazione UI ha precedenza sulla variabile d'ambiente.

---

## Confronto Storage

| Feature | Local | S3 | Dual |
|---------|-------|-----|------|
| **Velocità** | ⚡⚡⚡ | ⚡⚡ | ⚡⚡ |
| **Costo** | Gratuito | ~$0.05/anno | ~$0.05/anno |
| **Backup** | ❌ | ✅ | ✅ |
| **Accessibilità** | Locale | Globale | Entrambi |
| **Configurazione** | Nessuna | AWS | AWS |
| **Durabilità** | Dipende | 99.999999999% | Massima |
| **Spazio** | Limitato | Illimitato | Entrambi |

---

## Raccomandazioni

### Ambiente di Sviluppo
```
✅ Local Storage: Enabled
❌ S3 Upload: Disabled
Path: pdfs
```

### Ambiente di Test
```
✅ Local Storage: Enabled
✅ S3 Upload: Enabled (bucket di test)
Path: pdfs
```

### Ambiente di Produzione
```
✅ Local Storage: Enabled
✅ S3 Upload: Enabled
Path: /app/pdfs
S3 Bucket: axa-italy-newsletters-prod
```

---

## Domande Frequenti

### Q: Posso cambiare il path mentre il sistema è in esecuzione?
**A:** Sì, il path può essere cambiato in qualsiasi momento dalla pagina S3 Settings.

### Q: Cosa succede ai PDF esistenti se cambio il path?
**A:** I PDF esistenti rimangono nel vecchio path. I nuovi PDF verranno salvati nel nuovo path.

### Q: Posso usare path diversi per locale e S3?
**A:** Sì, il path locale e il path S3 sono configurati separatamente.

### Q: Il sistema crea automaticamente le directory?
**A:** Sì, se il path non esiste, viene creato automaticamente.

### Q: Posso disabilitare entrambi gli storage?
**A:** Tecnicamente sì, ma non è consigliato. Il sistema mostrerà un warning e la generazione fallirà.

### Q: Come faccio a migrare da local a S3?
**A:** 
1. Configurare S3
2. Abilitare S3 upload
3. Generare nuove newsletter (verranno caricate su S3)
4. Opzionalmente, caricare manualmente i PDF vecchi su S3
5. Disabilitare local storage se desiderato

---

## Supporto

Per ulteriori informazioni:
- **Configurazione S3:** `S3_CONFIGURATION_GUIDE.md`
- **Test:** `test_local_storage_config.py`
- **Migrazione:** `migrate_add_local_storage_config.py`

---

**Versione:** 1.3  
**Data:** 22 Novembre 2025  
**Feature:** Configurable Storage Options
