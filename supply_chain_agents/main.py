"""
Supply Chain Multi-Agent System - Main Application
Demonstrates the complete system with multiple AI agents optimizing supply chain decisions
"""

import asyncio
import argparse
import json
from datetime import datetime
from typing import Dict, Any

from core import SupplyChainSimulator, Product, Supplier, Warehouse
from agents.sourcing_agent import SourcingAgent
from agents.inventory_agent import InventoryAgent
from agents.logistics_agent import LogisticsAgent
from simulation.disruption_simulator import DisruptionSimulator, AdaptationEngine
from visualization.dashboard import SupplyChainDashboard, RealTimeMonitor, AlertSystem
from config.scenarios import ScenarioRunner, ScenarioConfig


class SupplyChainMultiAgentSystem:
    """Main application class for the supply chain multi-agent system"""
    
    def __init__(self):
        self.simulator = SupplyChainSimulator()
        self.disruption_simulator = None
        self.adaptation_engine = None
        self.monitor = None
        self.alert_system = None
        self.dashboard = None
        
    async def initialize_system(self, scenario_name: str = "basic_simulation"):
        """Initialize the system with a scenario"""
        print(f"Initializing Supply Chain Multi-Agent System with scenario: {scenario_name}")
        
        # Load scenario configuration
        config = ScenarioConfig()
        scenario_config = config.get_scenario(scenario_name)
        
        # Setup basic entities
        await self._setup_entities(scenario_config)
        
        # Create and add agents
        await self._setup_agents(scenario_config)
        
        # Initialize disruption simulation
        self.disruption_simulator = DisruptionSimulator(self.simulator)
        self.adaptation_engine = AdaptationEngine(self.simulator)
        
        # Initialize monitoring and alerting
        self.monitor = RealTimeMonitor(self.simulator)
        self.alert_system = AlertSystem(self.simulator)
        
        # Initialize dashboard
        self.dashboard = SupplyChainDashboard(self.simulator)
        
        print("System initialization complete!")
        print(f"Products: {len(self.simulator.products)}")
        print(f"Suppliers: {len(self.simulator.suppliers)}")
        print(f"Warehouses: {len(self.simulator.warehouses)}")
        print(f"Agents: {len(self.simulator.agents)}")
    
    async def _setup_entities(self, config: Dict[str, Any]):
        """Setup products, suppliers, and warehouses"""
        # Add products
        for product_data in config['products']:
            product = Product(**product_data)
            self.simulator.add_product(product)
        
        # Add suppliers
        for supplier_data in config['suppliers']:
            supplier = Supplier(**supplier_data)
            self.simulator.add_supplier(supplier)
        
        # Add warehouses
        for warehouse_data in config['warehouses']:
            warehouse = Warehouse(**warehouse_data)
            self.simulator.add_warehouse(warehouse)
    
    async def _setup_agents(self, config: Dict[str, Any]):
        """Setup and configure agents"""
        # Create agents
        sourcing_agent = SourcingAgent()
        inventory_agent = InventoryAgent()
        logistics_agent = LogisticsAgent()
        
        # Add agents to simulator
        self.simulator.add_agent(sourcing_agent)
        self.simulator.add_agent(inventory_agent)
        self.simulator.add_agent(logistics_agent)
        
        # Setup initial inventory
        for product_id, warehouses in config.get('initial_inventory', {}).items():
            for warehouse_id, quantity in warehouses.items():
                inventory_agent.initialize_inventory(product_id, warehouse_id, quantity)
        
        # Setup supplier relationships
        for supplier_data in config['suppliers']:
            supplier_id = supplier_data['id']
            supplier_relationship = {
                'base_cost': supplier_data.get('unit_cost', 100),
                'base_lead_time': supplier_data['lead_time_days'],
                'cost_multiplier': supplier_data['cost_multiplier'],
                'capacity_limit': supplier_data['capacity_limit'],
                'is_active': supplier_data['is_active']
            }
            sourcing_agent.add_supplier_relationship(supplier_id, supplier_relationship)
        
        # Setup product parameters
        for product_data in config['products']:
            product_id = product_data['id']
            inventory_agent.set_product_parameters(
                product_id,
                reorder_point=50,  # Default reorder point
                max_stock=200,     # Default max stock
                lead_time=7,       # Default lead time
                holding_cost=0.1,  # Default holding cost
                stockout_cost=10.0 # Default stockout cost
            )
    
    async def run_simulation(self, steps: int = 100, enable_disruptions: bool = True):
        """Run the simulation for specified steps"""
        print(f"Starting simulation for {steps} steps...")
        
        simulation_results = {
            'start_time': datetime.now(),
            'steps_completed': 0,
            'disruptions_occurred': 0,
            'adaptations_triggered': 0,
            'agent_decisions': [],
            'performance_metrics': []
        }
        
        for step in range(steps):
            print(f"Simulation Step {step + 1}/{steps}")
            
            # Run simulation step
            await self.simulator.run_simulation_step()
            
            # Simulate disruptions if enabled
            disruptions = []
            if enable_disruptions:
                disruptions = await self.disruption_simulator.simulate_disruptions(step)
                simulation_results['disruptions_occurred'] += len(disruptions)
                
                # Trigger adaptations for new disruptions
                for disruption in disruptions:
                    adaptation_result = await self.adaptation_engine.trigger_adaptation(disruption)
                    if adaptation_result['success']:
                        simulation_results['adaptations_triggered'] += 1
            
            # Collect agent decisions
            for agent_id, agent in self.simulator.agents.items():
                context = self.simulator.get_system_state()
                decisions = await agent.make_decision(context)
                
                if decisions:
                    simulation_results['agent_decisions'].append({
                        'step': step,
                        'agent_id': agent_id,
                        'decisions': decisions
                    })
            
            # Collect performance metrics
            system_state = self.simulator.get_system_state()
            agent_performance = {}
            
            for agent_id, agent in self.simulator.agents.items():
                agent_performance[agent_id] = agent.get_performance_summary()
            
            simulation_results['performance_metrics'].append({
                'step': step,
                'system_state': system_state,
                'agent_performance': agent_performance,
                'disruptions': [d.__dict__ for d in disruptions]
            })
            
            simulation_results['steps_completed'] = step + 1
            
            # Check for alerts
            alerts = self.alert_system.check_alerts()
            if alerts:
                print(f"Alerts triggered: {len(alerts)}")
                for alert in alerts:
                    print(f"  - {alert['type'].upper()}: {alert['message']}")
        
        simulation_results['end_time'] = datetime.now()
        simulation_results['duration'] = (simulation_results['end_time'] - simulation_results['start_time']).total_seconds()
        
        print(f"Simulation completed in {simulation_results['duration']:.2f} seconds")
        print(f"Disruptions occurred: {simulation_results['disruptions_occurred']}")
        print(f"Adaptations triggered: {simulation_results['adaptations_triggered']}")
        
        return simulation_results
    
    def run_dashboard(self, port: int = 8050):
        """Run the interactive dashboard"""
        print(f"Starting dashboard on port {port}")
        print(f"Open http://localhost:{port} in your browser")
        self.dashboard.run(debug=False, port=port)
    
    def get_system_summary(self) -> Dict[str, Any]:
        """Get current system summary"""
        system_state = self.simulator.get_system_state()
        
        summary = {
            'system_state': system_state,
            'agent_count': len(self.simulator.agents),
            'product_count': len(self.simulator.products),
            'supplier_count': len(self.simulator.suppliers),
            'warehouse_count': len(self.simulator.warehouses),
            'active_disruptions': len(self.simulator.disruptions)
        }
        
        # Add agent performance summaries
        summary['agent_performance'] = {}
        for agent_id, agent in self.simulator.agents.items():
            summary['agent_performance'][agent_id] = agent.get_performance_summary()
        
        # Add disruption statistics
        if self.disruption_simulator:
            summary['disruption_statistics'] = self.disruption_simulator.get_disruption_statistics()
        
        # Add adaptation statistics
        if self.adaptation_engine:
            summary['adaptation_statistics'] = self.adaptation_engine.get_adaptation_statistics()
        
        return summary
    
    def save_system_state(self, filename: str):
        """Save current system state to file"""
        state = self.get_system_summary()
        with open(filename, 'w') as f:
            json.dump(state, f, indent=2, default=str)
        print(f"System state saved to {filename}")
    
    def create_custom_disruption(self, disruption_type: str, severity: float, 
                               affected_entities: list, duration_hours: int):
        """Create a custom disruption for testing"""
        if self.disruption_simulator:
            disruption = self.disruption_simulator.create_custom_disruption(
                disruption_type, severity, affected_entities, duration_hours
            )
            print(f"Created custom disruption: {disruption.type} with severity {severity}")
            return disruption
        else:
            print("Disruption simulator not initialized")
            return None


async def run_example_scenario():
    """Run an example scenario to demonstrate the system"""
    print("=" * 60)
    print("SUPPLY CHAIN MULTI-AGENT SYSTEM DEMONSTRATION")
    print("=" * 60)
    
    # Initialize system
    system = SupplyChainMultiAgentSystem()
    await system.initialize_system("disruption_test")
    
    # Run simulation
    print("\nRunning simulation with disruptions...")
    results = await system.run_simulation(steps=50, enable_disruptions=True)
    
    # Display results
    print("\n" + "=" * 40)
    print("SIMULATION RESULTS")
    print("=" * 40)
    
    print(f"Steps completed: {results['steps_completed']}")
    print(f"Disruptions occurred: {results['disruptions_occurred']}")
    print(f"Adaptations triggered: {results['adaptations_triggered']}")
    print(f"Simulation duration: {results['duration']:.2f} seconds")
    
    # Show final system state
    summary = system.get_system_summary()
    print(f"\nFinal system state:")
    print(f"  - Active disruptions: {summary['system_state']['active_disruptions']}")
    print(f"  - Total orders: {summary['system_state']['total_orders']}")
    print(f"  - Agent count: {summary['agent_count']}")
    
    # Show agent performance
    print(f"\nAgent Performance Summary:")
    for agent_id, performance in summary['agent_performance'].items():
        print(f"  - {agent_id}:")
        for metric, data in performance.items():
            print(f"    - {metric}: {data['current']:.2f} (avg: {data['average']:.2f})")
    
    # Show disruption statistics
    if 'disruption_statistics' in summary:
        disruption_stats = summary['disruption_statistics']
        print(f"\nDisruption Statistics:")
        print(f"  - Total disruptions: {disruption_stats.get('total_disruptions', 0)}")
        print(f"  - Active disruptions: {disruption_stats.get('active_disruptions', 0)}")
        if disruption_stats.get('most_common_type'):
            print(f"  - Most common type: {disruption_stats['most_common_type']}")
    
    # Save results
    system.save_system_state("simulation_results.json")
    
    print("\n" + "=" * 60)
    print("DEMONSTRATION COMPLETE")
    print("=" * 60)
    
    return system, results


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Supply Chain Multi-Agent System")
    parser.add_argument("--scenario", default="basic_simulation", 
                       help="Scenario to run")
    parser.add_argument("--steps", type=int, default=100, 
                       help="Number of simulation steps")
    parser.add_argument("--dashboard", action="store_true", 
                       help="Run interactive dashboard")
    parser.add_argument("--port", type=int, default=8050, 
                       help="Dashboard port")
    parser.add_argument("--no-disruptions", action="store_true", 
                       help="Disable disruptions")
    parser.add_argument("--example", action="store_true", 
                       help="Run example scenario")
    
    args = parser.parse_args()
    
    if args.example:
        # Run example scenario
        asyncio.run(run_example_scenario())
    elif args.dashboard:
        # Run dashboard
        async def run_dashboard():
            system = SupplyChainMultiAgentSystem()
            await system.initialize_system(args.scenario)
            system.run_dashboard(args.port)
        
        asyncio.run(run_dashboard())
    else:
        # Run simulation
        async def run_simulation():
            system = SupplyChainMultiAgentSystem()
            await system.initialize_system(args.scenario)
            results = await system.run_simulation(args.steps, not args.no_disruptions)
            
            print(f"\nSimulation completed!")
            print(f"Results saved to simulation_results.json")
            
            return results
        
        asyncio.run(run_simulation())


if __name__ == "__main__":
    main()
