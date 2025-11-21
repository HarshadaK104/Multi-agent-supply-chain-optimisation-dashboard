"""
Simple test script to verify the supply chain multi-agent system works
"""

import asyncio
import sys
import os

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core import SupplyChainSimulator, Product, Supplier, Warehouse
from agents.sourcing_agent import SourcingAgent
from agents.inventory_agent import InventoryAgent
from agents.logistics_agent import LogisticsAgent


async def test_basic_functionality():
    """Test basic system functionality"""
    print("Testing Supply Chain Multi-Agent System...")
    
    try:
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
        product = Product(
            id="test_product",
            name="Test Product",
            category="test",
            unit_cost=50.0,
            weight=1.0,
            volume=0.5
        )
        
        supplier = Supplier(
            id="test_supplier",
            name="Test Supplier",
            location=(40.7128, -74.0060),
            reliability_score=0.9,
            lead_time_days=7,
            capacity_limit=1000
        )
        
        warehouse = Warehouse(
            id="test_warehouse",
            name="Test Warehouse",
            location=(40.7589, -73.9851),
            capacity=5000
        )
        
        simulator.add_product(product)
        simulator.add_supplier(supplier)
        simulator.add_warehouse(warehouse)
        print("✓ Test entities created and added")
        
        # Setup supplier relationship
        sourcing_agent.add_supplier_relationship("test_supplier", {
            'base_cost': 50.0,
            'base_lead_time': 7,
            'cost_multiplier': 1.0,
            'capacity_limit': 1000,
            'is_active': True
        })
        print("✓ Supplier relationship setup")
        
        # Initialize inventory
        inventory_agent.initialize_inventory("test_product", "test_warehouse", 100)
        print("✓ Inventory initialized")
        
        # Run a few simulation steps
        for i in range(5):
            await simulator.run_simulation_step()
            print(f"✓ Simulation step {i+1} completed")
        
        # Get system state
        state = simulator.get_system_state()
        print(f"✓ System state retrieved: {state['simulation_step']} steps completed")
        
        # Test agent decision making
        context = simulator.get_system_state()
        decisions = await inventory_agent.make_decision(context)
        print(f"✓ Agent decision making tested: {len(decisions)} decisions made")
        
        print("\n🎉 All tests passed! System is working correctly.")
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False


async def test_scenario_loading():
    """Test scenario loading functionality"""
    print("\nTesting scenario loading...")
    
    try:
        from config.scenarios import ScenarioConfig
        
        config = ScenarioConfig()
        scenarios = config.list_scenarios()
        print(f"✓ Available scenarios: {scenarios}")
        
        # Test loading a scenario
        scenario = config.get_scenario("basic_simulation")
        print(f"✓ Basic simulation scenario loaded: {scenario['name']}")
        
        return True
        
    except Exception as e:
        print(f"❌ Scenario loading test failed: {e}")
        return False


async def main():
    """Run all tests"""
    print("=" * 60)
    print("SUPPLY CHAIN MULTI-AGENT SYSTEM - TEST SUITE")
    print("=" * 60)
    
    # Test basic functionality
    basic_test_passed = await test_basic_functionality()
    
    # Test scenario loading
    scenario_test_passed = await test_scenario_loading()
    
    print("\n" + "=" * 60)
    print("TEST RESULTS")
    print("=" * 60)
    print(f"Basic Functionality: {'PASSED' if basic_test_passed else 'FAILED'}")
    print(f"Scenario Loading: {'PASSED' if scenario_test_passed else 'FAILED'}")
    
    if basic_test_passed and scenario_test_passed:
        print("\n🎉 All tests passed! The system is ready to use.")
        print("\nNext steps:")
        print("1. Run example scenario: python main.py --example")
        print("2. Start dashboard: python main.py --dashboard")
        print("3. Run custom simulation: python main.py --scenario disruption_test --steps 50")
    else:
        print("\n❌ Some tests failed. Please check the errors above.")
    
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(main())
