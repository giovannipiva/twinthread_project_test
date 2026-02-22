# N8N Flow 2 - Setup Guide

## 📋 Overview

Questo flow **estrae allarmi HVAC e i relativi datapoints** della macchina che ha causato l'allarme.

**Flow completo:**
```
Trigger (12h)
→ Get Token
→ Fetch Alarms
→ Parse Alerts
→ Filter HVAC
→ Extract AssetId
→ Fetch Properties
→ Calculate Time Window
→ Fetch Datapoints
→ Analyze Trends
→ Format Report
→ Save (JSON + CSV)
```

---

## 🚀 Come Importare il Flow in N8N

### Metodo 1: Import da File
1. Apri N8N: `http://localhost:5678/` (o il tuo indirizzo N8N)
2. Clicca su **"Workflows"** nel menu laterale
3. Clicca **"Add workflow"** → **"Import from file"**
4. Seleziona il file: `N8N_Flow2_Corrected.json`
5. Clicca **"Import"**

### Metodo 2: Copia JSON
1. Apri `N8N_Flow2_Corrected.json` in un editor di testo
2. Copia tutto il contenuto
3. In N8N, vai su **"Workflows"** → **"Add workflow"**
4. Clicca sui **tre puntini (...)** → **"Import from URL or JSON"**
5. Incolla il JSON
6. Clicca **"Import"**

---

## ⚙️ Configurazione Nodi

### 1. **Get Twinthread Token** (HTTP Request)
Questo nodo è **già configurato** con le credenziali:
- Username: `giovanni.piva@se.com`
- Password: `Lapolapo79!`

**⚠️ IMPORTANTE**: Se vuoi usare credenziali diverse:
1. Clicca sul nodo "Get Twinthread Token"
2. Modifica i campi `username` e `password` nei Body Parameters

---

### 2. **Fetch Last 12h Alarms** (HTTP Request)

**Configurazione:**
```javascript
URL: https://ttappusw.insight.connect.aveva.com/api/Search/AlertIndex
Method: POST

Headers:
  Authorization: Bearer {{ $('Get Twinthread Token').item.json.access_token }}

Body (JSON):
{
  "StartTime": "{{ $now.minus(12, 'hours').toISO() }}",
  "EndTime": "{{ $now.toISO() }}",
  "MaxAlerts": 1000,
  "Status": "Active",  // ← Cambia in null per TUTTI gli allarmi
  ...
}
```

**Per modificare il filtro allarmi:**
- `"Status": "Active"` → Solo allarmi attivi
- `"Status": "Inactive"` → Solo allarmi risolti
- `"Status": null` → Tutti gli allarmi

**Per modificare il periodo:**
- `12, 'hours'` → Ultime 12 ore
- `24, 'hours'` → Ultime 24 ore
- `7, 'days'` → Ultimi 7 giorni

---

### 3. **Extract AssetId from PathIds** (Code Node)

**Logica chiave:**
```javascript
// pathIds format: "1 > 2 > 3 > 6504 > 92870"
// AssetId è il PENULTIMO elemento
const parts = pathIds.split('>').map(p => p.trim());
const assetId = parseInt(parts[parts.length - 2]);
```

Questo nodo estrae l'`assetId` dall'allarme usando il campo `pathIds`.

---

### 4. **Fetch Asset Properties** (HTTP Request)

Questo nodo recupera **tutte le proprietà (sensori)** dell'asset:

```javascript
POST /api/Asset/PropertyData
Body: { "AssetId": "{{ $json.assetId }}" }
```

**Output:** Lista di ~30-50 proprietà (temperatura, umidità, allarmi, setpoint, etc.)

---

### 5. **Calculate Time Window** (Code Node)

**Logica:**
```javascript
const alarmTime = new Date($input.item.json.startTime);
const startTime = new Date(alarmTime.getTime() - 60 * 60 * 1000); // -1 ora
const endTime = new Date(alarmTime.getTime() + 60 * 60 * 1000);   // +1 ora
```

**Filtro proprietà rilevanti:**
```javascript
const relevantKeywords = ['temp', 'temperature', 'humidity', 'alarm', 'rh', 'room'];
```

**Per aggiungere altri filtri:**
- Modifica l'array `relevantKeywords`
- Esempio: `['temp', 'voltage', 'current', 'power']`

**Per cambiare la finestra temporale:**
- `60 * 60 * 1000` = 1 ora in millisecondi
- `2 * 60 * 60 * 1000` = 2 ore
- `30 * 60 * 1000` = 30 minuti

---

### 6. **Fetch Datapoints (Timeseries)** (HTTP Request)

Questo nodo recupera i **dati storici** delle proprietà:

```javascript
POST /api/Asset/TrendData
Body: {
  "PropertyList": [92912, 244407, ...],  // Property IDs filtrati
  "StartTime": "2025-01-14T11:00:00.000Z",
  "EndTime": "2025-01-14T13:00:00.000Z",
  "MaxPoints": 500,
  "SummaryType": 1
}
```

**Per cambiare la granularità dei dati:**
- `"MaxPoints": 500` → 500 punti totali
- `"MaxPoints": 1000` → Più dati (più lento)
- `"MaxPoints": 100` → Meno dati (più veloce)

---

### 7. **Analyze Datapoints Trends** (Code Node)

Questo nodo calcola **statistiche** sui datapoints:

```javascript
stats[propertyId] = {
  name: propInfo.name,
  min: Math.min(...values),
  max: Math.max(...values),
  avg: values.reduce((a, b) => a + b, 0) / values.length,
  count: values.length
};
```

**Output:**
- Minimo, massimo, media per ogni proprietà
- Conteggio datapoints
- Datapoints strutturati per CSV

---

### 8. **Format Comprehensive Report** (Code Node)

Crea un report strutturato con:
- Dettagli allarme
- Finestra di analisi
- Statistiche aggregate
- Datapoints grezzi

---

### 9. **Save to JSON** e **Convert Datapoints to CSV**

**Output files:**
- `HVAC_Alarm_{alertId}_{machineName}_{timestamp}.json` → Report completo
- `datapoints_{timestamp}.csv` → Datapoints per Excel/Pandas

---

## 🔍 Test del Flow

### Test Manuale

1. **Disabilita il trigger automatico:**
   - Clicca sul nodo "Every 12 Hours"
   - In alto a destra, **disattiva** il toggle "Active"

2. **Aggiungi trigger manuale:**
   - Clicca su **"+ Add node"**
   - Cerca **"Manual Trigger"**
   - Connettilo a "Get Twinthread Token"

3. **Esegui il test:**
   - Clicca su **"Execute Workflow"** in alto a destra
   - Guarda l'esecuzione nodo per nodo
   - Controlla gli output in ogni nodo

4. **Controlla i risultati:**
   - Nodo "Parse Alerts": Verifica che ci siano allarmi
   - Nodo "Filter HVAC": Verifica che ci siano allarmi HVAC
   - Nodo "Extract AssetId": Verifica che l'assetId sia corretto
   - Nodo "Fetch Datapoints": Verifica che ci siano datapoints

---

## 🐛 Troubleshooting

### Problema 1: "No alerts found"
**Causa:** Nessun allarme nel periodo selezionato

**Soluzione:**
- Aumenta il periodo: `24, 'hours'` invece di `12, 'hours'`
- Rimuovi il filtro Status: cambia `"Status": "Active"` in `"Status": null`

---

### Problema 2: "pathIds is undefined"
**Causa:** L'API non restituisce il campo `pathIds`

**Soluzione:**
- Verifica il nodo "Parse Alerts"
- Aggiungi fallback:
```javascript
pathIds: alert.pathIds || alert.path || ''
```

---

### Problema 3: "No properties found"
**Causa:** L'assetId non ha proprietà

**Soluzione:**
- Verifica che l'assetId sia corretto nel nodo "Extract AssetId"
- Controlla l'output del nodo "Fetch Asset Properties"
- Prova con un altro allarme

---

### Problema 4: "No datapoints returned"
**Causa:** Nessun dato nel periodo selezionato

**Soluzione:**
- Aumenta `MaxPoints` a 1000
- Verifica la finestra temporale nel nodo "Calculate Time Window"
- Controlla che le proprietà filtrate siano corrette

---

### Problema 5: "401 Unauthorized"
**Causa:** Token scaduto

**Soluzione:**
- Il flow rigenera automaticamente il token ogni esecuzione
- Verifica le credenziali nel nodo "Get Twinthread Token"
- Testa manualmente il nodo "Get Twinthread Token"

---

## 📊 Output dei Dati

### File JSON
```json
{
  "Report Type": "HVAC Alarm Analysis",
  "Alert ID": 123456,
  "Machine Name": "DFW-1-1A1-Cont-HVAC-AC-5",
  "Alarm Type": "HVAC Return Air Temperature High",
  "Statistics": {
    "92912": {
      "name": "Zone 1 Room Temperature",
      "min": 68.5,
      "max": 85.2,
      "avg": 75.8,
      "count": 486
    }
  }
}
```

### File CSV
```csv
PropertyId,PropertyName,Timestamp,Value,Units
92912,Zone 1 Room Temperature,2025-01-14T11:00:00Z,75.5,F
92912,Zone 1 Room Temperature,2025-01-14T11:01:00Z,75.7,F
244407,Room Temperature,2025-01-14T11:00:00Z,76.2,F
```

---

## 🔄 Ottimizzazioni

### 1. Aggiungere Notifiche
Aggiungi un nodo **"Send Email"** o **"Slack"** dopo "Format Report" per ricevere notifiche.

### 2. Salvare su Database
Aggiungi un nodo **"Postgres"** o **"MySQL"** per salvare i dati in un database.

### 3. Creare Grafici
Aggiungi un nodo **"QuickChart"** per generare grafici automatici.

### 4. Filtrare per Priorità
Nel nodo "Filter HVAC Alarms", aggiungi:
```javascript
{
  "conditions": {
    "string": [
      { "value1": "={{ $json.type }}", "operation": "contains", "value2": "HVAC" }
    ],
    "number": [
      { "value1": "={{ $json.priority }}", "operation": "equal", "value2": 1 }
    ]
  }
}
```

---

## 📝 Note Finali

- **Esecuzione automatica:** Ogni 12 ore
- **Allarmi processati:** Solo HVAC attivi nelle ultime 12 ore
- **Finestra di analisi:** ±1 ora dall'allarme
- **Proprietà analizzate:** Solo quelle rilevanti (temp, humidity, etc.)
- **Output:** JSON report + CSV datapoints

---

## 🆘 Support

Se il flow non funziona:
1. Controlla i log di esecuzione in N8N
2. Testa ogni nodo individualmente
3. Verifica le credenziali API
4. Controlla la connessione proxy (se necessaria)

---

**Version:** 2.0 Corrected
**Last Updated:** 2025-01-15
**Based on:** Compass Agent flow + Python extract_datapoints_by_assetid.py
