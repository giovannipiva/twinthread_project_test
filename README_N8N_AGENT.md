# 🤖 HVAC Alarm Analyzer - n8n AI Agent

## 📖 Panoramica

Agente AI automatico per analisi allarmi HVAC nei datacenter, costruito con **n8n**, **Pinecone RAG**, e **Claude AI**.

### 🎯 Cosa Fa l'Agente

1. ✅ **Estrae allarmi** Twinthread delle ultime 12 ore
2. ✅ **Filtra allarmi HVAC/Cooling** (AC, Chiller, Temperature)
3. ✅ **Identifica macchina** da nome allarme (DFW-1-3C2-Cont-HVAC-AC-3)
4. ✅ **Scarica dati** della macchina (ultime 5 ore di temperature)
5. ✅ **Consulta manuali** e workorder tramite RAG
6. ✅ **Analizza con Claude** trend, cause, e soluzioni
7. ✅ **Genera report HTML** con raccomandazioni
8. ✅ **Esegue automaticamente** ogni 12 ore

---

## 📁 File Generati

```
twinthread_project_test with CLAUDE/
├── n8n-workflow-setup-knowledge-base.json    # Setup iniziale (run 1 volta)
├── n8n-workflow-hvac-alarm-analyzer.json     # Workflow principale (auto ogni 12h)
├── test_pinecone_assistant.py                # Test script Python
├── GUIDA_SETUP_N8N.md                        # Guida completa setup (LEGGI QUESTA!)
├── README_N8N_AGENT.md                       # Questo file
├── Manuali e WO/                             # 12 PDF (manuali BARD + workorder)
└── extract_datapoints.py                     # Script esistente (riusato)
```

---

## 🚀 Quick Start (3 Steps)

### **Step 1: Test Pinecone Assistant**

```bash
cd "C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE"

# Modifica file e inserisci API key
notepad test_pinecone_assistant.py

# Esegui test
python test_pinecone_assistant.py
```

**Output atteso:**
```
✅ Basic Query .................... PASSED
✅ Contextual Query ............... PASSED

🎉 All tests passed!
```

---

### **Step 2: Import Workflows in n8n**

1. Apri n8n (https://app.n8n.cloud o self-hosted)
2. **Import** → Seleziona `n8n-workflow-setup-knowledge-base.json`
3. **Import** → Seleziona `n8n-workflow-hvac-alarm-analyzer.json`
4. **Credentials** → Aggiungi Pinecone API key
5. **Credentials** → (Opzionale) Aggiungi credenziali Twinthread

---

### **Step 3: Setup Knowledge Base**

1. Apri workflow **"HVAC Knowledge Base Setup"**
2. Verifica path manuali: `C:\Users\sesa461947\...\Manuali e WO`
3. Click **"Execute Workflow"**
4. Attendi caricamento 12 PDF (~3 min)
5. ✅ Verifica su Pinecone che documenti siano caricati

---

## 🎨 Architettura Agente

```
┌─────────────────────────────────────────────────────────────────┐
│                    n8n HVAC ALARM ANALYZER                      │
└─────────────────────────────────────────────────────────────────┘

[Schedule: Every 12h]
        ↓
[Python Script: Extract Alarms] ← extract_datapoints.py
        ↓
[Read CSV → Parse → Filter HVAC]
        ↓
[Split in Batches] → Loop per ogni allarme:
        ↓
    ┌───────────────────────────────────────────┐
    │  [1] Parse Machine Name                   │
    │      (DFW-1-3C2-Cont-HVAC-AC-3)          │
    │                                            │
    │  [2] Get Twinthread Token                 │
    │      (OAuth password grant)               │
    │                                            │
    │  [3] Fetch Machine Datapoints             │
    │      (Ultime 5h temperature)              │
    │                                            │
    │  [4] Query Pinecone RAG                   │
    │      (Consulta manuali + workorder)       │
    │                                            │
    │  [5] Claude Analysis                      │
    │      (Trend + Cause + Soluzioni)          │
    └───────────────────────────────────────────┘
        ↓
[Aggregate Results]
        ↓
[Generate HTML Report]
        ↓
[Save to File + Send Notifications]
```

---

## 🔑 Credenziali Necessarie

| Servizio | Dove Trovarla | Già Configurata? |
|----------|---------------|------------------|
| **Pinecone API** | https://app.pinecone.io → API Keys | ❌ DA CONFIGURARE |
| **Claude API** | Già nel workflow | ✅ Configurata |
| **OpenAI API** | https://platform.openai.com/api-keys | ⚠️ Opzionale (per embeddings) |
| **Twinthread** | Username/password nel workflow | ✅ Configurata |

---

## 📊 Output dell'Agente

### **Report HTML Generato**

Ogni esecuzione genera: `HVAC_Report_YYYYMMDD_HHMMSS.html`

**Contenuto:**
```html
🔧 HVAC ALARM ANALYSIS REPORT
─────────────────────────────
Generated: 17/01/2026 23:30
Total Alarms: 3

⚠️ Allarme 1: DFW-1-3C2-Cont-HVAC-AC-3
────────────────────────────────────────
Messaggio: High Temperature Alert
Site: DFW | Container: Cont-C2 | Priorità: High
Data: 2026-01-17T20:30:00Z

📊 ANALISI TECNICA
──────────────────
Causa Probabile:
- Filtro aria ostruito (70% probabilità)
- Refrigerante basso (20%)
- Sensore difettoso (10%)

Azioni Immediate:
1. Verifica filtro aria
2. Check livello refrigerante
3. Test sensore temperatura

Follow-Up:
- Manutenzione preventiva entro 48h
- Monitoring temperatura per 24h
- Se persiste → Chiamare tecnico certificato

Urgenza: MEDIA (rispondere entro 24h)
```

---

## 🛠️ Personalizzazioni

### **Cambiare Frequenza Esecuzione**

Nel workflow `HVAC Alarm Analyzer` → nodo **"Every 12 Hours"**:

```json
"rule": {
  "interval": [
    { "field": "hours", "hoursInterval": 6 }  // Ogni 6 ore
  ]
}
```

Opzioni:
- `hoursInterval: 1` → Ogni ora
- `hoursInterval: 24` → Una volta al giorno
- Cron custom: `"0 8 * * *"` → Ogni giorno alle 8:00

---

### **Aggiungere Notifiche Email**

Dopo nodo "Generate HTML Report", aggiungi:

**Nodo: Send Email (Gmail)**
```json
{
  "to": "giovanni.piva@se.com",
  "subject": "HVAC Report - {{ $now.toFormat('dd/MM/yyyy') }}",
  "html": "={{ $('Generate HTML Report').item.json.html }}",
  "attachments": []
}
```

---

### **Integrare Slack**

**Nodo: Slack → Post Message**
```
Channel: #hvac-alerts
Message:
🚨 *HVAC Alarm Report*

Analizzati: {{ $json.alarm_count }} allarmi
Timestamp: {{ $json.timestamp }}

Report: [Allegato]
```

---

### **Aggiungere Meteo**

Dopo "Fetch Machine Datapoints", aggiungi:

**HTTP Request → OpenWeatherMap**
```json
{
  "url": "https://api.openweathermap.org/data/2.5/weather",
  "qs": {
    "q": "{{ $json.site }},US",
    "appid": "YOUR_KEY",
    "units": "metric"
  }
}
```

Poi nel prompt Claude:
```
## METEO ATTUALE
Temperatura esterna: {{ $json.main.temp }}°C
Umidità: {{ $json.main.humidity }}%
```

---

## 🔧 Troubleshooting

### ❌ "No alarms found"

**Causa:** Nessun allarme HVAC nelle ultime 12h (normale se sistema stabile)

**Soluzioni:**
1. Test con finestra temporale più ampia (24h o 48h)
2. Modifica filtro keywords: aggiungi "Chiller", "Cooling Tower", ecc.

---

### ❌ "Pinecone Assistant timeout"

**Causa:** RAG query troppo lenta o endpoint errato

**Soluzioni:**
1. Verifica endpoint URL: `https://prod-1-data.ke.pinecone.io/mcp/assistants/n8n-assistant`
2. Check API key in header Authorization
3. Test con script Python: `python test_pinecone_assistant.py`

---

### ❌ "Python script fails"

**Causa:** Path Python errato o script non eseguibile

**Soluzioni:**
```bash
# Verifica Python installato
where python

# Nel nodo n8n, usa path completo
C:\Python39\python.exe extract_datapoints.py
```

---

### ❌ "Claude API error 401"

**Causa:** API key scaduta o errata

**Soluzioni:**
1. Verifica key su https://console.anthropic.com
2. Rigenera nuova key
3. Aggiorna nel nodo "Claude Analysis"

---

## 📈 Metriche & Monitoring

### **Dashboard n8n**

Vai su **Executions** per vedere:
- ✅ Esecuzioni successful
- ❌ Esecuzioni failed
- ⏱️ Durata media (~2-5 minuti)
- 📊 Numero allarmi processati

### **KPI da Tracciare**

- **Allarmi/giorno**: Media allarmi HVAC per site
- **Tempo risposta**: Da allarme a report generato
- **Accuracy AI**: % raccomandazioni corrette (feedback tecnici)
- **Costi API**: Claude + Pinecone usage/mese

---

## 💰 Stima Costi Mensili

**Scenario: 10 allarmi HVAC/giorno**

| Servizio | Costo/Mese | Note |
|----------|------------|------|
| **n8n Cloud** | $0 o piano esistente | Hai già pagato |
| **Pinecone Free** | $0 | 1GB storage, 100K queries/mese |
| **Claude API** | ~$15-30 | 10 allarmi/day × 2K tokens × $0.003 |
| **OpenAI Embeddings** | ~$2-5 | Solo se usi embeddings custom |
| **TOTALE** | **~$17-35/mese** | Dipende da volume allarmi |

**Per ridurre costi:**
- Usa Claude Haiku per analisi semplici ($0.00025/1K tokens)
- Cache Pinecone responses
- Batch processing allarmi simili

---

## 🎓 Documentazione Tecnica

### **API Endpoints Usati**

| API | Endpoint | Purpose |
|-----|----------|---------|
| Twinthread Auth | `POST /Token` | OAuth token |
| Twinthread Alarms | `POST /api/Search/AlertIndex` | Fetch allarmi |
| Twinthread Data | `POST /api/Asset/TrendData` | Fetch datapoints |
| Pinecone Assistant | `POST /mcp/assistants/{name}` | RAG query |
| Claude API | `POST /v1/messages` | AI analysis |

### **Formato Dati Chiave**

**Allarme JSON:**
```json
{
  "alertId": "12345",
  "message": "DFW-1-3C2-Cont-HVAC-AC-3 High Temp",
  "startTime": "2026-01-17T20:30:00Z",
  "priority": "High",
  "status": "Active"
}
```

**Datapoint JSON:**
```json
{
  "Timestamps": ["2026-01-17T15:00:00Z", ...],
  "Values": [22.5, 24.1, 27.3, ...],
  "PropertyId": 1001
}
```

---

## 🚀 Roadmap

### **v1.0 (Attuale)**
- ✅ Estrazione allarmi automatica
- ✅ RAG su manuali/workorder
- ✅ Analisi Claude
- ✅ Report HTML

### **v1.1 (Prossime 2 settimane)**
- [ ] Notifiche Email/Slack
- [ ] Integrazione meteo
- [ ] Dashboard PowerBI
- [ ] Multi-language support

### **v2.0 (Futuro)**
- [ ] Predictive alerts (ML)
- [ ] Auto-ticketing workorder
- [ ] Mobile app
- [ ] Voice assistant

---

## 📞 Support & Contributing

**Problemi tecnici:**
- n8n Community: https://community.n8n.io
- Pinecone Docs: https://docs.pinecone.io
- Claude API: https://docs.anthropic.com

**Migliorie al workflow:**
1. Fork workflow JSON
2. Testa modifiche
3. Export e condividi

---

## 📝 License & Credits

**Developed by:** Giovanni Piva (Schneider Electric)
**AI Assistant:** Claude 3.5 Sonnet (Anthropic)
**Automation Platform:** n8n
**RAG Platform:** Pinecone
**Data Source:** Twinthread (AVEVA)

**Last Updated:** 17/01/2026

---

## ✅ Checklist Deployment

Prima di andare in produzione:

- [ ] Test `test_pinecone_assistant.py` → ✅ PASSED
- [ ] Workflow "Setup Knowledge Base" eseguito
- [ ] 12 PDF caricati su Pinecone
- [ ] Test manuale workflow principale
- [ ] Report HTML generato correttamente
- [ ] Claude risponde in italiano
- [ ] Schedule trigger attivo (12h)
- [ ] Backup JSON workflow salvato
- [ ] Team notificato del deploy

---

## 🎉 Ready to Go!

Una volta completata la checklist, l'agente è **production-ready**.

**Prossimi step:**
1. Monitor prima esecuzione automatica
2. Review report generati
3. Feedback da tecnici HVAC
4. Iterate e migliora

**Domande?** Consulta `GUIDA_SETUP_N8N.md` per dettagli completi.

---

*"Automating HVAC diagnostics, one alarm at a time."* 🤖❄️
