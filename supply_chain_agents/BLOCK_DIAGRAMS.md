# Supply Chain Multi-Agent System - Block Diagrams

## System Architecture Block Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                    SUPPLY CHAIN MULTI-AGENT SYSTEM                           │
│                         (Main Application Layer)                             │
└─────────────────────────────────────────────────────────────────────────────┘
                                    │
                    ┌───────────────┼───────────────┐
                    │               │               │
        ┌───────────▼────────┐  ┌──▼──────────┐  ┌─▼──────────────┐
        │                    │  │             │  │                │
        │  SOURCING AGENT    │  │ INVENTORY   │  │  LOGISTICS     │
        │                    │  │   AGENT     │  │    AGENT       │
        │  - Supplier Eval   │  │             │  │                │
        │  - Procurement     │  │ - Stock Mgmt│  │ - Route Opt    │
        │  - Demand Forecast │  │ - Reorder   │  │ - Delivery     │
        │  - Cost Analysis   │  │ - Forecasting│ │ - Transport    │
        └───────────┬────────┘  └──┬──────────┘  └─┬──────────────┘
                    │               │               │
                    └───────────────┼───────────────┘
                                    │
                    ┌───────────────▼───────────────┐
                    │                               │
                    │    MESSAGE BROKER /           │
                    │    COMMUNICATION LAYER        │
                    │                               │
                    │  - Agent Coordination         │
                    │  - Event Distribution         │
                    │  - State Synchronization      │
                    └───────────────┬───────────────┘
                                    │
        ┌───────────────────────────┼───────────────────────────┐
        │                           │                           │
┌───────▼────────┐        ┌─────────▼─────────┐      ┌─────────▼─────────┐
│                │        │                   │      │                   │
│   CORE        │        │  DISRUPTION       │      │   ADAPTATION      │
│   SIMULATOR   │        │  SIMULATOR        │      │   ENGINE          │
│               │        │                   │      │                   │
│ - Products    │        │ - Supplier Outage │      │ - Strategy Select │
│ - Suppliers   │        │ - Transport Delay │      │ - Response Exec   │
│ - Warehouses  │        │ - Demand Spike    │      │ - Recovery Mgmt   │
│ - Orders      │        │ - Route Blockage  │      │ - Performance     │
│ - State Mgmt  │        │ - Cost Increase   │      │   Monitoring      │
└───────┬───────┘        └─────────┬─────────┘      └─────────┬─────────┘
        │                          │                          │
        └──────────────────────────┼──────────────────────────┘
                                   │
                    ┌──────────────▼───────────────┐
                    │                               │
                    │    MONITORING & ALERTING      │
                    │         SYSTEM                │
                    │                               │
                    │  - Real-time Monitoring       │
                    │  - Performance Metrics        │
                    │  - Alert Generation           │
                    │  - Log Management             │
                    └───────────────┬───────────────┘
                                    │
                    ┌───────────────▼───────────────┐
                    │                               │
                    │    DASHBOARD & VISUALIZATION  │
                    │         LAYER                 │
                    │                               │
                    │  - Web Dashboard (HTML/CSS/JS)│
                    │  - Python Backend Server      │
                    │  - REST API Endpoints         │
                    │  - Real-time Data Updates     │
                    └───────────────┬───────────────┘
                                    │
                    ┌───────────────▼───────────────┐
                    │                               │
                    │    DATA & CONFIGURATION       │
                    │         LAYER                 │
                    │                               │
                    │  - Scenario Configurations    │
                    │  - Agent Parameters           │
                    │  - System Settings            │
                    │  - Historical Data            │
                    └───────────────────────────────┘
```

## Component Interaction Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          USER INTERFACE                                  │
│                    (Web Dashboard / Browser)                             │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │ HTTP/REST API
                               │ GET /api/data
                               │ POST /api/start
                               │ POST /api/pause
                               │ POST /api/reset
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                      DASHBOARD SERVER                                    │
│                    (Python HTTP Server)                                  │
│  - Handles API Requests                                                 │
│  - Manages Dashboard Data                                               │
│  - Coordinates Updates                                                  │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │
                               │ Data Flow
                               ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    MAIN APPLICATION SYSTEM                               │
│                  (SupplyChainMultiAgentSystem)                           │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
        ▼                      ▼                      ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│   SOURCING    │    │   INVENTORY   │    │   LOGISTICS   │
│     AGENT     │    │     AGENT     │    │     AGENT     │
│               │    │               │    │               │
│ - Evaluates   │    │ - Tracks      │    │ - Optimizes   │
│   Suppliers   │    │   Inventory   │    │   Routes      │
│ - Places      │    │ - Forecasts   │    │ - Schedules   │
│   Orders      │    │   Demand      │    │   Deliveries  │
│ - Manages     │    │ - Manages     │    │ - Tracks      │
│   Procurement │    │   Stock       │    │   Vehicles    │
└───────┬───────┘    └───────┬───────┘    └───────┬───────┘
        │                    │                    │
        │                    │                    │
        └────────────────────┼────────────────────┘
                             │
                             │ Agent Decisions
                             │ & Coordination
                             ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                    CORE SIMULATOR                                        │
│                  (SupplyChainSimulator)                                  │
│                                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                 │
│  │   Products   │  │  Suppliers   │  │  Warehouses  │                 │
│  │   Manager    │  │   Manager    │  │   Manager    │                 │
│  └──────────────┘  └──────────────┘  └──────────────┘                 │
│                                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                 │
│  │    Orders    │  │  Inventory   │  │   Routes     │                 │
│  │   Manager    │  │   Manager    │  │   Manager    │                 │
│  └──────────────┘  └──────────────┘  └──────────────┘                 │
└──────────────────────────────┬──────────────────────────────────────────┘
                               │
        ┌──────────────────────┼──────────────────────┐
        │                      │                      │
        ▼                      ▼                      ▼
┌───────────────┐    ┌───────────────┐    ┌───────────────┐
│  DISRUPTION   │    │  ADAPTATION   │    │  MONITORING   │
│  SIMULATOR    │    │    ENGINE     │    │    SYSTEM     │
│               │    │               │    │               │
│ - Generates   │    │ - Analyzes    │    │ - Tracks      │
│   Events      │    │   Disruptions │    │   Performance │
│ - Applies     │    │ - Selects     │    │ - Generates   │
│   Impacts     │    │   Strategies  │    │   Alerts      │
│ - Tracks      │    │ - Executes    │    │ - Logs        │
│   Duration    │    │   Responses   │    │   Events      │
└───────────────┘    └───────────────┘    └───────────────┘
```

## Data Flow Diagram

```
┌──────────────┐
│   SCENARIO   │
│  CONFIGURATION│
└──────┬───────┘
       │
       │ Load Configuration
       ▼
┌──────────────────────────────────────────────────────────┐
│              SYSTEM INITIALIZATION                       │
│  - Create Products, Suppliers, Warehouses               │
│  - Initialize Agents                                    │
│  - Setup Disruption Simulator                           │
│  - Configure Adaptation Engine                          │
└──────┬───────────────────────────────────────────────────┘
       │
       │ Start Simulation
       ▼
┌──────────────────────────────────────────────────────────┐
│              SIMULATION LOOP                             │
│                                                          │
│  ┌────────────────────────────────────────────┐        │
│  │  1. Run Simulation Step                    │        │
│  │     - Update System State                  │        │
│  │     - Process Orders                       │        │
│  │     - Update Inventory                     │        │
│  └──────────────┬─────────────────────────────┘        │
│                 │                                        │
│                 ▼                                        │
│  ┌────────────────────────────────────────────┐        │
│  │  2. Check for Disruptions                  │        │
│  │     - Generate Disruption Events           │        │
│  │     - Apply Impact to System               │        │
│  └──────────────┬─────────────────────────────┘        │
│                 │                                        │
│                 ▼                                        │
│  ┌────────────────────────────────────────────┐        │
│  │  3. Trigger Adaptations                    │        │
│  │     - Analyze Disruption                   │        │
│  │     - Select Response Strategy             │        │
│  │     - Execute Adaptation                   │        │
│  └──────────────┬─────────────────────────────┘        │
│                 │                                        │
│                 ▼                                        │
│  ┌────────────────────────────────────────────┐        │
│  │  4. Agent Decision Making                  │        │
│  │     - Sourcing Agent: Procurement          │        │
│  │     - Inventory Agent: Stock Management    │        │
│  │     - Logistics Agent: Route Optimization  │        │
│  └──────────────┬─────────────────────────────┘        │
│                 │                                        │
│                 ▼                                        │
│  ┌────────────────────────────────────────────┐        │
│  │  5. Update Metrics & Logs                  │        │
│  │     - Performance Metrics                  │        │
│  │     - System Logs                          │        │
│  │     - Alert Generation                     │        │
│  └──────────────┬─────────────────────────────┘        │
│                 │                                        │
│                 ▼                                        │
│  ┌────────────────────────────────────────────┐        │
│  │  6. Dashboard Update                       │        │
│  │     - Send Data to Dashboard               │        │
│  │     - Update Visualizations                │        │
│  │     - Refresh Metrics                      │        │
│  └────────────────────────────────────────────┘        │
│                 │                                        │
│                 └───────────┐                           │
│                             │                           │
│                             ▼                           │
│                    Continue Loop?                       │
│                       Yes/No                            │
└──────────────────────────────────────────────────────────┘
```

## Agent Communication Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                    AGENT COMMUNICATION FLOW                           │
└──────────────────────────────────────────────────────────────────────┘

        ┌──────────────┐         ┌──────────────┐         ┌──────────────┐
        │   SOURCING   │         │   INVENTORY  │         │   LOGISTICS  │
        │    AGENT     │         │    AGENT     │         │    AGENT     │
        └──────┬───────┘         └──────┬───────┘         └──────┬───────┘
               │                        │                        │
               │ 1. Order Request       │                        │
               ├───────────────────────►│                        │
               │                        │                        │
               │                        │ 2. Stock Check         │
               │                        │ 3. Inventory Level     │
               │                        ├───────────────────────►│
               │                        │                        │
               │ 4. Procurement Order   │                        │ 5. Delivery Request
               │ 6. Supplier Selection  │                        │ 7. Route Planning
               │                        │                        │
               │                        │ 8. Stock Update        │
               │                        │◄───────────────────────┤
               │                        │                        │
               │ 9. Delivery Status     │                        │
               │◄────────────────────────────────────────────────┤
               │                        │                        │
               │                        │                        │
        ┌──────▼────────────────────────▼────────────────────────▼──────┐
        │                    SYSTEM STATE                               │
        │                  (Shared Context)                             │
        │  - Current Inventory Levels                                   │
        │  - Active Orders                                              │
        │  - Supplier Status                                            │
        │  - Warehouse Capacity                                         │
        │  - Delivery Status                                            │
        └───────────────────────────────────────────────────────────────┘
```

## Technology Stack Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                    TECHNOLOGY STACK                                   │
└──────────────────────────────────────────────────────────────────────┘

┌────────────────────────────────────────────────────────────────────┐
│                        FRONTEND LAYER                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │
│  │     HTML5    │  │     CSS3     │  │  JavaScript  │            │
│  │   Structure  │  │   Styling    │  │   Logic      │            │
│  └──────────────┘  └──────────────┘  └──────────────┘            │
└────────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/REST
                              ▼
┌────────────────────────────────────────────────────────────────────┐
│                     BACKEND SERVER LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │
│  │   Python     │  │  HTTP Server │  │   REST API   │            │
│  │   Backend    │  │   (Built-in) │  │  Endpoints   │            │
│  └──────────────┘  └──────────────┘  └──────────────┘            │
└────────────────────────────────────────────────────────────────────┘
                              │
                              │
                              ▼
┌────────────────────────────────────────────────────────────────────┐
│                    CORE APPLICATION LAYER                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │
│  │   Agents     │  │  Simulator   │  │  Disruption  │            │
│  │   (Python)   │  │   (Python)   │  │  (Python)    │            │
│  └──────────────┘  └──────────────┘  └──────────────┘            │
└────────────────────────────────────────────────────────────────────┘
                              │
                              │
                              ▼
┌────────────────────────────────────────────────────────────────────┐
│                      DATA & LIBRARIES                                │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │
│  │   NumPy      │  │   Pandas     │  │  SciPy       │            │
│  │  (Math)      │  │  (Data)      │  │ (Optimize)   │            │
│  └──────────────┘  └──────────────┘  └──────────────┘            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐            │
│  │ Scikit-learn │  │  Plotly      │  │   Pydantic   │            │
│  │   (ML)       │  │ (Viz)        │  │ (Validation) │            │
│  └──────────────┘  └──────────────┘  └──────────────┘            │
└────────────────────────────────────────────────────────────────────┘
```
