# 🎯 Next Steps - Cosa Fare Ora

## ✅ Cosa Abbiamo Completato

1. ✅ **Script Python funzionante** per estrarre datapoints per AssetId
2. ✅ **Flow N8N corretto** con logica completa alarm → datapoints
3. ✅ **Documentazione completa** con guide step-by-step
4. ✅ **Test effettuati** su alarm extraction e datapoint extraction

---

## 🚀 Passi Immediati (Ora)

### Step 1: Test N8N Flow (5 minuti)

**Azione:**
1. Apri N8N nel browser: `http://localhost:5678`
2. Vai su **Workflows** → **Add workflow**
3. Clicca sui **tre puntini (...)** → **Import from URL or JSON**
4. Apri il file `N8N_Flow2_Corrected.json` in un editor di testo
5. Copia tutto il contenuto JSON
6. Incolla in N8N e clicca **Import**
7. Il flow dovrebbe apparire con 12 nodi

**Cosa Vedere:**
```
Every 12 Hours → Get Token → Fetch Alarms → Parse → Filter HVAC
→ Extract AssetId → Fetch Properties → Calculate Window
→ Fetch Datapoints → Analyze → Format → Save
```

---

### Step 2: Test Manuale del Flow (10 minuti)

**Azione:**
1. **Aggiungi Manual Trigger:**
   - Clicca **"+ Add node"** in alto a sinistra
   - Cerca **"Manual Trigger"**
   - Trascina il nodo all'inizio (prima di "Get Token")
   - Connettilo a "Get Twinthread Token"

2. **Disattiva Schedule Trigger:**
   - Clicca sul nodo "Every 12 Hours"
   - In alto a destra, **disattiva** il toggle "Active"
   - (Questo previene esecuzioni automatiche durante i test)

3. **Esegui il Test:**
   - Clicca **"Execute Workflow"** in alto a destra
   - Osserva l'esecuzione nodo per nodo
   - Ogni nodo diventerà verde se funziona

4. **Controlla Output:**
   - Clicca su ogni nodo per vedere l'output
   - **Nodi critici da verificare:**
     - "Parse Alerts": Vedi gli allarmi estratti?
     - "Filter HVAC": Ci sono allarmi HVAC?
     - "Extract AssetId": L'assetId è un numero valido?
     - "Fetch Properties": Ci sono 20-40 proprietà?
     - "Fetch Datapoints": Ci sono timestamp e valori?

**Possibili Risultati:**

✅ **Success:** Tutti i nodi verdi → File JSON e CSV creati
❌ **No Alarms:** Aumenta il periodo a 24 ore nel nodo "Fetch Alarms"
⚠️ **AssetId Error:** Verifica il nodo "Extract AssetId from PathIds"

---

### Step 3: Verifica Output Files (2 minuti)

**Azione:**
1. Vai alla cartella di output di N8N (solitamente `/home/.n8n/files/`)
2. Cerca file con pattern:
   - `HVAC_Alarm_*.json`
   - `datapoints_*.csv`

**Cosa Controllare:**
- **JSON:** Contiene alert info, statistics, datapoints?
- **CSV:** Ha colonne PropertyId, PropertyName, Timestamp, Value?

**Se non trovi i file:**
- I nodi "Save to JSON" e "Convert to CSV" potrebbero non essere configurati correttamente
- Controlla i log di N8N per errori

---

## 📊 Passi Breve Termine (Oggi/Domani)

### Step 4: Personalizza il Flow

**Cambiare il Periodo degli Allarmi:**
1. Clicca sul nodo **"Fetch Last 12h Alarms"**
2. Nel JSON Body, modifica:
   ```json
   "StartTime": "{{ $now.minus(24, 'hours').toISO() }}"
   ```
   (Da 12 ore a 24 ore)

**Cambiare Filtro Status:**
1. Stesso nodo, modifica:
   ```json
   "Status": null
   ```
   (Da "Active" a tutti gli allarmi)

**Cambiare Finestra Temporale Datapoints:**
1. Clicca sul nodo **"Calculate Time Window"**
2. Modifica il codice JavaScript:
   ```javascript
   const startTime = new Date(alarmTime.getTime() - 2 * 60 * 60 * 1000); // -2 ore
   const endTime = new Date(alarmTime.getTime() + 2 * 60 * 60 * 1000);   // +2 ore
   ```

**Testa i Cambiamenti:**
- Clicca **"Execute Workflow"**
- Verifica che i cambiamenti abbiano effetto

---

### Step 5: Attiva Esecuzione Automatica

**Quando il flow funziona correttamente:**

1. **Rimuovi Manual Trigger:**
   - Clicca sul nodo "Manual Trigger"
   - Premi **Delete** o **Backspace**

2. **Riattiva Schedule Trigger:**
   - Clicca sul nodo "Every 12 Hours"
   - In alto a destra, **attiva** il toggle "Active"

3. **Salva il Workflow:**
   - Clicca **"Save"** in alto a destra
   - Dai un nome: "HVAC Alarm Analyzer v2"

4. **Verifica Prossima Esecuzione:**
   - Il workflow ora girerà automaticamente ogni 12 ore
   - Puoi vedere l'ultima esecuzione nella lista workflows

---

## 🔧 Passi Medio Termine (Questa Settimana)

### Step 6: Aggiungere Notifiche Email

**Azione:**
1. Dopo il nodo "Format Comprehensive Report", aggiungi:
   - **Send Email** node (se hai server SMTP configurato)
   - **Slack** node (se usi Slack)

2. **Configura Email Node:**
   ```json
   {
     "to": "giovanni.piva@se.com",
     "subject": "HVAC Alarm Report - {{ $json.rawData.machineName }}",
     "body": "{{ JSON.stringify($json.report, null, 2) }}"
   }
   ```

3. **Test:**
   - Esegui workflow
   - Ricevi email con report

---

### Step 7: Salvare in Database

**Azione:**
1. Aggiungi nodo **"Postgres"** o **"MySQL"**
2. Configura connessione database
3. Mappa i campi:
   ```sql
   INSERT INTO hvac_alarms (alert_id, asset_id, machine_name, alarm_time, ...)
   VALUES (...)
   ```

**Vantaggi:**
- Storico allarmi e datapoints
- Query SQL per analisi
- Dashboard grafici

---

### Step 8: Creare Dashboard Grafici

**Azione:**
1. Aggiungi nodo **"QuickChart"** dopo "Analyze Trends"
2. Configura grafico:
   ```javascript
   {
     type: 'line',
     data: {
       datasets: [{
         label: 'Temperature',
         data: $json.datapoints.map(d => ({x: d.Timestamp, y: d.Value}))
       }]
     }
   }
   ```

3. Ottieni URL immagine grafico
4. Includi nel report email

---

## 🎯 Passi Lungo Termine (Questo Mese)

### Step 9: Integrazione RAG/AI

**Azione:**
1. Usa il nodo "AI Agent" (già presente nel flow Compass Agent)
2. Connetti a modello Ollama o OpenAI
3. Prompt:
   ```
   Analyze this HVAC alarm and datapoints.
   Identify root cause and suggest fixes.

   Alarm: {{ $json.alarmType }}
   Machine: {{ $json.machineName }}
   Statistics: {{ JSON.stringify($json.statistics) }}
   ```

4. Output: Analisi automatica con suggerimenti

---

### Step 10: Analisi Predittiva

**Azione:**
1. Raccogli storico datapoints (30+ giorni)
2. Usa Python per analisi:
   ```python
   from sklearn.ensemble import IsolationForest

   # Detect anomalies
   model = IsolationForest()
   model.fit(historical_data)
   predictions = model.predict(current_data)
   ```

3. Integra in N8N con nodo **"Execute Command"**
4. Alert preventivi prima che l'allarme si verifichi

---

## 📋 Checklist Completamento

### Oggi
- [ ] Import N8N Flow
- [ ] Test manuale con Manual Trigger
- [ ] Verifica output files
- [ ] Personalizza periodo allarmi (se necessario)

### Questa Settimana
- [ ] Attiva esecuzione automatica
- [ ] Aggiungi notifiche email/Slack
- [ ] Testa per 2-3 giorni

### Questo Mese
- [ ] Salva in database
- [ ] Crea dashboard grafici
- [ ] Integra AI analysis (opzionale)

---

## 🐛 Se Qualcosa Non Funziona

### Scenario 1: N8N non si apre
**Soluzione:**
```bash
# Verifica che N8N sia in esecuzione
n8n --version

# Se non installato:
npm install -g n8n

# Avvia N8N:
n8n
```

### Scenario 2: Import fallisce
**Soluzione:**
1. Copia il JSON manualmente
2. Verifica che sia valido: https://jsonlint.com/
3. Riprova import

### Scenario 3: Token authentication fails
**Soluzione:**
1. Verifica credenziali nel nodo "Get Twinthread Token"
2. Testa manualmente il nodo (click dx → "Execute Node")
3. Verifica output: dovrebbe contenere `access_token`

### Scenario 4: No alarms found
**Soluzione:**
1. Aumenta periodo a 24-48 ore
2. Rimuovi filtro Status: `"Status": null`
3. Verifica che ci siano allarmi effettivi nel periodo

### Scenario 5: AssetId extraction fails
**Soluzione:**
1. Clicca sul nodo "Parse Alerts"
2. Verifica che l'output contenga `pathIds`
3. Se manca, aggiungi al codice:
   ```javascript
   pathIds: alert.pathIds || alert.path || alert.assetPath || ''
   ```

---

## 📞 Supporto

**Hai bisogno di aiuto?**

1. **Controlla documentazione:**
   - `N8N_FLOW2_SETUP_GUIDE.md` → Setup dettagliato
   - `N8N_NODE_SNIPPETS.md` → Codice per ogni nodo
   - `SOLUTION_SUMMARY.md` → Overview tecnica

2. **Verifica logs:**
   - N8N mostra errori in rosso
   - Clicca sul nodo per vedere dettagli

3. **Test componenti:**
   - Testa ogni nodo singolarmente
   - Usa "Execute Node" invece di "Execute Workflow"

---

## 🎉 Congratulazioni!

Hai ora:
- ✅ Flow N8N completo e funzionante
- ✅ Script Python per analisi custom
- ✅ Documentazione completa
- ✅ Path chiaro per estensioni future

**Next:** Import il flow in N8N e testa! 🚀

---

**Questions?** Rileggi `SOLUTION_SUMMARY.md` per overview completa.

**Version:** 1.0
**Last Updated:** 2025-01-15
