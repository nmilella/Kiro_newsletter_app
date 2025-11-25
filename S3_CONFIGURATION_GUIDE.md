## Guida alla Configurazione AWS S3

## Panoramica

Il sistema Weekly Newsletter supporta ora il caricamento automatico dei PDF generati su AWS S3 (Simple Storage Service). Questa funzionalità fornisce:

- ✅ **Backup automatico** dei PDF nel cloud
- ✅ **Accessibilità** da qualsiasi luogo
- ✅ **Durabilità** 99.999999999% (11 9's)
- ✅ **Sicurezza** con crittografia server-side (AES-256)
- ✅ **Scalabilità** illimitata

---

## Prerequisiti

### 1. Account AWS
- Account AWS attivo
- Accesso alla console AWS: https://console.aws.amazon.com

### 2. Bucket S3
- Bucket S3 creato nella regione desiderata
- Nome bucket univoco a livello globale

### 3. Credenziali IAM
- AWS Access Key ID
- AWS Secret Access Key
- Permessi S3 appropriati

---

## Configurazione Passo-Passo

### Passo 1: Creare un Bucket S3

1. **Accedere alla Console AWS**
   - Vai su https://console.aws.amazon.com
   - Accedi con le tue credenziali

2. **Navigare a S3**
   - Cerca "S3" nella barra di ricerca
   - Clicca su "S3" nei risultati

3. **Creare un Nuovo Bucket**
   - Clicca su "Create bucket"
   - **Bucket name**: `axa-italy-newsletters` (o nome a tua scelta)
   - **AWS Region**: `EU (Milan) eu-south-1` (consigliato per l'Italia)
   - **Block Public Access**: Mantieni tutte le opzioni selezionate (sicurezza)
   - **Bucket Versioning**: Opzionale (consigliato per backup)
   - **Encryption**: Abilita "Server-side encryption" con SSE-S3
   - Clicca su "Create bucket"

### Passo 2: Creare un Utente IAM

1. **Navigare a IAM**
   - Cerca "IAM" nella barra di ricerca
   - Clicca su "IAM" nei risultati

2. **Creare un Nuovo Utente**
   - Nel menu laterale, clicca su "Users"
   - Clicca su "Create user"
   - **User name**: `newsletter-system-s3`
   - Clicca su "Next"

3. **Assegnare Permessi**
   - Seleziona "Attach policies directly"
   - Cerca e seleziona `AmazonS3FullAccess` (o crea una policy personalizzata)
   - Clicca su "Next"
   - Clicca su "Create user"

### Passo 3: Creare Access Key

1. **Selezionare l'Utente Creato**
   - Clicca sull'utente `newsletter-system-s3`

2. **Creare Access Key**
   - Vai alla tab "Security credentials"
   - Scorri fino a "Access keys"
   - Clicca su "Create access key"
   - Seleziona "Application running outside AWS"
   - Clicca su "Next"
   - (Opzionale) Aggiungi una descrizione
   - Clicca su "Create access key"

3. **Salvare le Credenziali**
   - **Access key ID**: Copia e salva (es. `AKIAIOSFODNN7EXAMPLE`)
   - **Secret access key**: Copia e salva (es. `wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY`)
   - ⚠️ **IMPORTANTE**: Questa è l'unica volta che puoi vedere la Secret Access Key!
   - Clicca su "Download .csv file" per sicurezza
   - Clicca su "Done"

### Passo 4: Configurare nel Sistema

1. **Accedere all'Applicazione**
   - Apri il browser: `http://localhost:8501`
   - Naviga alla pagina "S3 Settings" nella barra laterale

2. **Inserire le Credenziali AWS**
   - **AWS Access Key ID**: Incolla l'Access Key ID
   - **AWS Secret Access Key**: Incolla la Secret Access Key
   - **AWS Region**: Seleziona `eu-south-1` (o la regione del tuo bucket)
   - **S3 Bucket Name**: Inserisci il nome del bucket (es. `axa-italy-newsletters`)
   - **S3 Path Prefix**: Inserisci il prefisso del percorso (es. `newsletters/`)

3. **Testare la Connessione**
   - Clicca su "🔍 Test Connection"
   - Verifica che appaia il messaggio: "✅ Successfully connected to S3 bucket"
   - Se ci sono errori, verifica le credenziali e i permessi

4. **Salvare la Configurazione**
   - Clicca su "💾 Save Configuration"
   - Verifica il messaggio di conferma

5. **Abilitare l'Upload S3**
   - Attiva il toggle "Enable S3 Upload"
   - Verifica che lo stato sia "Enabled"

---

## Policy IAM Personalizzata (Opzionale)

Per maggiore sicurezza, puoi creare una policy IAM personalizzata con permessi minimi:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "NewsletterS3Upload",
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:PutObjectAcl",
        "s3:GetObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::axa-italy-newsletters/*",
        "arn:aws:s3:::axa-italy-newsletters"
      ]
    }
  ]
}
```

**Come applicare la policy:**
1. In IAM, vai su "Policies"
2. Clicca su "Create policy"
3. Seleziona la tab "JSON"
4. Incolla la policy sopra (sostituisci `axa-italy-newsletters` con il tuo bucket)
5. Clicca su "Next"
6. **Policy name**: `NewsletterS3UploadPolicy`
7. Clicca su "Create policy"
8. Assegna questa policy all'utente IAM invece di `AmazonS3FullAccess`

---

## Struttura dei File in S3

I PDF vengono caricati con la seguente struttura:

```
s3://axa-italy-newsletters/
└── newsletters/
    ├── newsletter_20251122_143052.pdf
    ├── newsletter_20251122_150230.pdf
    └── newsletter_20251123_091545.pdf
```

**Formato del nome file:**
- `newsletter_YYYYMMDD_HHMMSS.pdf`
- Esempio: `newsletter_20251122_143052.pdf`
  - Data: 22 Novembre 2025
  - Ora: 14:30:52

**URL S3:**
- Formato: `s3://bucket-name/path-prefix/filename.pdf`
- Esempio: `s3://axa-italy-newsletters/newsletters/newsletter_20251122_143052.pdf`

**URL HTTPS:**
- Formato: `https://bucket-name.s3.region.amazonaws.com/path-prefix/filename.pdf`
- Esempio: `https://axa-italy-newsletters.s3.eu-south-1.amazonaws.com/newsletters/newsletter_20251122_143052.pdf`

---

## Configurazione Avanzata

### Organizzazione per Anno/Mese

Puoi organizzare i PDF per anno e mese modificando il "S3 Path Prefix":

**Esempi:**
- `newsletters/2025/` - Tutti i PDF del 2025
- `newsletters/2025/11/` - PDF di Novembre 2025
- `pdfs/weekly/2025/` - Organizzazione personalizzata

### Lifecycle Policy (Opzionale)

Per gestire automaticamente i vecchi PDF:

1. Vai al bucket S3 nella console AWS
2. Tab "Management"
3. Clicca su "Create lifecycle rule"
4. **Rule name**: `Archive old newsletters`
5. **Rule scope**: Prefix = `newsletters/`
6. **Lifecycle rule actions**:
   - Transition to Glacier after 90 days (archiviazione economica)
   - Expire after 365 days (eliminazione automatica)
7. Clicca su "Create rule"

### Versioning (Consigliato)

Abilita il versioning per mantenere versioni multiple dei file:

1. Vai al bucket S3
2. Tab "Properties"
3. Sezione "Bucket Versioning"
4. Clicca su "Edit"
5. Seleziona "Enable"
6. Clicca su "Save changes"

---

## Verifica e Test

### Test Manuale

1. **Generare una Newsletter**
   - Vai alla Dashboard
   - Clicca su "📰 Generate Newsletter"
   - Attendi il completamento

2. **Verificare l'Upload**
   - Controlla i log per il messaggio: `PDF uploaded to S3: s3://...`
   - Vai alla console AWS S3
   - Naviga al bucket e verifica la presenza del PDF

3. **Scaricare il PDF da S3**
   - Nella console S3, clicca sul file
   - Clicca su "Download"
   - Apri il PDF per verificare il contenuto

### Test Automatico

Puoi testare la configurazione S3 con questo script:

```python
python -c "
from app.services.config_service import ConfigurationService
from app.services.s3_service import S3UploadService

config_service = ConfigurationService()
s3_config = config_service.get_s3_config()

if s3_config:
    s3_service = S3UploadService(s3_config)
    success, error = s3_service.test_connection()
    print(f'Connection: {'✅ Success' if success else '❌ Failed'}')
    if error:
        print(f'Error: {error}')
else:
    print('❌ S3 not configured')
"
```

---

## Troubleshooting

### Errore: "Bucket does not exist"

**Causa:** Il bucket non esiste o il nome è errato

**Soluzione:**
1. Verifica il nome del bucket nella console AWS
2. Assicurati che il bucket sia nella regione specificata
3. Controlla eventuali errori di battitura

### Errore: "Access denied"

**Causa:** Permessi IAM insufficienti

**Soluzione:**
1. Verifica che l'utente IAM abbia i permessi S3
2. Controlla la policy IAM assegnata
3. Verifica che il bucket non abbia policy che bloccano l'accesso
4. Assicurati che le credenziali siano corrette

### Errore: "Invalid credentials"

**Causa:** Credenziali AWS non valide

**Soluzione:**
1. Verifica Access Key ID e Secret Access Key
2. Controlla che le credenziali non siano state disattivate
3. Assicurati che non ci siano spazi extra
4. Rigenera le credenziali se necessario

### Errore: "Connection timeout"

**Causa:** Problemi di connettività

**Soluzione:**
1. Verifica la connessione internet
2. Controlla firewall/proxy
3. Assicurati che il container Docker abbia accesso a internet
4. Verifica che la porta 443 (HTTPS) non sia bloccata

### Upload Fallisce ma PDF Locale Funziona

**Comportamento Normale:** Il PDF viene sempre salvato localmente prima dell'upload S3

**Soluzione:**
1. Controlla i log per dettagli sull'errore S3
2. Verifica la configurazione S3
3. Testa la connessione dalla pagina S3 Settings
4. Il sistema continuerà a funzionare con solo storage locale

---

## Sicurezza

### Best Practices

1. **Credenziali**
   - ✅ Non condividere mai le credenziali AWS
   - ✅ Usa policy IAM con permessi minimi
   - ✅ Ruota le credenziali regolarmente (ogni 90 giorni)
   - ✅ Le credenziali sono crittografate nel database

2. **Bucket**
   - ✅ Mantieni il bucket privato (Block Public Access)
   - ✅ Abilita la crittografia server-side
   - ✅ Abilita il versioning per protezione da eliminazioni accidentali
   - ✅ Configura lifecycle policies per gestire i costi

3. **Accesso**
   - ✅ Usa IAM roles quando possibile
   - ✅ Abilita MFA per l'account AWS
   - ✅ Monitora l'accesso con CloudTrail
   - ✅ Rivedi regolarmente i permessi

### Crittografia

- **In Transit**: HTTPS (TLS 1.2+)
- **At Rest**: AES-256 (server-side encryption)
- **Credenziali**: Fernet symmetric encryption nel database

---

## Costi AWS S3

### Stima dei Costi

**Assunzioni:**
- 1 newsletter/settimana = 52 PDF/anno
- Dimensione media PDF: 2 MB
- Storage totale: ~100 MB/anno
- Regione: eu-south-1 (Milan)

**Costi Stimati (2025):**
- **Storage**: $0.023/GB/mese × 0.1 GB = $0.002/mese
- **PUT requests**: $0.0047/1000 requests × 52 = $0.0002/anno
- **GET requests**: Trascurabili per uso interno
- **Data transfer**: Gratuito per upload

**Totale Stimato: < $0.05/anno** (praticamente gratuito!)

### Free Tier AWS

AWS offre un free tier per i nuovi account:
- 5 GB di storage S3
- 20,000 GET requests
- 2,000 PUT requests
- 15 GB di data transfer out

Il sistema rientra ampiamente nel free tier.

---

## Monitoraggio

### Log dell'Applicazione

I log mostrano informazioni sull'upload S3:

```
Configuration: ... s3_upload_enabled=True
S3 upload is enabled, uploading PDF...
Uploading newsletter_20251122_143052.pdf to s3://axa-italy-newsletters/newsletters/newsletter_20251122_143052.pdf
Successfully uploaded newsletter_20251122_143052.pdf to S3
PDF uploaded to S3: s3://axa-italy-newsletters/newsletters/newsletter_20251122_143052.pdf
```

### Visualizzare i Log

```bash
# Docker
docker-compose logs -f newsletter | grep -i s3

# Locale
# I log vengono stampati su stdout
```

### Metriche S3 (Console AWS)

1. Vai al bucket S3
2. Tab "Metrics"
3. Visualizza:
   - Numero di oggetti
   - Dimensione totale
   - Requests
   - Data transfer

---

## Domande Frequenti

### Q: I PDF vengono salvati solo su S3 o anche localmente?
**A:** Entrambi! I PDF vengono sempre salvati localmente nella cartella `pdfs/` e poi caricati su S3 se abilitato. Questo garantisce che i PDF siano sempre disponibili anche se S3 non è configurato o l'upload fallisce.

### Q: Cosa succede se l'upload S3 fallisce?
**A:** Il PDF locale rimane disponibile e il sistema continua a funzionare normalmente. L'errore viene loggato per il troubleshooting.

### Q: Posso disabilitare l'upload S3 temporaneamente?
**A:** Sì, basta disattivare il toggle "Enable S3 Upload" nella pagina S3 Settings. La configurazione rimane salvata.

### Q: Come posso cambiare il bucket S3?
**A:** Vai alla pagina S3 Settings, inserisci il nuovo nome del bucket e salva. Testa la connessione prima di abilitare l'upload.

### Q: I PDF vecchi vengono eliminati automaticamente?
**A:** No, i PDF rimangono in S3 indefinitamente a meno che non configuri una lifecycle policy (vedi sezione Configurazione Avanzata).

### Q: Posso usare un bucket S3 esistente?
**A:** Sì, assicurati solo di avere i permessi necessari e che il bucket sia nella regione specificata.

### Q: Le credenziali AWS sono sicure?
**A:** Sì, le credenziali vengono crittografate con Fernet prima di essere salvate nel database. Non vengono mai loggiate o esposte nell'UI.

---

## Supporto

Per ulteriori informazioni o supporto:
- Consulta i log dell'applicazione
- Verifica la configurazione nella pagina S3 Settings
- Testa la connessione con il pulsante "Test Connection"
- Consulta la documentazione AWS S3: https://docs.aws.amazon.com/s3/

---

**Versione:** 1.2  
**Data:** 22 Novembre 2025  
**Feature:** AWS S3 Integration
