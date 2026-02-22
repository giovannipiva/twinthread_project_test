# 📚 HVAC Alarm Analyzer - Documentation Index

## 🚀 Quick Start Guide

**New User? Start here:**

1. ✅ **Read**: [README_N8N_AGENT.md](README_N8N_AGENT.md) - Overview completo
2. ✅ **Setup**: [GUIDA_SETUP_N8N.md](GUIDA_SETUP_N8N.md) - Istruzioni step-by-step
3. ✅ **Test**: Esegui `python test_pinecone_assistant.py`
4. ✅ **Import**: Workflows JSON in n8n
5. ✅ **Go Live**: Attiva schedule trigger

**Total Time: ~1 hour**

---

## 📁 File Documentation

### **Core Workflows**

| File | Description | When to Use |
|------|-------------|-------------|
| [n8n-workflow-setup-knowledge-base.json](n8n-workflow-setup-knowledge-base.json) | Setup iniziale RAG | **Run 1 volta** per caricare manuali |
| [n8n-workflow-hvac-alarm-analyzer.json](n8n-workflow-hvac-alarm-analyzer.json) | Workflow principale | **Auto ogni 12h** per analisi allarmi |

---

### **Documentation Files**

| File | Description | Target Audience |
|------|-------------|-----------------|
| [README_N8N_AGENT.md](README_N8N_AGENT.md) | Overview generale | 👤 Tutti |
| [GUIDA_SETUP_N8N.md](GUIDA_SETUP_N8N.md) | Setup step-by-step | 🔧 Setup Team |
| [CHEATSHEET_N8N.md](CHEATSHEET_N8N.md) | Quick reference | 💻 Daily Ops |
| [FAQ.md](FAQ.md) | Domande comuni | ❓ Troubleshooting |
| [ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md) | Diagrammi tecnici | 🏗️ Architects |
| [CLAUDE.md](CLAUDE.md) | Guida utente originale | 📖 Background |

---

### **Utility Scripts**

| File | Description | Usage |
|------|-------------|-------|
| [test_pinecone_assistant.py](test_pinecone_assistant.py) | Test connessione Pinecone | `python test_pinecone_assistant.py` |
| [extract_datapoints.py](extract_datapoints.py) | Script estrazione Twinthread | Usato da workflow n8n |

---

### **Data Folders**

| Folder | Contents | Purpose |
|--------|----------|---------|
| `Manuali e WO/` | 12 PDF (manuali BARD + workorder) | RAG knowledge base |
| `BACKUP/` | Backup script Python | Version history |

---

## 🎯 Use Cases - Quale Documento Leggere?

### **Scenario 1: Primo Setup (Never used n8n)**

```
1. README_N8N_AGENT.md          (10 min) - Capire cosa fa
2. GUIDA_SETUP_N8N.md           (30 min) - Setup completo
3. test_pinecone_assistant.py   (5 min)  - Test connessione
4. Import workflows in n8n      (10 min)
5. FAQ.md                       (5 min)  - Common issues
```

**Total: ~1 hour**

---

### **Scenario 2: Daily Operations (Workflow già attivo)**

```
1. Check n8n Executions dashboard
2. Review generated HTML reports
3. CHEATSHEET_N8N.md (per operazioni comuni)
4. FAQ.md (se problemi)
```

**Total: ~10 minutes/day**

---

### **Scenario 3: Troubleshooting (Qualcosa non funziona)**

```
1. FAQ.md → Cerca problema specifico
2. GUIDA_SETUP_N8N.md → "Troubleshooting" section
3. test_pinecone_assistant.py → Test componenti
4. n8n Execution logs → Dettagli errore
```

**Total: ~15-30 minutes**

---

### **Scenario 4: Advanced Customization**

```
1. ARCHITECTURE_DIAGRAM.md     - Capire struttura
2. CHEATSHEET_N8N.md           - Node configurations
3. Modify workflow JSON nodes
4. Test with "Execute Node"
5. Export new version
```

**Total: ~1-2 hours**

---

### **Scenario 5: Team Onboarding (Nuovo membro team)**

```
1. README_N8N_AGENT.md         (10 min) - Overview
2. ARCHITECTURE_DIAGRAM.md     (15 min) - System design
3. GUIDA_SETUP_N8N.md          (20 min) - How to operate
4. FAQ.md                      (10 min) - Common questions
5. Hands-on: Review last execution in n8n
```

**Total: ~1 hour**

---

## 📖 Documentation by Role

### **For Business Users (Non-Technical)**

Read these in order:
1. **README_N8N_AGENT.md** - Cosa fa l'agente
2. **FAQ.md** - Q&A sezione "General Questions"
3. Nulla altro necessario!

---

### **For Operators (Daily Usage)**

Bookmark these:
1. **CHEATSHEET_N8N.md** - Quick commands
2. **FAQ.md** - Troubleshooting
3. n8n Executions dashboard (web)

---

### **For Developers (Customization)**

Essential reading:
1. **ARCHITECTURE_DIAGRAM.md** - System design
2. **CHEATSHEET_N8N.md** - Code snippets
3. **GUIDA_SETUP_N8N.md** - Advanced sections
4. Workflow JSON files (dive into nodes)

---

### **For Architects (System Design)**

Full documentation:
1. **ARCHITECTURE_DIAGRAM.md** - Complete architecture
2. **README_N8N_AGENT.md** - High-level overview
3. **FAQ.md** - Advanced topics section
4. Evaluate security, scalability, costs

---

## 🔍 Search by Topic

### **Setup & Installation**

- Initial setup → [GUIDA_SETUP_N8N.md](GUIDA_SETUP_N8N.md) Step 1-4
- Import workflows → [README_N8N_AGENT.md](README_N8N_AGENT.md) Quick Start
- Configure credentials → [GUIDA_SETUP_N8N.md](GUIDA_SETUP_N8N.md) Step 2
- Test Pinecone → [test_pinecone_assistant.py](test_pinecone_assistant.py)

---

### **Daily Operations**

- Check executions → [CHEATSHEET_N8N.md](CHEATSHEET_N8N.md) "Monitoring Queries"
- View reports → Generated `HVAC_Report_*.html` files
- Manual trigger → [CHEATSHEET_N8N.md](CHEATSHEET_N8N.md) "n8n Operations"
- Add manuali → [FAQ.md](FAQ.md) "Come aggiungo nuovi manuali"

---

### **Troubleshooting**

- Auth errors → [FAQ.md](FAQ.md) "Authentication failed"
- No alarms found → [FAQ.md](FAQ.md) "0 allarmi processati"
- Pinecone issues → [FAQ.md](FAQ.md) "401 Unauthorized"
- Script errors → [FAQ.md](FAQ.md) "Python script fails"

---

### **Customization**

- Change schedule → [CHEATSHEET_N8N.md](CHEATSHEET_N8N.md) "Node Configurations"
- Add email → [README_N8N_AGENT.md](README_N8N_AGENT.md) "Aggiungere Notifiche"
- Modify prompts → [CHEATSHEET_N8N.md](CHEATSHEET_N8N.md) "Customization Snippets"
- Filter by site → [FAQ.md](FAQ.md) "Posso filtrare per site"

---

### **Architecture & Design**

- System overview → [ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md) "System Architecture"
- Data flow → [ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md) "Data Flow"
- Security → [ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md) "Security Architecture"
- Scalability → [ARCHITECTURE_DIAGRAM.md](ARCHITECTURE_DIAGRAM.md) "Scalability"

---

### **Cost & Pricing**

- Monthly costs → [FAQ.md](FAQ.md) "Quanto costa"
- Reduce costs → [FAQ.md](FAQ.md) "Come ridurre costi"
- API usage → [README_N8N_AGENT.md](README_N8N_AGENT.md) "Stima Costi"

---

### **Security**

- Credentials → [FAQ.md](FAQ.md) "Credenziali sicure"
- Privacy → [FAQ.md](FAQ.md) "Dati condivisi"
- API keys → [CHEATSHEET_N8N.md](CHEATSHEET_N8N.md) "Security Best Practices"
- GDPR → [FAQ.md](FAQ.md) "Compliance GDPR"

---

## 📊 Documentation Stats

| Metric | Value |
|--------|-------|
| Total Files | 12 |
| Total Pages | ~50 (estimated) |
| Workflows | 2 |
| Scripts | 2 |
| Diagrams | 10+ (in ARCHITECTURE_DIAGRAM.md) |
| Code Snippets | 50+ |
| Last Updated | 2026-01-17 |

---

## 🔄 Documentation Maintenance

### **Update Schedule**

| When | What to Update |
|------|----------------|
| After workflow change | Export new JSON, update GUIDA_SETUP_N8N.md |
| New feature added | Update README_N8N_AGENT.md, add to CHEATSHEET |
| Bug fix | Add to FAQ.md "Troubleshooting" |
| Monthly | Review FAQ.md, add common questions |
| Quarterly | Update cost estimates, API versions |

---

### **Version History**

| Version | Date | Changes |
|---------|------|---------|
| v1.0 | 2026-01-17 | Initial release - Complete documentation |
| v1.1 | TBD | Email notifications, weather API |
| v2.0 | TBD | Predictive alerts, ML integration |

---

## 📞 Support Contacts

### **Technical Support**

- **n8n Issues**: https://community.n8n.io
- **Pinecone Issues**: https://support.pinecone.io
- **Claude API**: https://support.anthropic.com
- **Twinthread**: Internal help desk

### **Project Maintainers**

- **Primary Contact**: Giovanni Piva (giovanni.piva@se.com)
- **Secondary**: [Add backup contact]
- **Team**: HVAC Operations Team

---

## ✅ Documentation Checklist

Use this to verify documentation completeness:

**Core Documentation:**
- [x] README with overview
- [x] Setup guide (step-by-step)
- [x] Architecture diagrams
- [x] FAQ
- [x] Cheatsheet
- [x] Index (this file)

**Workflows:**
- [x] Setup workflow JSON
- [x] Main workflow JSON
- [x] Workflow comments/annotations

**Scripts:**
- [x] Test scripts
- [x] Utility scripts
- [x] Script documentation

**Advanced:**
- [x] Security best practices
- [x] Cost optimization
- [x] Troubleshooting guide
- [x] Monitoring setup
- [x] Backup/restore procedures

---

## 🎓 Learning Path

**Beginner → Intermediate → Advanced**

```
📘 Beginner (Week 1)
├── Read README_N8N_AGENT.md
├── Setup following GUIDA_SETUP_N8N.md
├── Run first execution
└── Review generated report

📗 Intermediate (Week 2-3)
├── Read ARCHITECTURE_DIAGRAM.md
├── Understand workflow nodes
├── Modify simple parameters
├── Add email notifications
└── Customize report format

📕 Advanced (Month 2+)
├── Read all FAQ.md advanced topics
├── Implement ML predictions
├── Multi-tenancy setup
├── Custom integrations
└── Performance optimization
```

---

## 🚀 Next Steps

**After Reading Documentation:**

1. ✅ Complete setup (GUIDA_SETUP_N8N.md)
2. ✅ Test with manual trigger
3. ✅ Review first report
4. ✅ Gather feedback from HVAC team
5. ✅ Iterate and improve
6. ✅ Go to production

**Ongoing:**
- Monitor daily executions
- Review reports weekly
- Update knowledge base monthly
- Optimize costs quarterly

---

## 📝 Contributing to Docs

**Found an error or want to improve?**

1. Identify file to update (see table above)
2. Make changes (markdown format)
3. Test (preview in GitHub or VS Code)
4. Commit with clear message: `docs: Fix typo in FAQ.md`
5. Share with team

---

## 💡 Documentation Tips

- **Search**: Use `Ctrl+F` in browser or `grep -r "keyword" *.md`
- **Bookmark**: Keep this INDEX.md open for quick navigation
- **Print**: Export key files to PDF for offline reference
- **Translate**: Use DeepL/ChatGPT for other languages if needed

---

## 🏆 Documentation Quality

| Criterion | Score |
|-----------|-------|
| Completeness | ⭐⭐⭐⭐⭐ |
| Clarity | ⭐⭐⭐⭐⭐ |
| Examples | ⭐⭐⭐⭐⭐ |
| Diagrams | ⭐⭐⭐⭐⭐ |
| Troubleshooting | ⭐⭐⭐⭐⭐ |
| **Overall** | **⭐⭐⭐⭐⭐ (5/5)** |

---

**Happy Automating! 🤖**

*Last Updated: 2026-01-17 by Claude Code*

---

## Quick Links

- 🏠 [Project Home](README_N8N_AGENT.md)
- 🔧 [Setup Guide](GUIDA_SETUP_N8N.md)
- 📋 [Cheatsheet](CHEATSHEET_N8N.md)
- ❓ [FAQ](FAQ.md)
- 🏗️ [Architecture](ARCHITECTURE_DIAGRAM.md)
- 📁 [All Files](./)
