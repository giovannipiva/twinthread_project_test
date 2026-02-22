# 🚀 Guida Setup n8n - HVAC Alarm Analyzer

## 📋 Panoramica

Hai ora **2 workflow n8n** pronti per l'import:

1. **`n8n-workflow-setup-knowledge-base.json`** (Setup iniziale - una volta sola)
2. **`n8n-workflow-hvac-alarm-analyzer.json`** (Workflow principale - automatico ogni 12h)

---

## ⚡ Quick Start (30 minuti)

### **Step 1: Importa i Workflow in n8n**

1. Apri n8n (https://app.n8n.cloud o tua istanza self-hosted)
2. Click su **"Workflows"** nella sidebar
3. Click **"Import from File"** (o pulsante con icona upload)
4. Seleziona `n8n-workflow-setup-knowledge-base.json`
5. Ripeti per `n8n-workflow-hvac-alarm-analyzer.json`

---

### **Step 2: Configura Credenziali**

#### **A) Pinecone API Key**

1. Vai su [Pinecone Console](https://app.pinecone.io)
2. Sidebar: **"API Keys"**
3. Copia la tua API key

**In n8n:**
- Vai su **Settings → Credentials**
- Click **"Add Credential"**
- Cerca **"Pinecone API"**
- Incolla la key
- Nome: `Pinecone - n8n Assistant`
- **Save**

#### **B) Claude API** (già configurata nel workflow)

✅ La tua key è già inserita nel workflow:
```
YOUR_ANTHROPIC_API_KEY_HERE
```

#### **C) OpenAI API** (opzionale - per embeddings)

Se vuoi usare embeddings OpenAI invece di quelli Pinecone:
1. Vai su [OpenAI Platform](https://platform.openai.com/api-keys)
2. Crea nuova key
3. In n8n: Credentials → Add → OpenAI
4. Incolla key

---

### **Step 3: Setup Knowledge Base (Una Volta Sola)**

1. Apri il workflow **"HVAC Knowledge Base Setup"**
2. **IMPORTANTE**: Verifica che il path dei manuali sia corretto nel nodo **"Read Manuals PDFs"**:
   ```
   C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE\Manuali e WO
   ```
3. Click sul nodo **"Upload to Pinecone Assistant"**
4. **MODIFICA L'URL** se necessario (usa l'endpoint corretto dell'Assistant)
5. Click **"Execute Workflow"** (pulsante play in alto)
6. Attendi che carichi tutti i 12 PDF (~2-3 minuti)
7. Verifica su Pinecone che i documenti siano stati caricati

**Output atteso:**
```
✅ Uploaded 12 documents to Pinecone Assistant
```

---

### **Step 4: Configura Workflow Principale**

Apri il workflow **"HVAC Alarm Analyzer"**

#### **Nodo "Every 12 Hours"** (Trigger)
- ✅ Già configurato per eseguire ogni 12 ore
- Se vuoi test manuali: aggiungi un **"Manual Trigger"** parallelo

#### **Nodo "Get Twinthread Token"** (Autenticazione)
- ✅ Username e password già configurati
- ⚠️ **ATTENZIONE**: Password in chiaro nel workflow
- **Consiglio**: Crea una credenziale n8n:
  1. Settings → Credentials → Add → "HTTP Header Auth"
  2. Header Name: `Authorization`
  3. Header Value: `Bearer YOUR_TOKEN`
  4. Save come `Twinthread Auth`

#### **Nodo "Query Pinecone RAG"**
- ⚠️ **DEVI MODIFICARE** la Bearer key:
  - Apri il nodo
  - Header `Authorization`: metti la tua Pinecone API key
  - Oppure usa credenziali n8n

#### **Nodo "Claude Analysis"**
- ✅ API key già configurata
- Usa modello `claude-3-5-sonnet-20241022`
- Max tokens: 2048

---

### **Step 5: Test del Workflow**

#### **Test Manuale:**

1. Nel workflow principale, aggiungi un **"Manual Trigger"** node
2. Collegalo al nodo **"Initialize Variables"**
3. Click **"Execute Node"** sul Manual Trigger
4. Osserva l'esecuzione nodo per nodo
5. Verifica output di ogni nodo

#### **Cosa Aspettarsi:**

**Nodo "Extract Last 12h Alarms":**
- Output: File CSV nella cartella progetto
- Tempo: ~10-30 secondi

**Nodo "Filter HVAC Alarms":**
- Output: Solo allarmi contenenti "HVAC", "AC-", "Cooling", ecc.
- Se nessun allarme → Workflow termina

**Nodo "Parse Machine Name":**
- Output: JSON con campi parsed (site, machine, container)
- Esempio:
  ```json
  {
    "site": "DFW",
    "building": "1",
    "datahall": "3",
    "container": "Cont-C2",
    "machine": "AC-3",
    "fullMachineName": "DFW-1-3C2-Cont-HVAC-AC-3"
  }
  ```

**Nodo "Fetch Machine Datapoints":**
- Output: Array di timestamp + valori (ultime 5 ore)
- MaxPoints: 300 (circa 1 punto al minuto)

**Nodo "Query Pinecone RAG":**
- Output: Risposta dell'Assistant con contesto da manuali/WO
- Tempo: ~3-5 secondi

**Nodo "Claude Analysis":**
- Output: Analisi completa in italiano
- Tempo: ~5-10 secondi

**Nodo "Generate HTML Report":**
- Output: HTML formattato con tutte le analisi
- File salvato: `HVAC_Report_TIMESTAMP.html`

---

## 🔧 Troubleshooting

### **Problema: "Authentication failed" su Twinthread**

**Soluzione:**
1. Verifica che username/password siano corretti
2. Controlla proxy settings (http://127.0.0.1:9000)
3. Test con Postman/Insomnia prima

### **Problema: "No alarms found"**

**Cause possibili:**
- Nessun allarme HVAC nelle ultime 12h (normale)
- Filtro troppo restrittivo

**Soluzione:**
- Modifica filtro in nodo "Filter HVAC Alarms"
- Aggiungi più keywords: "Temperature", "Chiller", ecc.

### **Problema: Pinecone Assistant non risponde**

**Soluzione:**
1. Verifica API key in header
2. Controlla endpoint URL:
   ```
   https://prod-1-data.ke.pinecone.io/mcp/assistants/n8n-assistant
   ```
3. Testa con curl:
   ```bash
   curl -X POST https://prod-1-data.ke.pinecone.io/mcp/assistants/n8n-assistant \
     -H "Authorization: Bearer YOUR_KEY" \
     -H "Content-Type: application/json" \
     -d '{"messages":[{"role":"user","content":"Test"}]}'
   ```

### **Problema: Script Python non esegue**

**Soluzione:**
1. Verifica path Python:
   ```bash
   where python
   ```
2. Nel nodo "Execute Command", usa path completo:
   ```
   C:\Python\python.exe extract_datapoints.py
   ```
3. Verifica che script abbia permessi esecuzione

### **Problema: CSV non viene letto**

**Soluzione:**
1. Controlla che file `alarms_*.csv` esista nella cartella
2. Path assoluto corretto?
3. Windows: usa doppi backslash `\\` o forward slash `/`

---

## 🎨 Personalizzazioni Avanzate

### **1. Aggiungere Weather API**

Dopo il nodo "Fetch Machine Datapoints", aggiungi:

**HTTP Request Node:**
```json
{
  "method": "GET",
  "url": "https://api.openweathermap.org/data/2.5/weather",
  "qs": {
    "q": "={{ $json.site }},US",
    "appid": "YOUR_OPENWEATHER_KEY",
    "units": "metric"
  }
}
```

Poi nel prompt Claude aggiungi:
```
## METEO ATTUALE
{{ $('Get Weather').item.json }}
```

### **2. Notifiche Email**

Aggiungi nodo **"Send Email"** dopo "Generate HTML Report":

```json
{
  "toEmail": "giovanni.piva@se.com",
  "subject": "HVAC Alarm Report - {{ $now.toFormat('dd/MM/yyyy HH:mm') }}",
  "text": "Report allegato",
  "attachments": [
    {
      "name": "report.html",
      "data": "={{ $('Generate HTML Report').item.json.html }}"
    }
  ]
}
```

### **3. Slack/Teams Integration**

**Per Slack:**
1. Aggiungi nodo **"Slack"**
2. Type: "Post Message"
3. Channel: `#hvac-alerts`
4. Message:
   ```
   :warning: *HVAC Alarm Report*

   Allarmi analizzati: {{ $json.alarm_count }}
   Timestamp: {{ $json.timestamp }}

   Report: [Link o allegato]
   ```

### **4. Database Storage**

Aggiungi nodo **"Postgres"** o **"MySQL"** per storicizzare:

```sql
INSERT INTO hvac_alarms (
  timestamp,
  machine,
  site,
  message,
  analysis,
  priority
) VALUES (
  '{{ $json.timestamp }}',
  '{{ $json.fullMachineName }}',
  '{{ $json.site }}',
  '{{ $json.message }}',
  '{{ $json.analysis }}',
  '{{ $json.priority }}'
)
```

---

## 📊 Monitoring & Analytics

### **Dashboard n8n**

1. Vai su **Executions** nella sidebar
2. Vedi storico esecuzioni workflow
3. Click su esecuzione → dettaglio nodo per nodo
4. Export CSV per analisi

### **Metriche da Tracciare**

- Numero allarmi HVAC per sito
- Tempo medio risoluzione
- Macchine con più allarmi
- Efficacia suggerimenti AI

---

## 🔐 Security Best Practices

### **1. Non Mettere Credenziali in Chiaro**

❌ **Male:**
```json
"password": "Lapolapo79!"
```

✅ **Bene:**
```json
"authentication": "predefinedCredentialType",
"nodeCredentialType": "twinThreadApi"
```

### **2. Usa Environment Variables**

In n8n self-hosted:
```bash
export TWINTHREAD_PASSWORD="Lapolapo79!"
export CLAUDE_API_KEY="sk-ant-..."
```

Nel workflow:
```
={{ $env.TWINTHREAD_PASSWORD }}
```

### **3. Rotate API Keys**

- Claude API key: ogni 90 giorni
- Pinecone: ogni 180 giorni
- Twinthread: password policy aziendale

---

## 📈 Ottimizzazioni

### **Ridurre Costi API**

1. **Batch processing**: Aggrega allarmi simili
2. **Caching**: Salva analisi recenti, riusa se identiche
3. **Smart filtering**: Analizza solo allarmi high-priority
4. **Usa Haiku**: Per analisi semplici, usa Claude Haiku (più economico)

### **Velocizzare Esecuzione**

1. **Parallel requests**: Split in batches, fetch datapoints in parallelo
2. **Reduce MaxPoints**: Da 300 a 100 punti (meno dati)
3. **Cache Twinthread token**: Riusa per 1 ora

---

## 🎯 Roadmap Future

### **v2.0 Features:**
- [ ] Multi-site correlation (allarmi correlati cross-site)
- [ ] Predictive alerts (ML su trend storici)
- [ ] Auto-ticketing (crea workorder automatici)
- [ ] WhatsApp notifications
- [ ] Mobile app companion

### **v3.0 Features:**
- [ ] Real-time monitoring (webhook-based)
- [ ] Digital twin integration
- [ ] AR overlay per tecnici on-site
- [ ] Voice assistant integration

---

## 📞 Support

**Problemi tecnici:**
1. Check n8n community forum: https://community.n8n.io
2. Pinecone docs: https://docs.pinecone.io
3. Claude API docs: https://docs.anthropic.com

**Bug nel workflow:**
- Export workflow JSON ed esaminare logs
- Check n8n execution logs
- Test nodi singolarmente

---

## 🎓 Risorse Utili

- [n8n Documentation](https://docs.n8n.io)
- [LangChain in n8n](https://docs.n8n.io/integrations/langchain/)
- [Pinecone Assistant API](https://docs.pinecone.io/guides/assistant/understanding-assistant)
- [Claude API Reference](https://docs.anthropic.com/claude/reference)

---

## ✅ Checklist Finale

Prima di andare in produzione:

- [ ] Workflow "Setup Knowledge Base" eseguito con successo
- [ ] Tutti i 12 PDF caricati su Pinecone
- [ ] Credenziali configurate correttamente
- [ ] Test manuale workflow principale OK
- [ ] Output HTML generato correttamente
- [ ] Claude restituisce analisi in italiano
- [ ] Schedule trigger attivo (ogni 12h)
- [ ] Notification endpoint configurato (email/Slack)
- [ ] Backup workflow JSON salvato
- [ ] Documentazione letta e compresa

---

## 🚀 Vai Live!

Una volta completata la checklist:

1. **Attiva il workflow** (toggle in alto a destra)
2. **Monitor prima esecuzione** (dopo 12h o trigger manuale)
3. **Verifica report HTML** generato
4. **Controlla notifiche** arrivate
5. **Itera e migliora** basandoti sui risultati

---

**Buon lavoro! 🎉**

*Generated by Claude Code - 17/01/2026*
