# ❓ FAQ - HVAC Alarm Analyzer

## 📚 Table of Contents

- [General Questions](#general-questions)
- [Setup & Installation](#setup--installation)
- [Usage & Operations](#usage--operations)
- [Troubleshooting](#troubleshooting)
- [Cost & Pricing](#cost--pricing)
- [Security & Privacy](#security--privacy)
- [Advanced Topics](#advanced-topics)

---

## General Questions

### **Q: Cosa fa esattamente questo agente?**
**A:** L'agente analizza automaticamente gli allarmi HVAC dai datacenter Twinthread. Ogni 12 ore:
1. Estrae allarmi recenti
2. Filtra solo HVAC/Cooling
3. Identifica la macchina specifica
4. Scarica dati temperatura delle ultime ore
5. Consulta manuali e storico workorder (RAG)
6. Analizza con Claude AI
7. Genera report HTML con raccomandazioni

### **Q: Perché usare n8n invece di Python puro?**
**A:**
- ✅ **Visual workflow**: Più facile da capire e modificare
- ✅ **No server management**: n8n cloud gestisce tutto
- ✅ **Monitoring integrato**: Dashboard execution history
- ✅ **Notifiche native**: Email, Slack, Teams built-in
- ✅ **Non-tecnici possono modificare**: UI drag-and-drop

### **Q: Quanto è accurato l'agente?**
**A:** Dipende dalla qualità dei dati:
- **Manuali completi** → Accuracy ~85-90%
- **Storico workorder ricco** → Accuracy ~80-85%
- **Dati limitati** → Accuracy ~60-70%

L'accuratezza migliora nel tempo man mano che aggiungi più documenti al RAG.

### **Q: Supporta lingue diverse dall'italiano?**
**A:** Sì! Modifica il prompt Claude nel workflow:
```
Rispondi in INGLESE con formato strutturato.
```
O qualsiasi altra lingua supportata da Claude.

---

## Setup & Installation

### **Q: Quali sono i prerequisiti?**
**A:**
- n8n account (cloud o self-hosted)
- Pinecone account (free tier ok)
- Claude API key (Anthropic)
- Credenziali Twinthread
- Python 3.7+ (per script estrazione allarmi)

### **Q: Quanto tempo ci vuole per il setup?**
**A:**
- **Setup base**: 30-45 minuti
- **Con testing completo**: 1-2 ore
- **Con personalizzazioni**: 3-4 ore

### **Q: Posso usare n8n self-hosted invece del cloud?**
**A:** Assolutamente! Il workflow funziona su entrambi. Self-hosted richiede:
- Node.js 18+
- PostgreSQL (per execution history)
- Redis (opzionale, per queue)

Guida: https://docs.n8n.io/hosting/installation/docker/

### **Q: Ho bisogno di competenze di programmazione?**
**A:**
- **No** per import e configurazione base
- **Sì (basic)** per personalizzazioni avanzate (JavaScript nei Code nodes)

---

## Usage & Operations

### **Q: Ogni quanto viene eseguito l'agente?**
**A:** Di default ogni 12 ore. Puoi modificarlo:
- Nel nodo "Schedule Trigger"
- Cambia `hoursInterval` da 12 a qualsiasi valore
- Oppure usa cron: `0 8 * * *` (ogni giorno alle 8:00)

### **Q: Dove vengono salvati i report?**
**A:**
- **File HTML**: Nella cartella progetto (`HVAC_Report_TIMESTAMP.html`)
- **CSV allarmi**: `alarms_TIMESTAMP.csv`
- **Logs n8n**: Dashboard Executions

### **Q: Come aggiungo nuovi manuali al RAG?**
**A:**
1. Copia PDF nella cartella `Manuali e WO`
2. Esegui workflow "Setup Knowledge Base" nuovamente
3. Pinecone aggiornerà automaticamente l'indice

### **Q: Posso filtrare per site specifico (es. solo DFW)?**
**A:** Sì! Nel nodo "Filter HVAC Alarms", aggiungi condizione:
```javascript
$json.message.includes('DFW')
```

### **Q: Come ricevo notifiche real-time?**
**A:** Aggiungi nodo dopo "Generate HTML Report":
- **Email**: Send Email node
- **Slack**: Slack node
- **Teams**: Microsoft Teams node
- **Telegram**: Telegram node

### **Q: Il workflow ha processato 0 allarmi. È normale?**
**A:** Sì, se:
- Nessun allarme HVAC nelle ultime 12h (sistema stabile)
- Filtro troppo restrittivo
- Site/container non hanno avuto problemi

---

## Troubleshooting

### **Q: Errore "Authentication failed" su Twinthread**
**A:** Verifica:
1. Username e password corretti nel workflow
2. Proxy settings: `http://127.0.0.1:9000/`
3. Credenziali non scadute
4. Network connectivity

Test manuale:
```bash
python extract_datapoints.py
```

### **Q: Pinecone risponde "401 Unauthorized"**
**A:**
1. Verifica API key in n8n Credentials
2. Check che key non sia scaduta
3. Testa con script: `python test_pinecone_assistant.py`

### **Q: Claude restituisce risposte generiche (non usa manuali)**
**A:** Cause:
- RAG query non restituisce risultati rilevanti
- Documenti non caricati correttamente
- Query troppo vaga

Soluzioni:
1. Verifica upload documenti su Pinecone
2. Migliora query RAG con più contesto
3. Aumenta `topK` results da 5 a 10

### **Q: Script Python non esegue in n8n**
**A:**
1. Verifica path Python: `where python`
2. Nel nodo Execute Command, usa path assoluto:
   ```
   C:\Python39\python.exe extract_datapoints.py
   ```
3. Check permessi file
4. Test manuale da cmd

### **Q: Workflow timeout dopo 2 minuti**
**A:**
- n8n ha timeout default 120s per nodo
- Aumenta in Settings → Workflow:
  ```json
  "settings": {
    "executionTimeout": 300
  }
  ```

### **Q: CSV parsing error "invalid format"**
**A:**
- Verifica encoding CSV (UTF-8)
- Check delimiter (virgola vs punto e virgola)
- Rimuovi caratteri speciali da header

---

## Cost & Pricing

### **Q: Quanto costa far girare l'agente?**
**A:** Scenario: 10 allarmi HVAC/giorno

| Servizio | Costo/Mese |
|----------|------------|
| n8n Cloud | Piano esistente o $0 (free tier) |
| Pinecone | $0 (free tier: 1GB storage) |
| Claude API | $15-30 (dipende da volume) |
| OpenAI Embeddings | $2-5 (opzionale) |
| **TOTALE** | **~$17-35/mese** |

### **Q: Come ridurre i costi?**
**A:**
1. **Usa Claude Haiku** per analisi semplici ($0.00025/1K tokens vs $0.003)
2. **Cache RAG responses** per 24h
3. **Batch allarmi simili** (analizza in gruppo)
4. **Filtra aggressivamente** (solo allarmi High/Critical)
5. **Riduci frequenza** esecuzione (24h invece di 12h)

### **Q: n8n free tier è sufficiente?**
**A:** Dipende:
- **Free tier**: 20 executions/month
- **Tuo usage**: 60 executions/month (2x/day × 30 days)
- **Conclusione**: Serve piano Starter ($20/month) o self-hosted (gratis)

---

## Security & Privacy

### **Q: Le credenziali sono sicure in n8n?**
**A:**
- n8n cloud: Encrypted at rest (AES-256)
- Self-hosted: Dipende da tua configurazione
- **Best practice**: Usa n8n Credentials (non hardcode in workflow)

### **Q: I dati allarmi sono condivisi con terze parti?**
**A:**
- **Claude AI**: Vede dati per analisi (privacy policy Anthropic)
- **Pinecone**: Storaggio RAG (encrypted)
- **n8n**: Execution logs (controllato da te)

**Suggerimento**: Per dati sensibili, usa Claude self-hosted o modelli locali (Ollama).

### **Q: Come proteggo le API key?**
**A:**
1. Mai commit in Git (usa .gitignore)
2. Usa n8n Credentials invece di hardcode
3. Rotate ogni 90 giorni
4. Monitoring per usage anomalo
5. Principle of least privilege (key con permessi minimi)

### **Q: Compliance GDPR?**
**A:**
- Dati tecnici (temperature, allarmi) → OK
- Dati personali (nomi tecnici?) → Anonimizza
- Storage EU: Pinecone ha region EU
- Claude: USA (anthropic.com privacy policy)

---

## Advanced Topics

### **Q: Posso aggiungere machine learning per predizione?**
**A:** Sì! Roadmap:
1. Storare allarmi + datapoints in database
2. Training model (scikit-learn, TensorFlow)
3. Deploy model come API
4. Integrare in workflow n8n (HTTP Request)

Esempio: Predire allarmi 2h prima che accadano.

### **Q: Come integro con sistema ticketing (ServiceNow, Jira)?**
**A:** Aggiungi nodo dopo "Claude Analysis":
- **Jira**: n8n ha nodo nativo
- **ServiceNow**: HTTP Request node con REST API
- **Auto-assign**: Basato su site/severity

### **Q: Supporta multi-tenancy (più clienti)?**
**A:** Sì, modifica workflow:
1. Aggiungi parametro `clientId`
2. Filter allarmi per client
3. RAG separato per ogni client (namespace Pinecone)
4. Report personalizzati per client

### **Q: Posso usare modelli LLM locali invece di Claude?**
**A:** Sì! Opzioni:
- **Ollama** (Llama 3, Mistral) → Gratis, on-premise
- **LM Studio** → UI-friendly
- **vLLM** → High-performance serving

Modifica nodo "Claude Analysis" con HTTP Request al tuo endpoint locale.

### **Q: Come implemento A/B testing su prompts diversi?**
**A:**
1. Duplica workflow
2. Modifica prompt Claude in versione B
3. Esegui entrambi in parallelo
4. Confronta output (accuracy, feedback tecnici)
5. Adotta versione migliore

### **Q: Database consigliato per storico allarmi?**
**A:**
- **PostgreSQL**: Relazionale, n8n nodo nativo
- **TimescaleDB**: Ottimizzato per time-series
- **InfluxDB**: Monitoring e metriche
- **MongoDB**: NoSQL, flexible schema

### **Q: Come implemento feedback loop per migliorare AI?**
**A:**
1. Tecnici reviewano raccomandazioni (👍/👎)
2. Store feedback in DB con `alarm_id`
3. Periodicamente:
   - Analizza pattern feedback negativo
   - Aggiorna prompt Claude
   - Fine-tune embeddings (se custom model)
4. Monitor accuracy nel tempo

---

## 💡 Best Practices

### **Q: Quanti manuali devo caricare per buoni risultati?**
**A:** Minimo raccomandato:
- 5-10 manuali tecnici per tipo macchina
- 50+ workorder storici (più recenti meglio)
- SOW e procedure operative

**Più documenti = migliore accuracy.**

### **Q: Come organizzo i documenti per RAG?**
**A:**
```
Manuali e WO/
├── Manuals/
│   ├── BARD/
│   │   ├── AC-Series/
│   │   └── Chiller-Series/
│   └── Vertiv/
├── Workorders/
│   ├── 2024/
│   └── 2025/
└── SOW/
```

Usa naming convention: `{Brand}_{Model}_{Type}.pdf`

### **Q: Frequenza ottimale di esecuzione?**
**A:** Dipende da SLA:
- **Critical systems**: Ogni 1-2 ore
- **Normal operations**: Ogni 6-12 ore
- **Non-critical**: Ogni 24 ore

Bilanciare tra reattività e costi API.

---

## 📞 Getting Help

### **Q: Dove posso trovare supporto?**
**A:**
- **n8n**: https://community.n8n.io
- **Pinecone**: https://support.pinecone.io
- **Claude**: https://support.anthropic.com
- **GitHub Issues**: [Your repo if public]

### **Q: Come contribuisco al progetto?**
**A:**
1. Fork workflow JSON
2. Implementa miglioramenti
3. Test completo
4. Share con team (export JSON)

### **Q: Posso rivendere questo agente?**
**A:** Dipende da:
- License n8n (Apache 2.0 per self-hosted)
- Terms of Service API (Claude, Pinecone)
- Dati proprietari Twinthread

Consulta legal team prima di commercializzare.

---

## 🎓 Learning Resources

### **Q: Dove posso imparare di più su n8n?**
**A:**
- [n8n Academy](https://academy.n8n.io) - Free courses
- [YouTube Channel](https://youtube.com/c/n8n-io)
- [Community Workflows](https://n8n.io/workflows)

### **Q: Come migliorare i prompt Claude?**
**A:**
- [Anthropic Prompt Engineering Guide](https://docs.anthropic.com/claude/docs/prompt-engineering)
- [Claude Cookbook](https://github.com/anthropics/anthropic-cookbook)
- Iterazione e testing A/B

### **Q: Risorse su RAG architecture?**
**A:**
- [Pinecone Learning Center](https://www.pinecone.io/learn/)
- [LangChain RAG Tutorial](https://python.langchain.com/docs/use_cases/question_answering/)
- [Building RAG Apps (video)](https://www.youtube.com/watch?v=sVcwVQRHIc8)

---

*Questions not answered here? Check GUIDA_SETUP_N8N.md or open an issue!* 💬
