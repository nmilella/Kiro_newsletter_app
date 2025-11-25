# Configurazione del Numero di Articoli per Newsletter

## Come Configurare

### Passo 1: Accedere alla Dashboard
1. Avviare l'applicazione (Docker o locale)
2. Aprire il browser all'indirizzo: `http://localhost:8501`
3. Cliccare su **"Dashboard"** nella barra laterale

### Passo 2: Configurare il Numero Massimo di Articoli
1. Nella sezione **"🚀 Manual Generation"**, trovare il campo:
   ```
   📊 Max Articles per Newsletter
   ```
2. Inserire il numero desiderato di articoli (da 1 a 100)
3. Il valore viene salvato automaticamente
4. Apparirà un messaggio di conferma: ✅ Max articles updated to X

### Passo 3: Generare la Newsletter
1. Cliccare sul pulsante **"📰 Generate Newsletter"**
2. Il sistema utilizzerà il numero configurato di articoli
3. Il PDF generato conterrà solo le top N notizie più rilevanti

## Valori Consigliati

| Tipo Newsletter | Articoli Consigliati | Descrizione |
|----------------|---------------------|-------------|
| **Breve** | 3-5 | Ideale per aggiornamenti rapidi |
| **Standard** | 5-10 | Bilanciamento tra contenuto e leggibilità |
| **Completa** | 15-20 | Per rassegne approfondite |
| **Estesa** | 20+ | Per archivi o rassegne complete |

## Valore Predefinito

**Default: 5 articoli** (Top 5 News)

Questo è il valore ottimale per la maggior parte degli utenti, fornendo:
- ✅ Contenuto sufficiente senza sovraccaricare
- ✅ Tempo di lettura ragionevole (5-10 minuti)
- ✅ Le notizie più rilevanti e recenti

## Esempi Pratici

### Esempio 1: Newsletter Quotidiana Breve
```
Configurazione: 3 articoli
Uso: Aggiornamenti giornalieri rapidi per il team
Tempo di lettura: ~3-5 minuti
```

### Esempio 2: Newsletter Settimanale Standard
```
Configurazione: 5 articoli (default)
Uso: Rassegna settimanale per tutti i dipendenti
Tempo di lettura: ~5-10 minuti
```

### Esempio 3: Newsletter Mensile Completa
```
Configurazione: 20 articoli
Uso: Rassegna mensile approfondita
Tempo di lettura: ~20-30 minuti
```

## Come Funziona

1. **Fetch delle Notizie**: Il sistema recupera tutte le notizie disponibili dalle API configurate
2. **Ordinamento**: Gli articoli vengono ordinati per:
   - Rilevanza (basata sui macro arguments)
   - Recency (articoli più recenti prima)
3. **Selezione**: Vengono selezionati solo i primi N articoli
4. **Generazione PDF**: Il PDF viene creato con gli articoli selezionati

## Verifica della Configurazione

Per verificare il valore attualmente configurato:
1. Aprire la Dashboard
2. Il campo "Max Articles per Newsletter" mostra il valore corrente
3. Oppure, controllare i log durante la generazione:
   ```
   Configuration: ... max_articles=5
   Using 5 articles for newsletter
   ```

## Domande Frequenti

### Q: Posso cambiare il valore durante la generazione?
**A:** Sì, puoi modificare il valore in qualsiasi momento. Il nuovo valore verrà utilizzato per la prossima generazione.

### Q: Il valore viene mantenuto dopo il riavvio?
**A:** Sì, il valore è salvato nel database e persiste tra i riavvii dell'applicazione e del container Docker.

### Q: Cosa succede se imposto un valore troppo alto?
**A:** Il sistema utilizzerà tutti gli articoli disponibili se il numero configurato è superiore agli articoli recuperati dalle API.

### Q: Posso impostare valori diversi per generazione manuale e automatica?
**A:** Attualmente no, ma questa funzionalità potrebbe essere aggiunta in futuro.

### Q: Qual è il numero minimo e massimo di articoli?
**A:** 
- **Minimo:** 1 articolo
- **Massimo:** 100 articoli
- **Consigliato:** 5-10 articoli

## Troubleshooting

### Problema: Il valore non viene salvato
**Causa:** Possibili problemi di permessi del database  
**Soluzione:** 
1. Verificare i permessi della cartella `data/`
2. Controllare i log dell'applicazione
3. Riavviare il container Docker

### Problema: Il PDF contiene più articoli del configurato
**Causa:** La configurazione potrebbe non essere stata applicata  
**Soluzione:**
1. Verificare che il valore sia stato salvato (messaggio di conferma)
2. Ricaricare la pagina Dashboard
3. Rigenerare la newsletter

### Problema: Errore "Invalid max_articles value"
**Causa:** Tentativo di impostare un valore ≤ 0  
**Soluzione:** Inserire un valore tra 1 e 100

## Supporto

Per ulteriori informazioni o supporto:
- Consultare la documentazione completa in `FEATURE_MAX_ARTICLES.md`
- Verificare i log dell'applicazione
- Controllare lo stato del database

---

**Nota:** Questa funzionalità è disponibile dalla versione 1.1 del Weekly Newsletter System.
