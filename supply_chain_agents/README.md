# Supply Chain Multi-Agent System

A sophisticated multi-agent system that simulates and optimizes supply chain decisions including sourcing, inventory management, and logistics while adapting to disruptions in real-time.

## 🚀 Features

### Multi-Agent Architecture
- **Sourcing Agent**: Handles supplier selection, procurement, and supplier relationship management
- **Inventory Agent**: Manages stock levels, demand forecasting, and inventory optimization
- **Logistics Agent**: Optimizes transportation routes, delivery scheduling, and logistics operations

### Real-Time Adaptation
- **Disruption Simulation**: Simulates various supply chain disruptions (supplier outages, transport delays, demand spikes, etc.)
- **Adaptation Engine**: Automatically triggers adaptation strategies when disruptions occur
- **Performance Monitoring**: Real-time tracking of agent decisions and system performance

### Interactive Dashboard
- **Real-time Visualization**: Live charts showing inventory levels, delivery performance, and supplier metrics
- **Agent Decision Log**: Track all agent decisions and their outcomes
- **Alert System**: Monitor critical events and performance issues
- **System Metrics**: Comprehensive performance analytics

### Predefined Scenarios
- **Basic Simulation**: Simple supply chain with basic products and suppliers
- **Disruption Testing**: Scenario designed to test disruption handling capabilities
- **High Demand**: High demand patterns with seasonal variations
- **Supplier Crisis**: Supplier crisis management testing
- **Logistics Challenge**: Complex logistics optimization scenarios
- **Multi-Product**: Complex scenario with multiple product categories

## 📋 Requirements

- Python 3.8+
- Required packages listed in `requirements.txt`

## 🛠️ Installation

1. Clone or download the project
2. Install dependencies:
```bash
pip install -r requirements.txt
```

## 🎯 Quick Start

### Run Example Scenario
```bash
python main.py --example
```

### Run Interactive Dashboard
```bash
python main.py --dashboard
```
Then open http://localhost:8050 in your browser

### Run Custom Simulation
```bash
python main.py --scenario disruption_test --steps 100
```

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Supply Chain Simulator                   │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│  │   Sourcing  │  │  Inventory   │  │  Logistics   │       │
│  │    Agent    │  │    Agent     │  │    Agent     │       │
│  └─────────────┘  └─────────────┘  └─────────────┘       │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│  │ Disruption  │  │ Adaptation   │  │   Message    │       │
│  │ Simulator   │  │   Engine     │  │   Broker     │       │
│  └─────────────┘  └─────────────┘  └─────────────┘       │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│  │  Dashboard  │  │   Monitor    │  │   Alerts    │       │
│  │             │  │             │  │   System    │       │
│  └─────────────┘  └─────────────┘  └─────────────┘       │
└─────────────────────────────────────────────────────────────┘
```

## 🤖 Agent Capabilities

### Sourcing Agent
- **Supplier Evaluation**: Multi-criteria supplier scoring (cost, reliability, lead time, quality, capacity)
- **Procurement Planning**: Automated procurement decisions based on inventory levels
- **Demand Forecasting**: Advanced demand forecasting using machine learning
- **Supplier Relationship Management**: Track supplier performance and maintain relationships
- **Disruption Response**: Automatically switch to alternative suppliers during disruptions

### Inventory Agent
- **Stock Management**: Real-time inventory tracking across multiple warehouses
- **Demand Forecasting**: Multiple forecasting methods (moving average, trend analysis, seasonality)
- **Reorder Point Optimization**: Dynamic reorder point calculation based on service levels
- **Inventory Optimization**: Economic order quantity and safety stock optimization
- **Performance Metrics**: Inventory turnover, service level, stockout tracking

### Logistics Agent
- **Route Optimization**: Advanced routing algorithms (nearest neighbor, 2-opt improvement)
- **Delivery Planning**: Multi-constraint delivery planning (capacity, time windows, priority)
- **Transportation Management**: Vehicle capacity, fuel costs, driver costs optimization
- **Real-time Tracking**: Delivery progress monitoring and status updates
- **Disruption Handling**: Alternative routing, expedited delivery, load redistribution

## 🔄 Disruption Types

The system simulates various types of disruptions:

1. **Supplier Outage**: Complete or partial supplier unavailability
2. **Transport Delay**: Delays in transportation and delivery
3. **Demand Spike**: Sudden increases in demand
4. **Warehouse Outage**: Warehouse capacity or availability issues
5. **Cost Increase**: Unexpected cost increases from suppliers
6. **Lead Time Delay**: Extended supplier lead times
7. **Route Blockage**: Transportation route disruptions
8. **Vehicle Breakdown**: Vehicle availability issues
9. **Weather Delay**: Weather-related transportation delays
10. **Quality Issues**: Product quality problems

## 📈 Adaptation Strategies

When disruptions occur, the system automatically triggers adaptation strategies:

### Supplier Outage
- Activate backup suppliers
- Increase safety stock
- Expedite alternative sourcing

### Transport Delay
- Use alternative routes
- Expedite critical deliveries
- Use local distribution

### Demand Spike
- Increase production capacity
- Expedite procurement
- Implement demand management

### Warehouse Outage
- Redistribute inventory
- Use temporary storage
- Expedite repairs

## 🎮 Usage Examples

### Basic Simulation
```python
from main import SupplyChainMultiAgentSystem

# Initialize system
system = SupplyChainMultiAgentSystem()
await system.initialize_system("basic_simulation")

# Run simulation
results = await system.run_simulation(steps=100)
```

### Custom Disruption
```python
# Create custom disruption
disruption = system.create_custom_disruption(
    disruption_type="supplier_outage",
    severity=0.8,
    affected_entities=["supplier_1"],
    duration_hours=48
)
```

### Dashboard Integration
```python
# Run dashboard
system.run_dashboard(port=8050)
```

## 📁 Project Structure

```
supply_chain_agents/
├── core.py                    # Core data models and base agent framework
├── agents/
│   ├── sourcing_agent.py      # Sourcing agent implementation
│   ├── inventory_agent.py     # Inventory agent implementation
│   └── logistics_agent.py     # Logistics agent implementation
├── simulation/
│   └── disruption_simulator.py # Disruption simulation and adaptation
├── visualization/
│   └── dashboard.py           # Interactive dashboard
├── config/
│   └── scenarios.py           # Scenario configurations
├── main.py                    # Main application
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🔧 Configuration

### Scenario Configuration
Scenarios are defined in `config/scenarios.py` and can be customized:

```python
custom_scenario = {
    'name': 'Custom Scenario',
    'description': 'Custom supply chain scenario',
    'duration_hours': 168,
    'products': [...],
    'suppliers': [...],
    'warehouses': [...],
    'disruption_probabilities': {...}
}
```

### Agent Parameters
Agent behavior can be customized through parameters:

```python
# Inventory agent parameters
inventory_agent.set_product_parameters(
    product_id="product_a",
    reorder_point=50,
    max_stock=200,
    lead_time=7,
    holding_cost=0.1,
    stockout_cost=10.0
)
```

## 📊 Performance Metrics

The system tracks various performance metrics:

- **Service Level**: On-time delivery percentage
- **Inventory Turnover**: How quickly inventory is sold
- **Cost Efficiency**: Total cost optimization
- **Supplier Performance**: Reliability and quality scores
- **Delivery Performance**: On-time delivery rates and average delivery times
- **Disruption Impact**: Frequency and severity of disruptions
- **Adaptation Success**: Success rate of adaptation strategies

## 🚨 Alert System

The system includes an intelligent alert system that monitors:

- High disruption counts
- Warehouse capacity utilization
- Service level degradation
- Cost increases
- Supplier reliability issues
- Delivery delays

## 🔍 Monitoring and Analytics

### Real-time Monitoring
- Live system state tracking
- Agent performance metrics
- Disruption event logging
- Adaptation strategy effectiveness

### Historical Analytics
- Performance trend analysis
- Disruption pattern analysis
- Cost optimization tracking
- Service level monitoring

## 🎯 Use Cases

This system is ideal for:

1. **Supply Chain Optimization**: Testing different strategies and configurations
2. **Disruption Planning**: Preparing for and testing response to disruptions
3. **Performance Analysis**: Understanding system behavior under various conditions
4. **Training and Education**: Learning about supply chain management
5. **Research and Development**: Developing new supply chain strategies

## 🤝 Contributing

This is a demonstration project showcasing multi-agent systems in supply chain management. Feel free to extend and modify the code for your specific needs.

## 📝 License

This project is provided as-is for educational and demonstration purposes.

## 🔮 Future Enhancements

Potential future enhancements include:

- Machine learning integration for better predictions
- More sophisticated optimization algorithms
- Integration with real supply chain data
- Advanced visualization features
- Multi-objective optimization
- Risk assessment and mitigation strategies
- Integration with IoT sensors and real-time data

---

**Note**: This is a simulation system designed for demonstration and educational purposes. For production use, additional validation, testing, and integration with real systems would be required.
