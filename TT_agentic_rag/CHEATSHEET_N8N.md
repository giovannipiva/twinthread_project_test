# 📋 n8n HVAC Agent - Cheatsheet

## ⚡ Quick Commands

### **Test Pinecone Connection**
```bash
cd "C:\Users\sesa461947\AppData\Roaming\npm\twinthread_project_test with CLAUDE"
python test_pinecone_assistant.py
```

### **Manual Extract Alarms (12h)**
```bash
python extract_datapoints.py
# Seleziona: 2 (Alarms only) → 1 (Last N Hours) → 12
```

### **List Generated Reports**
```bash
dir *.html /od
# Mostra report HTML ordinati per data
```

---

## 🔑 Credenziali Reference

| Servizio | Key Location | Value |
|----------|--------------|-------|
| **Claude API** | Workflow node header | `YOUR_ANTHROPIC_API_KEY_HERE...` |
| **Pinecone API** | n8n Credentials | Da configurare |
| **Twinthread User** | Workflow node | `giovanni.piva@se.com` |
| **Twinthread Pass** | Workflow node | `Lapolapo79!` |
| **Pinecone Assistant** | URL | `n8n-assistant` |

---

## 🎯 n8n Workflow Operations

### **Import Workflow**
1. n8n → **Workflows**
2. Click **"..."** (top right)
3. **"Import from File"**
4. Select JSON file
5. **"Import"**

### **Execute Manual Test**
1. Open workflow
2. Click **"Execute Workflow"** (play button, top right)
3. Watch execution in real-time
4. Check output of each node

### **View Execution History**
1. n8n → **Executions** (sidebar)
2. Filter by workflow name
3. Click execution → See detailed logs
4. Export data if needed

### **Edit Node**
1. Double-click node
2. Modify parameters
3. **"Save"** (bottom right)
4. Test with **"Execute Node"**

### **Duplicate Workflow**
1. Open workflow
2. **"..."** → **"Duplicate"**
3. Rename copy
4. Modify without affecting original

---

## 🔍 Debugging Tips

### **Check Node Output**
- Click on node → **"Output"** tab
- See JSON data returned
- Copy for external testing

### **Enable Error Workflow**
1. Settings → **"Error Workflow"**
2. Select error handling workflow
3. Auto-notifies on failures

### **Verbose Logging**
In Code nodes, add:
```javascript
console.log('DEBUG:', JSON.stringify($json, null, 2));
return items;
```
Check n8n logs for output.

### **Test Single Node**
- Click node
- **"Execute Node"** (instead of full workflow)
- Faster iteration

---

## 📊 Common Node Configurations

### **HTTP Request - Twinthread Auth**
```json
{
  "method": "POST",
  "url": "https://ttappusw.insight.connect.aveva.com/Token",
  "sendBody": true,
  "bodyParameters": {
    "grant_type": "password",
    "username": "giovanni.piva@se.com",
    "password": "Lapolapo79!"
  },
  "options": {
    "proxy": "http://127.0.0.1:9000/"
  }
}
```

### **HTTP Request - Claude API**
```json
{
  "method": "POST",
  "url": "https://api.anthropic.com/v1/messages",
  "headers": {
    "x-api-key": "sk-ant-api03-...",
    "anthropic-version": "2023-06-01"
  },
  "body": {
    "model": "claude-3-5-sonnet-20241022",
    "max_tokens": 2048,
    "messages": [...]
  }
}
```

### **Schedule Trigger - Every 12h**
```json
{
  "rule": {
    "interval": [
      {
        "field": "hours",
        "hoursInterval": 12
      }
    ]
  }
}
```

### **Code Node - Parse JSON**
```javascript
const items = $input.all();
const results = [];

for (const item of items) {
  // Your logic here
  results.push({
    ...item.json,
    newField: 'value'
  });
}

return results.map(r => ({ json: r }));
```

---

## 🛠️ Troubleshooting Commands

### **Check Python Version**
```bash
python --version
# Should be 3.7+
```

### **Test Twinthread Auth (curl)**
```bash
curl -X POST https://ttappusw.insight.connect.aveva.com/Token ^
  -H "Content-Type: application/x-www-form-urlencoded" ^
  -d "grant_type=password&username=giovanni.piva@se.com&password=Lapolapo79!" ^
  -x http://127.0.0.1:9000/
```

### **Test Pinecone Assistant (curl)**
```bash
curl -X POST https://prod-1-data.ke.pinecone.io/mcp/assistants/n8n-assistant ^
  -H "Authorization: Bearer YOUR_PINECONE_KEY" ^
  -H "Content-Type: application/json" ^
  -d "{\"messages\":[{\"role\":\"user\",\"content\":\"Test\"}]}"
```

### **Check Proxy Status**
```bash
netstat -an | findstr 9000
# Should show LISTENING if proxy is up
```

### **View CSV Preview**
```bash
type alarms_20260117_230000.csv | more
# Or open in Excel
```

---

## 📈 Performance Optimization

### **Reduce Claude Tokens**
- Lower `max_tokens` from 2048 to 1024
- Use more specific prompts
- Cache similar queries

### **Batch Processing**
Instead of loop per alarm:
```javascript
// Aggregate alarms first
const batches = [];
for (let i = 0; i < items.length; i += 5) {
  batches.push(items.slice(i, i + 5));
}
// Process 5 at a time
```

### **Cache Twinthread Token**
Store in n8n static data:
```javascript
const staticData = this.getWorkflowStaticData('global');
if (!staticData.token || isExpired(staticData.tokenExpiry)) {
  staticData.token = await getNewToken();
  staticData.tokenExpiry = Date.now() + 3600000; // 1h
}
return staticData.token;
```

---

## 🎨 Customization Snippets

### **Add Severity Color to Report**
```javascript
const severityColor = {
  'High': '#e74c3c',
  'Medium': '#f39c12',
  'Low': '#2ecc71'
};

html += `<div style="border-left: 5px solid ${severityColor[alarm.priority]}">`;
```

### **Filter by Site**
```javascript
const targetSites = ['DFW', 'PHX', 'IAD'];
const filtered = items.filter(item =>
  targetSites.includes(item.json.site)
);
```

### **Email Only High Priority**
```javascript
const highPriority = items.filter(item =>
  item.json.priority === 'High' ||
  item.json.priority === 'Critical'
);

if (highPriority.length > 0) {
  // Send email
}
```

---

## 📊 Monitoring Queries

### **n8n Execution Stats (PostgreSQL)**
```sql
SELECT
  workflow_name,
  COUNT(*) as executions,
  AVG(execution_time) as avg_time,
  SUM(CASE WHEN status = 'success' THEN 1 ELSE 0 END) as successes
FROM executions
WHERE created_at > NOW() - INTERVAL '7 days'
GROUP BY workflow_name;
```

### **API Usage Tracking**
```javascript
// Add to workflow
const usage = {
  timestamp: new Date(),
  alarms_processed: items.length,
  claude_tokens: responseTokens,
  pinecone_queries: queryCount
};

// Save to CSV or DB
```

---

## 🔐 Security Best Practices

### **Never Commit Credentials**
```bash
# .gitignore
*.env
credentials.json
*_SECRET_*
```

### **Use Environment Variables**
```javascript
// In n8n self-hosted
const apiKey = $env.CLAUDE_API_KEY;
```

### **Rotate Keys Monthly**
```bash
# Schedule reminder
# 1. Generate new Claude key
# 2. Update n8n credential
# 3. Revoke old key
# 4. Test workflow
```

---

## 📞 Quick Support Links

| Issue | Link |
|-------|------|
| n8n Docs | https://docs.n8n.io |
| n8n Community | https://community.n8n.io |
| Pinecone Docs | https://docs.pinecone.io |
| Claude API Docs | https://docs.anthropic.com |
| Twinthread Support | Internal help desk |

---

## ✅ Daily Operations Checklist

**Morning:**
- [ ] Check n8n execution history (last 24h)
- [ ] Review generated reports
- [ ] Verify no failed workflows

**Weekly:**
- [ ] Review API costs (Claude + Pinecone)
- [ ] Check storage usage (CSV files)
- [ ] Test backup/restore procedure

**Monthly:**
- [ ] Rotate API keys
- [ ] Update knowledge base (new manuals)
- [ ] Review false positive rate
- [ ] Gather feedback from HVAC techs

---

## 🚀 Keyboard Shortcuts (n8n)

| Action | Shortcut |
|--------|----------|
| Execute workflow | `Ctrl + Enter` |
| Save workflow | `Ctrl + S` |
| Duplicate node | `Ctrl + D` |
| Delete node | `Delete` |
| Search nodes | `Tab` |
| Zoom in/out | `Ctrl + Scroll` |
| Pan canvas | `Space + Drag` |

---

## 💡 Pro Tips

1. **Version Control**: Export workflow JSON weekly, commit to Git
2. **Naming**: Use descriptive node names: "Fetch Alarms" not "HTTP Request"
3. **Comments**: Add sticky notes to explain complex logic
4. **Testing**: Use "Execute Node" for isolated testing
5. **Monitoring**: Set up email alerts for workflow failures

---

## 📝 Changelog Template

```markdown
## v1.1 - 2026-01-20

### Added
- Email notifications for high-priority alarms
- Weather API integration
- Dashboard export (PowerBI)

### Changed
- Increased Claude max_tokens to 3000
- Updated RAG query prompt for better accuracy

### Fixed
- CSV parsing error with special characters
- Timeout on large datapoint requests

### Security
- Rotated Claude API key
- Added rate limiting on Pinecone queries
```

---

*Keep this cheatsheet handy for quick reference!* 📌
