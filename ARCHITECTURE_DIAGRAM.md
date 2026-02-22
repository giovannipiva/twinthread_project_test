# 🏗️ HVAC Alarm Analyzer - Architecture Diagram

## 📊 System Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        TT[Twinthread API<br/>Alarms & Datapoints]
        PDF[PDF Documents<br/>12 Manuals + WO]
    end

    subgraph "n8n Workflows"
        SETUP[Setup Workflow<br/>One-Time]
        MAIN[Main Workflow<br/>Every 12h]
    end

    subgraph "AI/ML Layer"
        PC[Pinecone Assistant<br/>RAG Knowledge Base]
        CLAUDE[Claude 3.5 Sonnet<br/>Analysis Engine]
    end

    subgraph "Output"
        HTML[HTML Report]
        EMAIL[Email Notifications]
        SLACK[Slack/Teams Alerts]
    end

    PDF -->|Extract Text| SETUP
    SETUP -->|Upload Embeddings| PC

    MAIN -->|1. Extract Alarms| TT
    TT -->|CSV Alarms| MAIN
    MAIN -->|2. Filter HVAC| MAIN
    MAIN -->|3. Fetch Datapoints| TT
    TT -->|Time-Series Data| MAIN
    MAIN -->|4. Query Context| PC
    PC -->|Relevant Docs| MAIN
    MAIN -->|5. Analyze| CLAUDE
    CLAUDE -->|Recommendations| MAIN
    MAIN -->|6. Generate| HTML
    MAIN -->|7. Notify| EMAIL
    MAIN -->|7. Notify| SLACK

    style TT fill:#3498db,color:#fff
    style PC fill:#e74c3c,color:#fff
    style CLAUDE fill:#9b59b6,color:#fff
    style MAIN fill:#2ecc71,color:#fff
```

---

## 🔄 Main Workflow - Detailed Flow

```mermaid
sequenceDiagram
    participant Trigger as Schedule Trigger<br/>(Every 12h)
    participant Script as Python Script<br/>extract_datapoints.py
    participant TT as Twinthread API
    participant Parser as Data Parser
    participant RAG as Pinecone RAG
    participant AI as Claude AI
    participant Output as Report Generator

    Trigger->>Script: Execute extraction
    Script->>TT: POST /Search/AlertIndex<br/>(Last 12h, Status=Active)
    TT-->>Script: CSV with alarms
    Script-->>Parser: alarms_TIMESTAMP.csv

    Parser->>Parser: Filter HVAC keywords<br/>(AC-, HVAC, Cooling)
    Parser->>Parser: Parse machine names<br/>(Regex extraction)

    loop For Each HVAC Alarm
        Parser->>TT: POST /Asset/TrendData<br/>(Machine datapoints, 5h)
        TT-->>Parser: Time-series data

        Parser->>RAG: Query manuals + WO<br/>(Machine, alarm type)
        RAG-->>Parser: Relevant documentation

        Parser->>AI: Analyze alarm + data + docs
        AI-->>Parser: Diagnosis + Recommendations
    end

    Parser->>Output: Aggregate all results
    Output->>Output: Generate HTML report
    Output-->>Trigger: Save & Notify
```

---

## 🏛️ Component Architecture

```mermaid
graph LR
    subgraph "n8n Core"
        T[Trigger Node<br/>Schedule/Manual]
        E[Execute Node<br/>Python Script]
        H1[HTTP Node<br/>Twinthread Auth]
        H2[HTTP Node<br/>Fetch Data]
        H3[HTTP Node<br/>Pinecone Query]
        H4[HTTP Node<br/>Claude API]
        C[Code Node<br/>Processing Logic]
        F[File Node<br/>Save Report]
    end

    subgraph "External Services"
        TT_API[Twinthread<br/>REST API]
        PC_API[Pinecone<br/>Assistant API]
        CL_API[Claude<br/>Messages API]
    end

    T --> E
    E --> H1
    H1 --> TT_API
    H1 --> C
    C --> H2
    H2 --> TT_API
    C --> H3
    H3 --> PC_API
    H3 --> H4
    H4 --> CL_API
    H4 --> C
    C --> F

    style T fill:#f39c12,color:#fff
    style E fill:#3498db,color:#fff
    style C fill:#2ecc71,color:#fff
    style TT_API fill:#34495e,color:#fff
    style PC_API fill:#e74c3c,color:#fff
    style CL_API fill:#9b59b6,color:#fff
```

---

## 🔐 Authentication Flow

```mermaid
sequenceDiagram
    participant n8n
    participant TT as Twinthread Auth
    participant API as Twinthread API
    participant PC as Pinecone
    participant Claude

    n8n->>TT: POST /Token<br/>username + password
    TT-->>n8n: Bearer token (1h validity)

    n8n->>API: POST /Search/AlertIndex<br/>Authorization: Bearer {token}
    API-->>n8n: Alarms data

    n8n->>API: POST /Asset/TrendData<br/>Authorization: Bearer {token}
    API-->>n8n: Datapoints

    n8n->>PC: POST /mcp/assistants/{name}<br/>Authorization: Bearer {pinecone_key}
    PC-->>n8n: RAG context

    n8n->>Claude: POST /v1/messages<br/>x-api-key: {claude_key}
    Claude-->>n8n: Analysis result
```

---

## 📦 Data Flow Architecture

```mermaid
graph TD
    A[Raw Alarms<br/>JSON] -->|Filter| B[HVAC Alarms<br/>Filtered JSON]
    B -->|Parse| C[Structured Data<br/>Machine Info]
    C -->|Enrich| D[Enhanced Data<br/>+ Datapoints]
    D -->|Augment| E[Contextual Data<br/>+ RAG Docs]
    E -->|Analyze| F[Analysis Results<br/>+ Recommendations]
    F -->|Format| G[HTML Report]
    G -->|Distribute| H[Stakeholders]

    style A fill:#ecf0f1,color:#000
    style B fill:#3498db,color:#fff
    style C fill:#f39c12,color:#fff
    style D fill:#2ecc71,color:#fff
    style E fill:#e74c3c,color:#fff
    style F fill:#9b59b6,color:#fff
    style G fill:#1abc9c,color:#fff
    style H fill:#34495e,color:#fff
```

---

## 🗄️ Knowledge Base Structure (Pinecone)

```mermaid
graph TB
    subgraph "Pinecone Assistant"
        IDX[Vector Index<br/>hvac-knowledge]

        subgraph "Document Types"
            MAN[Manuals<br/>BARD Technical Docs]
            WO[Workorders<br/>Historical Repairs]
            SOW[SOW Documents<br/>Service Specs]
        end

        subgraph "Embeddings"
            EMB[text-embedding-ada-002<br/>1536 dimensions]
        end
    end

    MAN -->|Chunked & Embedded| IDX
    WO -->|Chunked & Embedded| IDX
    SOW -->|Chunked & Embedded| IDX
    IDX -->|Semantic Search| EMB
    EMB -->|Top-K Results| QUERY[RAG Query Response]

    style IDX fill:#e74c3c,color:#fff
    style EMB fill:#3498db,color:#fff
    style QUERY fill:#2ecc71,color:#fff
```

---

## 🔄 Error Handling & Retry Logic

```mermaid
graph TD
    START[Workflow Start] --> AUTH[Get Auth Token]
    AUTH -->|Success| FETCH[Fetch Alarms]
    AUTH -->|Fail| RETRY1{Retry < 3?}
    RETRY1 -->|Yes| AUTH
    RETRY1 -->|No| ERROR1[Error: Auth Failed]

    FETCH -->|Success| FILTER[Filter HVAC]
    FETCH -->|Fail| RETRY2{Retry < 3?}
    RETRY2 -->|Yes| FETCH
    RETRY2 -->|No| ERROR2[Error: Fetch Failed]

    FILTER -->|Success| LOOP[Process Each Alarm]
    FILTER -->|No Alarms| END1[End: No HVAC Alarms]

    LOOP --> RAG[Query RAG]
    RAG -->|Success| AI[Claude Analysis]
    RAG -->|Fail| SKIP1[Skip RAG, Use Default Context]
    SKIP1 --> AI

    AI -->|Success| REPORT[Generate Report]
    AI -->|Fail| RETRY3{Retry < 2?}
    RETRY3 -->|Yes| AI
    RETRY3 -->|No| PARTIAL[Generate Partial Report]

    REPORT --> NOTIFY[Send Notifications]
    PARTIAL --> NOTIFY
    NOTIFY --> END2[End: Success]

    style START fill:#2ecc71,color:#fff
    style ERROR1 fill:#e74c3c,color:#fff
    style ERROR2 fill:#e74c3c,color:#fff
    style END1 fill:#f39c12,color:#000
    style END2 fill:#2ecc71,color:#fff
```

---

## 📊 Monitoring & Observability

```mermaid
graph LR
    subgraph "n8n Execution"
        WF[Workflow Runs]
        LOGS[Execution Logs]
        METRICS[Performance Metrics]
    end

    subgraph "External Monitoring"
        DB[Database<br/>Execution History]
        DASH[Dashboard<br/>Grafana/PowerBI]
        ALERT[Alert System<br/>PagerDuty/Opsgenie]
    end

    WF --> LOGS
    WF --> METRICS
    LOGS --> DB
    METRICS --> DB
    DB --> DASH
    DASH -->|Anomaly Detection| ALERT

    style WF fill:#3498db,color:#fff
    style LOGS fill:#95a5a6,color:#fff
    style METRICS fill:#2ecc71,color:#fff
    style DASH fill:#9b59b6,color:#fff
    style ALERT fill:#e74c3c,color:#fff
```

---

## 🎯 Deployment Topology

```mermaid
graph TB
    subgraph "Production Environment"
        N8N[n8n Cloud<br/>or Self-Hosted]

        subgraph "External APIs"
            TT_PROD[Twinthread Production<br/>ttappusw.insight.connect.aveva.com]
            PC_PROD[Pinecone Production<br/>prod-1-data.ke.pinecone.io]
            CL_PROD[Claude API<br/>api.anthropic.com]
        end

        subgraph "Storage"
            FS[File System<br/>Reports & Logs]
            S3[Cloud Storage<br/>Optional Backup]
        end
    end

    N8N -->|HTTPS| TT_PROD
    N8N -->|HTTPS| PC_PROD
    N8N -->|HTTPS| CL_PROD
    N8N -->|Write| FS
    FS -.->|Sync| S3

    subgraph "Proxy Layer"
        PROXY[Corporate Proxy<br/>127.0.0.1:9000]
    end

    N8N -.->|Via Proxy| TT_PROD

    style N8N fill:#2ecc71,color:#fff
    style TT_PROD fill:#34495e,color:#fff
    style PC_PROD fill:#e74c3c,color:#fff
    style CL_PROD fill:#9b59b6,color:#fff
    style PROXY fill:#95a5a6,color:#fff
```

---

## 📈 Scalability Architecture

```mermaid
graph TB
    subgraph "Horizontal Scaling"
        LB[Load Balancer]
        N1[n8n Instance 1]
        N2[n8n Instance 2]
        N3[n8n Instance N]
    end

    subgraph "Data Layer"
        CACHE[Redis Cache<br/>Token & Results]
        QUEUE[Message Queue<br/>RabbitMQ/SQS]
        DB[PostgreSQL<br/>Execution History]
    end

    LB --> N1
    LB --> N2
    LB --> N3

    N1 --> CACHE
    N2 --> CACHE
    N3 --> CACHE

    N1 --> QUEUE
    N2 --> QUEUE
    N3 --> QUEUE

    QUEUE --> DB

    style LB fill:#3498db,color:#fff
    style CACHE fill:#e74c3c,color:#fff
    style QUEUE fill:#f39c12,color:#fff
    style DB fill:#2ecc71,color:#fff
```

---

## 🔐 Security Architecture

```mermaid
graph TB
    subgraph "Security Layers"
        subgraph "Authentication"
            OAUTH[OAuth 2.0<br/>Twinthread]
            API_KEY[API Keys<br/>Pinecone + Claude]
        end

        subgraph "Encryption"
            TLS[TLS 1.3<br/>In Transit]
            VAULT[Secrets Manager<br/>At Rest]
        end

        subgraph "Access Control"
            RBAC[Role-Based Access<br/>n8n Permissions]
            AUDIT[Audit Logs<br/>Compliance]
        end
    end

    subgraph "Network Security"
        FW[Firewall<br/>Corporate Network]
        PROXY2[Proxy<br/>Outbound Filtering]
        WAF[WAF<br/>API Protection]
    end

    OAUTH --> TLS
    API_KEY --> VAULT
    TLS --> FW
    FW --> PROXY2
    RBAC --> AUDIT

    style OAUTH fill:#3498db,color:#fff
    style TLS fill:#2ecc71,color:#fff
    style VAULT fill:#e74c3c,color:#fff
    style RBAC fill:#9b59b6,color:#fff
    style FW fill:#95a5a6,color:#fff
```

---

## 📝 Notes

- **Diagrams rendered with Mermaid.js** (GitHub native support)
- **View online**: Paste in https://mermaid.live
- **Export**: Use mermaid-cli for PNG/SVG

```bash
# Install mermaid-cli
npm install -g @mermaid-js/mermaid-cli

# Generate PNG
mmdc -i ARCHITECTURE_DIAGRAM.md -o architecture.png
```

---

*Architecture designed for scalability, security, and maintainability.*
