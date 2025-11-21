# Supply Chain Multi-Agent System - Mermaid Diagrams

## System Architecture Diagram (Mermaid)

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI[Web Dashboard<br/>HTML/CSS/JavaScript]
    end
    
    subgraph "Application Layer"
        DS[Dashboard Server<br/>Python HTTP Server]
        MAS[Main Application System<br/>SupplyChainMultiAgentSystem]
    end
    
    subgraph "Agent Layer"
        SA[Sourcing Agent<br/>Supplier Eval, Procurement]
        IA[Inventory Agent<br/>Stock Management, Forecasting]
        LA[Logistics Agent<br/>Route Optimization, Delivery]
    end
    
    subgraph "Communication Layer"
        MB[Message Broker<br/>Agent Coordination]
    end
    
    subgraph "Core System"
        CS[Core Simulator<br/>Products, Suppliers, Warehouses]
        DSIM[Disruption Simulator<br/>Event Generation, Impact]
        AE[Adaptation Engine<br/>Strategy Selection, Response]
    end
    
    subgraph "Monitoring Layer"
        MS[Monitoring System<br/>Metrics, Alerts, Logs]
    end
    
    UI -->|HTTP/REST API| DS
    DS -->|Data Flow| MAS
    MAS --> SA
    MAS --> IA
    MAS --> LA
    SA --> MB
    IA --> MB
    LA --> MB
    MB --> CS
    CS --> DSIM
    DSIM --> AE
    AE --> MS
    MS --> DS
    DS -->|Updates| UI
    
    style UI fill:#e1f5ff
    style DS fill:#c8e6c9
    style MAS fill:#fff9c4
    style SA fill:#ffccbc
    style IA fill:#ffccbc
    style LA fill:#ffccbc
    style MB fill:#f3e5f5
    style CS fill:#e1bee7
    style DSIM fill:#ffe0b2
    style AE fill:#c5e1a5
    style MS fill:#b3e5fc
```

## Data Flow Diagram (Mermaid)

```mermaid
flowchart TD
    Start([System Start]) --> Init[Initialize System<br/>Load Configuration]
    Init --> Create[Create Entities<br/>Products, Suppliers, Warehouses]
    Create --> Setup[Setup Agents<br/>Sourcing, Inventory, Logistics]
    
    Setup --> Loop{Simulation Loop}
    
    Loop --> Step1[1. Run Simulation Step<br/>Update System State]
    Step1 --> Step2[2. Check Disruptions<br/>Generate Events]
    Step2 --> Step3[3. Trigger Adaptations<br/>Select Strategies]
    Step3 --> Step4[4. Agent Decisions<br/>Procurement, Stock, Routes]
    Step4 --> Step5[5. Update Metrics<br/>Performance, Logs]
    Step5 --> Step6[6. Dashboard Update<br/>Send Data, Refresh]
    
    Step6 --> Check{Continue?}
    Check -->|Yes| Loop
    Check -->|No| End([End Simulation])
    
    style Start fill:#4caf50
    style End fill:#f44336
    style Loop fill:#ff9800
    style Check fill:#2196f3
```

## Agent Interaction Diagram (Mermaid)

```mermaid
sequenceDiagram
    participant User
    participant Dashboard
    participant SourcingAgent
    participant InventoryAgent
    participant LogisticsAgent
    participant Simulator
    
    User->>Dashboard: Load Dashboard
    Dashboard->>Simulator: Get System State
    
    User->>Dashboard: Start Simulation
    Dashboard->>Simulator: Initialize
    
    loop Simulation Steps
        Simulator->>SourcingAgent: Order Request
        SourcingAgent->>Simulator: Supplier Evaluation
        SourcingAgent->>InventoryAgent: Stock Check Request
        InventoryAgent->>Simulator: Check Inventory
        InventoryAgent->>SourcingAgent: Inventory Levels
        SourcingAgent->>Simulator: Place Procurement Order
        Simulator->>LogisticsAgent: Delivery Request
        LogisticsAgent->>Simulator: Route Planning
        LogisticsAgent->>InventoryAgent: Update Stock
        LogisticsAgent->>SourcingAgent: Delivery Status
        Simulator->>Dashboard: Update Metrics
        Dashboard->>User: Display Updates
    end
```

## Component Architecture (Mermaid)

```mermaid
graph LR
    subgraph "Frontend"
        HTML[HTML5]
        CSS[CSS3]
        JS[JavaScript]
    end
    
    subgraph "Backend"
        PY[Python]
        HTTP[HTTP Server]
        API[REST API]
    end
    
    subgraph "Agents"
        SA[Sourcing]
        IA[Inventory]
        LA[Logistics]
    end
    
    subgraph "Core"
        SIM[Simulator]
        DIS[Disruption]
        ADA[Adaptation]
    end
    
    subgraph "Data"
        NUMPY[NumPy]
        PANDAS[Pandas]
        SCIPY[SciPy]
    end
    
    HTML --> HTTP
    CSS --> HTTP
    JS --> API
    HTTP --> PY
    API --> PY
    PY --> SA
    PY --> IA
    PY --> LA
    SA --> SIM
    IA --> SIM
    LA --> SIM
    SIM --> DIS
    DIS --> ADA
    SIM --> NUMPY
    SIM --> PANDAS
    SIM --> SCIPY
    
    style HTML fill:#e3f2fd
    style CSS fill:#e3f2fd
    style JS fill:#e3f2fd
    style PY fill:#c8e6c9
    style HTTP fill:#c8e6c9
    style API fill:#c8e6c9
    style SA fill:#ffccbc
    style IA fill:#ffccbc
    style LA fill:#ffccbc
    style SIM fill:#fff9c4
    style DIS fill:#ffe0b2
    style ADA fill:#c5e1a5
    style NUMPY fill:#f3e5f5
    style PANDAS fill:#f3e5f5
    style SCIPY fill:#f3e5f5
```

## System Deployment Architecture (Mermaid)

```mermaid
graph TB
    subgraph "Client Side"
        Browser[Web Browser]
    end
    
    subgraph "Server Side"
        WebServer[Web Server<br/>Port 8080]
        AppServer[Application Server<br/>Python]
    end
    
    subgraph "Application Components"
        Agents[Agent System]
        Simulator[Simulator Engine]
        Disruption[Disruption Handler]
        Monitoring[Monitoring System]
    end
    
    subgraph "Data Storage"
        Config[Configuration Files]
        Logs[Log Files]
        State[State Data]
    end
    
    Browser -->|HTTP Requests| WebServer
    WebServer -->|API Calls| AppServer
    AppServer --> Agents
    AppServer --> Simulator
    AppServer --> Disruption
    AppServer --> Monitoring
    Agents --> State
    Simulator --> State
    Monitoring --> Logs
    AppServer --> Config
    AppServer -->|Responses| WebServer
    WebServer -->|JSON Data| Browser
    
    style Browser fill:#e1f5ff
    style WebServer fill:#c8e6c9
    style AppServer fill:#fff9c4
    style Agents fill:#ffccbc
    style Simulator fill:#ffe0b2
    style Disruption fill:#ffccbc
    style Monitoring fill:#b3e5fc
    style Config fill:#f3e5f5
    style Logs fill:#f3e5f5
    style State fill:#f3e5f5
```

## Process Flow Diagram (Mermaid)

```mermaid
flowchart TD
    A[Start] --> B[Load Scenario Configuration]
    B --> C[Initialize System Entities]
    C --> D[Create Agents]
    D --> E[Setup Disruption Simulator]
    E --> F[Initialize Dashboard]
    F --> G{User Action}
    
    G -->|Start| H[Begin Simulation Loop]
    G -->|Pause| I[Pause Simulation]
    G -->|Reset| J[Reset System State]
    
    H --> K[Run Simulation Step]
    K --> L[Check for Disruptions]
    L --> M{Disruption?}
    M -->|Yes| N[Generate Disruption Event]
    M -->|No| O[Agent Decision Making]
    N --> P[Trigger Adaptation]
    P --> O
    O --> Q[Update System State]
    Q --> R[Calculate Metrics]
    R --> S[Update Dashboard]
    S --> T{Continue?}
    T -->|Yes| K
    T -->|No| U[End Simulation]
    
    I --> G
    J --> C
    
    style A fill:#4caf50
    style U fill:#f44336
    style H fill:#2196f3
    style M fill:#ff9800
    style T fill:#ff9800
```
