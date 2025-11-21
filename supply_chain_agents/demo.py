"""
Quick Demo Script for Supply Chain Multi-Agent System
Shows the system in action with a simple example
"""

import asyncio
import sys
import os

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from main import SupplyChainMultiAgentSystem


async def run_demo():
    """Run a quick demonstration of the system"""
    print("🚀 SUPPLY CHAIN MULTI-AGENT SYSTEM DEMO")
    print("=" * 50)
    
    # Initialize system with basic scenario
    print("📋 Initializing system with basic scenario...")
    system = SupplyChainMultiAgentSystem()
    await system.initialize_system("basic_simulation")
    
    print("✅ System initialized successfully!")
    print(f"   - Products: {len(system.simulator.products)}")
    print(f"   - Suppliers: {len(system.simulator.suppliers)}")
    print(f"   - Warehouses: {len(system.simulator.warehouses)}")
    print(f"   - Agents: {len(system.simulator.agents)}")
    
    # Run short simulation
    print("\n🔄 Running simulation (20 steps)...")
    results = await system.run_simulation(steps=20, enable_disruptions=True)
    
    print("✅ Simulation completed!")
    print(f"   - Steps completed: {results['steps_completed']}")
    print(f"   - Disruptions occurred: {results['disruptions_occurred']}")
    print(f"   - Adaptations triggered: {results['adaptations_triggered']}")
    print(f"   - Duration: {results['duration']:.2f} seconds")
    
    # Show system summary
    print("\n📊 System Summary:")
    summary = system.get_system_summary()
    print(f"   - Current simulation step: {summary['system_state']['simulation_step']}")
    print(f"   - Active disruptions: {summary['system_state']['active_disruptions']}")
    print(f"   - Total orders: {summary['system_state']['total_orders']}")
    
    # Show agent performance
    print("\n🤖 Agent Performance:")
    for agent_id, performance in summary['agent_performance'].items():
        print(f"   - {agent_id}:")
        for metric, data in performance.items():
            print(f"     • {metric}: {data['current']:.2f}")
    
    # Show disruption statistics
    if 'disruption_statistics' in summary:
        disruption_stats = summary['disruption_statistics']
        print(f"\n⚠️  Disruption Statistics:")
        print(f"   - Total disruptions: {disruption_stats.get('total_disruptions', 0)}")
        print(f"   - Active disruptions: {disruption_stats.get('active_disruptions', 0)}")
        if disruption_stats.get('most_common_type'):
            print(f"   - Most common type: {disruption_stats['most_common_type']}")
    
    print("\n🎉 Demo completed successfully!")
    print("\nNext steps:")
    print("1. Run full example: python main.py --example")
    print("2. Start dashboard: python main.py --dashboard")
    print("3. Test system: python test_system.py")
    
    return system


if __name__ == "__main__":
    asyncio.run(run_demo())
