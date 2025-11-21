"""
Simple Demo Script for Supply Chain Multi-Agent System
Shows the system in action without dashboard dependencies
"""

import asyncio
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core import SupplyChainSimulator, Product, Supplier, Warehouse
from agents.sourcing_agent import SourcingAgent
from agents.inventory_agent import InventoryAgent
from agents.logistics_agent import LogisticsAgent
from simulation.disruption_simulator import DisruptionSimulator, AdaptationEngine


async def run_simple_demo():
    """Run a simple demonstration of the system"""
    print("🚀 SUPPLY CHAIN MULTI-AGENT SYSTEM DEMO")
    print("=" * 50)
    
    # Create simulator
    simulator = SupplyChainSimulator()
    print("✓ Simulator created")
    
    # Create agents
    sourcing_agent = SourcingAgent()
    inventory_agent = InventoryAgent()
    logistics_agent = LogisticsAgent()
    print("✓ Agents created")
    
    # Add agents to simulator
    simulator.add_agent(sourcing_agent)
    simulator.add_agent(inventory_agent)
    simulator.add_agent(logistics_agent)
    print("✓ Agents added to simulator")
    
    # Create test entities
    product_a = Product(
        id="product_a",
        name="Electronics Product",
        category="electronics",
        unit_cost=100.0,
        weight=1.0,
        volume=0.5,
        shelf_life_days=365,
        demand_pattern="stable"
    )
    
    product_b = Product(
        id="product_b",
        name="Clothing Item",
        category="clothing",
        unit_cost=25.0,
        weight=0.3,
        volume=0.1,
        shelf_life_days=180,
        demand_pattern="seasonal"
    )
    
    supplier_1 = Supplier(
        id="supplier_1",
        name="Electronics Supplier",
        location=(40.7128, -74.0060),  # NYC
        reliability_score=0.9,
        lead_time_days=7,
        capacity_limit=1000,
        cost_multiplier=1.0,
        is_active=True
    )
    
    supplier_2 = Supplier(
        id="supplier_2",
        name="Clothing Supplier",
        location=(34.0522, -118.2437),  # LA
        reliability_score=0.85,
        lead_time_days=5,
        capacity_limit=2000,
        cost_multiplier=1.1,
        is_active=True
    )
    
    warehouse_1 = Warehouse(
        id="warehouse_1",
        name="East Coast Warehouse",
        location=(40.7589, -73.9851),  # NYC
        capacity=5000,
        operating_cost_per_day=1000.0
    )
    
    warehouse_2 = Warehouse(
        id="warehouse_2",
        name="West Coast Warehouse",
        location=(37.7749, -122.4194),  # SF
        capacity=3000,
        operating_cost_per_day=800.0
    )
    
    # Add entities to simulator
    simulator.add_product(product_a)
    simulator.add_product(product_b)
    simulator.add_supplier(supplier_1)
    simulator.add_supplier(supplier_2)
    simulator.add_warehouse(warehouse_1)
    simulator.add_warehouse(warehouse_2)
    print("✓ Entities created and added")
    
    # Setup supplier relationships
    sourcing_agent.add_supplier_relationship("supplier_1", {
        'base_cost': 100.0,
        'base_lead_time': 7,
        'cost_multiplier': 1.0,
        'capacity_limit': 1000,
        'is_active': True
    })
    
    sourcing_agent.add_supplier_relationship("supplier_2", {
        'base_cost': 25.0,
        'base_lead_time': 5,
        'cost_multiplier': 1.1,
        'capacity_limit': 2000,
        'is_active': True
    })
    print("✓ Supplier relationships setup")
    
    # Initialize inventory
    inventory_agent.initialize_inventory("product_a", "warehouse_1", 100)
    inventory_agent.initialize_inventory("product_a", "warehouse_2", 50)
    inventory_agent.initialize_inventory("product_b", "warehouse_1", 200)
    inventory_agent.initialize_inventory("product_b", "warehouse_2", 150)
    print("✓ Inventory initialized")
    
    # Setup product parameters
    inventory_agent.set_product_parameters("product_a", reorder_point=50, max_stock=200)
    inventory_agent.set_product_parameters("product_b", reorder_point=100, max_stock=300)
    print("✓ Product parameters configured")
    
    # Initialize disruption simulator
    disruption_simulator = DisruptionSimulator(simulator)
    adaptation_engine = AdaptationEngine(simulator)
    print("✓ Disruption simulation initialized")
    
    # Run simulation with disruptions
    print("\n🔄 Running simulation with disruptions...")
    disruptions_occurred = 0
    adaptations_triggered = 0
    
    for step in range(20):
        # Run simulation step
        await simulator.run_simulation_step()
        
        # Simulate disruptions
        disruptions = await disruption_simulator.simulate_disruptions(step)
        disruptions_occurred += len(disruptions)
        
        # Trigger adaptations for new disruptions
        for disruption in disruptions:
            adaptation_result = await adaptation_engine.trigger_adaptation(disruption)
            if adaptation_result['success']:
                adaptations_triggered += 1
        
        # Collect agent decisions
        context = simulator.get_system_state()
        for agent_id, agent in simulator.agents.items():
            decisions = await agent.make_decision(context)
            if decisions and step % 5 == 0:  # Show decisions every 5 steps
                print(f"  Step {step+1}: {agent_id} made {len(decisions)} decisions")
        
        if step % 5 == 0:
            print(f"  Step {step+1}: System running...")
    
    print("✅ Simulation completed!")
    
    # Show results
    system_state = simulator.get_system_state()
    print(f"\n📊 Simulation Results:")
    print(f"   - Steps completed: {system_state['simulation_step']}")
    print(f"   - Disruptions occurred: {disruptions_occurred}")
    print(f"   - Adaptations triggered: {adaptations_triggered}")
    print(f"   - Active disruptions: {system_state['active_disruptions']}")
    print(f"   - Total orders: {system_state['total_orders']}")
    
    # Show agent performance
    print(f"\n🤖 Agent Performance:")
    for agent_id, agent in simulator.agents.items():
        performance = agent.get_performance_summary()
        print(f"   - {agent_id}:")
        for metric, data in performance.items():
            print(f"     • {metric}: {data['current']:.2f} (avg: {data['average']:.2f})")
    
    # Show disruption statistics
    disruption_stats = disruption_simulator.get_disruption_statistics()
    print(f"\n⚠️  Disruption Statistics:")
    print(f"   - Total disruptions: {disruption_stats.get('total_disruptions', 0)}")
    print(f"   - Active disruptions: {disruption_stats.get('active_disruptions', 0)}")
    if disruption_stats.get('most_common_type'):
        print(f"   - Most common type: {disruption_stats['most_common_type']}")
    
    # Show adaptation statistics
    adaptation_stats = adaptation_engine.get_adaptation_statistics()
    print(f"\n🔄 Adaptation Statistics:")
    print(f"   - Total adaptations: {adaptation_stats.get('total_adaptations', 0)}")
    print(f"   - Successful adaptations: {adaptation_stats.get('successful_adaptations', 0)}")
    print(f"   - Success rate: {adaptation_stats.get('success_rate', 0):.1%}")
    
    print("\n🎉 Demo completed successfully!")
    print("\nThis demonstrates:")
    print("✓ Multi-agent coordination")
    print("✓ Real-time decision making")
    print("✓ Disruption simulation and adaptation")
    print("✓ Performance monitoring")
    print("✓ Supply chain optimization")
    
    return simulator


if __name__ == "__main__":
    asyncio.run(run_simple_demo())
