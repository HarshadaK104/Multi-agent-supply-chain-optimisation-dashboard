"""
Supply Chain Scenarios and Configuration
Predefined scenarios for testing and demonstration
"""

import json
from typing import Dict, List, Any
from datetime import datetime, timedelta
import numpy as np

from core import Product, Supplier, Warehouse, Disruption
from agents.sourcing_agent import SourcingAgent
from agents.inventory_agent import InventoryAgent
from agents.logistics_agent import LogisticsAgent
from simulation.disruption_simulator import DisruptionSimulator, AdaptationEngine


class ScenarioConfig:
    """Configuration for supply chain scenarios"""
    
    def __init__(self):
        self.scenarios = {
            'basic_simulation': self._create_basic_scenario,
            'disruption_test': self._create_disruption_scenario,
            'high_demand': self._create_high_demand_scenario,
            'supplier_crisis': self._create_supplier_crisis_scenario,
            'logistics_challenge': self._create_logistics_challenge_scenario,
            'multi_product': self._create_multi_product_scenario
        }
    
    def get_scenario(self, scenario_name: str) -> Dict[str, Any]:
        """Get scenario configuration"""
        if scenario_name in self.scenarios:
            return self.scenarios[scenario_name]()
        else:
            raise ValueError(f"Unknown scenario: {scenario_name}")
    
    def list_scenarios(self) -> List[str]:
        """List available scenarios"""
        return list(self.scenarios.keys())
    
    def _create_basic_scenario(self) -> Dict[str, Any]:
        """Create basic simulation scenario"""
        return {
            'name': 'Basic Supply Chain Simulation',
            'description': 'A simple supply chain with basic products and suppliers',
            'duration_hours': 168,  # 1 week
            'products': [
                {
                    'id': 'product_a',
                    'name': 'Product A',
                    'category': 'electronics',
                    'unit_cost': 50.0,
                    'weight': 1.0,
                    'volume': 0.5,
                    'shelf_life_days': 365,
                    'demand_pattern': 'stable'
                },
                {
                    'id': 'product_b',
                    'name': 'Product B',
                    'category': 'clothing',
                    'unit_cost': 25.0,
                    'weight': 0.5,
                    'volume': 0.2,
                    'shelf_life_days': 180,
                    'demand_pattern': 'seasonal'
                }
            ],
            'suppliers': [
                {
                    'id': 'supplier_1',
                    'name': 'Electronics Supplier',
                    'location': [40.7128, -74.0060],  # NYC
                    'reliability_score': 0.9,
                    'lead_time_days': 7,
                    'capacity_limit': 1000,
                    'cost_multiplier': 1.0,
                    'is_active': True
                },
                {
                    'id': 'supplier_2',
                    'name': 'Clothing Supplier',
                    'location': [34.0522, -118.2437],  # LA
                    'reliability_score': 0.85,
                    'lead_time_days': 5,
                    'capacity_limit': 2000,
                    'cost_multiplier': 1.1,
                    'is_active': True
                }
            ],
            'warehouses': [
                {
                    'id': 'warehouse_1',
                    'name': 'East Coast Warehouse',
                    'location': [40.7589, -73.9851],  # NYC
                    'capacity': 5000,
                    'operating_cost_per_day': 1000.0
                },
                {
                    'id': 'warehouse_2',
                    'name': 'West Coast Warehouse',
                    'location': [37.7749, -122.4194],  # SF
                    'capacity': 3000,
                    'operating_cost_per_day': 800.0
                }
            ],
            'initial_inventory': {
                'product_a': {'warehouse_1': 100, 'warehouse_2': 50},
                'product_b': {'warehouse_1': 200, 'warehouse_2': 150}
            },
            'disruption_probabilities': {
                'supplier_outage': 0.02,
                'transport_delay': 0.03,
                'demand_spike': 0.01,
                'warehouse_outage': 0.01
            }
        }
    
    def _create_disruption_scenario(self) -> Dict[str, Any]:
        """Create scenario focused on disruption testing"""
        return {
            'name': 'Disruption Testing Scenario',
            'description': 'Scenario designed to test disruption handling capabilities',
            'duration_hours': 240,  # 10 days
            'products': [
                {
                    'id': 'critical_product',
                    'name': 'Critical Product',
                    'category': 'medical',
                    'unit_cost': 100.0,
                    'weight': 0.5,
                    'volume': 0.1,
                    'shelf_life_days': 30,
                    'demand_pattern': 'volatile'
                }
            ],
            'suppliers': [
                {
                    'id': 'primary_supplier',
                    'name': 'Primary Medical Supplier',
                    'location': [41.8781, -87.6298],  # Chicago
                    'reliability_score': 0.95,
                    'lead_time_days': 3,
                    'capacity_limit': 500,
                    'cost_multiplier': 1.0,
                    'is_active': True
                },
                {
                    'id': 'backup_supplier',
                    'name': 'Backup Medical Supplier',
                    'location': [29.7604, -95.3698],  # Houston
                    'reliability_score': 0.80,
                    'lead_time_days': 7,
                    'capacity_limit': 300,
                    'cost_multiplier': 1.2,
                    'is_active': True
                }
            ],
            'warehouses': [
                {
                    'id': 'central_warehouse',
                    'name': 'Central Medical Warehouse',
                    'location': [39.7392, -104.9903],  # Denver
                    'capacity': 2000,
                    'operating_cost_per_day': 1500.0
                }
            ],
            'initial_inventory': {
                'critical_product': {'central_warehouse': 50}
            },
            'disruption_probabilities': {
                'supplier_outage': 0.10,
                'transport_delay': 0.15,
                'demand_spike': 0.08,
                'warehouse_outage': 0.05,
                'cost_increase': 0.12,
                'lead_time_delay': 0.10
            },
            'planned_disruptions': [
                {
                    'type': 'supplier_outage',
                    'severity': 0.8,
                    'affected_entities': ['primary_supplier'],
                    'start_hour': 24,
                    'duration_hours': 48
                },
                {
                    'type': 'demand_spike',
                    'severity': 1.2,
                    'affected_entities': ['critical_product'],
                    'start_hour': 72,
                    'duration_hours': 24
                }
            ]
        }
    
    def _create_high_demand_scenario(self) -> Dict[str, Any]:
        """Create scenario with high demand patterns"""
        return {
            'name': 'High Demand Scenario',
            'description': 'Scenario with high demand and seasonal patterns',
            'duration_hours': 720,  # 30 days
            'products': [
                {
                    'id': 'seasonal_product',
                    'name': 'Seasonal Product',
                    'category': 'retail',
                    'unit_cost': 30.0,
                    'weight': 0.8,
                    'volume': 0.3,
                    'shelf_life_days': 90,
                    'demand_pattern': 'seasonal'
                },
                {
                    'id': 'fast_moving',
                    'name': 'Fast Moving Product',
                    'category': 'consumer',
                    'unit_cost': 15.0,
                    'weight': 0.3,
                    'volume': 0.1,
                    'shelf_life_days': 60,
                    'demand_pattern': 'volatile'
                }
            ],
            'suppliers': [
                {
                    'id': 'retail_supplier',
                    'name': 'Retail Supplier',
                    'location': [33.4484, -112.0740],  # Phoenix
                    'reliability_score': 0.88,
                    'lead_time_days': 4,
                    'capacity_limit': 3000,
                    'cost_multiplier': 1.0,
                    'is_active': True
                },
                {
                    'id': 'consumer_supplier',
                    'name': 'Consumer Goods Supplier',
                    'location': [32.7767, -96.7970],  # Dallas
                    'reliability_score': 0.92,
                    'lead_time_days': 3,
                    'capacity_limit': 5000,
                    'cost_multiplier': 0.95,
                    'is_active': True
                }
            ],
            'warehouses': [
                {
                    'id': 'distribution_center',
                    'name': 'Main Distribution Center',
                    'location': [39.8283, -98.5795],  # Kansas City
                    'capacity': 10000,
                    'operating_cost_per_day': 2000.0
                },
                {
                    'id': 'regional_warehouse',
                    'name': 'Regional Warehouse',
                    'location': [35.4676, -97.5164],  # Oklahoma City
                    'capacity': 5000,
                    'operating_cost_per_day': 1200.0
                }
            ],
            'initial_inventory': {
                'seasonal_product': {'distribution_center': 500, 'regional_warehouse': 300},
                'fast_moving': {'distribution_center': 1000, 'regional_warehouse': 500}
            },
            'demand_patterns': {
                'seasonal_product': {
                    'base_demand': 100,
                    'seasonal_multiplier': 2.0,
                    'peak_periods': [72, 144, 216, 288]  # Every 3 days
                },
                'fast_moving': {
                    'base_demand': 200,
                    'volatility': 0.3,
                    'trend': 0.05
                }
            }
        }
    
    def _create_supplier_crisis_scenario(self) -> Dict[str, Any]:
        """Create scenario focused on supplier crisis management"""
        return {
            'name': 'Supplier Crisis Scenario',
            'description': 'Scenario testing supplier crisis management',
            'duration_hours': 336,  # 2 weeks
            'products': [
                {
                    'id': 'essential_product',
                    'name': 'Essential Product',
                    'category': 'industrial',
                    'unit_cost': 200.0,
                    'weight': 2.0,
                    'volume': 1.0,
                    'shelf_life_days': 180,
                    'demand_pattern': 'stable'
                }
            ],
            'suppliers': [
                {
                    'id': 'main_supplier',
                    'name': 'Main Industrial Supplier',
                    'location': [42.3601, -71.0589],  # Boston
                    'reliability_score': 0.98,
                    'lead_time_days': 5,
                    'capacity_limit': 2000,
                    'cost_multiplier': 1.0,
                    'is_active': True
                },
                {
                    'id': 'secondary_supplier',
                    'name': 'Secondary Supplier',
                    'location': [43.6532, -79.3832],  # Toronto
                    'reliability_score': 0.75,
                    'lead_time_days': 10,
                    'capacity_limit': 1000,
                    'cost_multiplier': 1.3,
                    'is_active': True
                },
                {
                    'id': 'emergency_supplier',
                    'name': 'Emergency Supplier',
                    'location': [45.5017, -73.5673],  # Montreal
                    'reliability_score': 0.60,
                    'lead_time_days': 14,
                    'capacity_limit': 500,
                    'cost_multiplier': 1.8,
                    'is_active': True
                }
            ],
            'warehouses': [
                {
                    'id': 'industrial_warehouse',
                    'name': 'Industrial Warehouse',
                    'location': [41.8781, -87.6298],  # Chicago
                    'capacity': 8000,
                    'operating_cost_per_day': 2500.0
                }
            ],
            'initial_inventory': {
                'essential_product': {'industrial_warehouse': 200}
            },
            'planned_disruptions': [
                {
                    'type': 'supplier_outage',
                    'severity': 1.0,
                    'affected_entities': ['main_supplier'],
                    'start_hour': 48,
                    'duration_hours': 120
                },
                {
                    'type': 'cost_increase',
                    'severity': 0.4,
                    'affected_entities': ['secondary_supplier'],
                    'start_hour': 96,
                    'duration_hours': 168
                }
            ]
        }
    
    def _create_logistics_challenge_scenario(self) -> Dict[str, Any]:
        """Create scenario focused on logistics challenges"""
        return {
            'name': 'Logistics Challenge Scenario',
            'description': 'Scenario testing logistics optimization and routing',
            'duration_hours': 480,  # 20 days
            'products': [
                {
                    'id': 'fragile_product',
                    'name': 'Fragile Product',
                    'category': 'glassware',
                    'unit_cost': 75.0,
                    'weight': 1.5,
                    'volume': 0.8,
                    'shelf_life_days': 365,
                    'demand_pattern': 'stable'
                },
                {
                    'id': 'bulk_product',
                    'name': 'Bulk Product',
                    'category': 'raw_materials',
                    'unit_cost': 10.0,
                    'weight': 5.0,
                    'volume': 2.0,
                    'shelf_life_days': 730,
                    'demand_pattern': 'stable'
                }
            ],
            'suppliers': [
                {
                    'id': 'glass_supplier',
                    'name': 'Glassware Supplier',
                    'location': [40.4406, -79.9959],  # Pittsburgh
                    'reliability_score': 0.90,
                    'lead_time_days': 6,
                    'capacity_limit': 800,
                    'cost_multiplier': 1.0,
                    'is_active': True
                },
                {
                    'id': 'bulk_supplier',
                    'name': 'Bulk Materials Supplier',
                    'location': [41.2565, -95.9345],  # Omaha
                    'reliability_score': 0.85,
                    'lead_time_days': 8,
                    'capacity_limit': 2000,
                    'cost_multiplier': 0.9,
                    'is_active': True
                }
            ],
            'warehouses': [
                {
                    'id': 'northeast_warehouse',
                    'name': 'Northeast Warehouse',
                    'location': [42.3601, -71.0589],  # Boston
                    'capacity': 4000,
                    'operating_cost_per_day': 1500.0
                },
                {
                    'id': 'southeast_warehouse',
                    'name': 'Southeast Warehouse',
                    'location': [33.7490, -84.3880],  # Atlanta
                    'capacity': 6000,
                    'operating_cost_per_day': 1800.0
                },
                {
                    'id': 'midwest_warehouse',
                    'name': 'Midwest Warehouse',
                    'location': [41.8781, -87.6298],  # Chicago
                    'capacity': 5000,
                    'operating_cost_per_day': 1600.0
                }
            ],
            'initial_inventory': {
                'fragile_product': {
                    'northeast_warehouse': 100,
                    'southeast_warehouse': 80,
                    'midwest_warehouse': 120
                },
                'bulk_product': {
                    'northeast_warehouse': 300,
                    'southeast_warehouse': 400,
                    'midwest_warehouse': 350
                }
            },
            'logistics_constraints': {
                'max_route_distance': 800,  # km
                'max_route_time': 12,  # hours
                'vehicle_capacity': 2000,  # kg
                'fragile_handling': True,
                'temperature_control': False
            },
            'planned_disruptions': [
                {
                    'type': 'route_blockage',
                    'severity': 0.8,
                    'affected_entities': ['route_1', 'route_2'],
                    'start_hour': 72,
                    'duration_hours': 48
                },
                {
                    'type': 'weather_delay',
                    'severity': 0.6,
                    'affected_entities': ['northeast_region'],
                    'start_hour': 144,
                    'duration_hours': 24
                }
            ]
        }
    
    def _create_multi_product_scenario(self) -> Dict[str, Any]:
        """Create scenario with multiple product categories"""
        return {
            'name': 'Multi-Product Scenario',
            'description': 'Complex scenario with multiple product categories',
            'duration_hours': 1008,  # 6 weeks
            'products': [
                {
                    'id': 'electronics',
                    'name': 'Electronics Product',
                    'category': 'electronics',
                    'unit_cost': 150.0,
                    'weight': 1.2,
                    'volume': 0.6,
                    'shelf_life_days': 365,
                    'demand_pattern': 'volatile'
                },
                {
                    'id': 'clothing',
                    'name': 'Clothing Item',
                    'category': 'clothing',
                    'unit_cost': 35.0,
                    'weight': 0.3,
                    'volume': 0.1,
                    'shelf_life_days': 180,
                    'demand_pattern': 'seasonal'
                },
                {
                    'id': 'food',
                    'name': 'Food Product',
                    'category': 'food',
                    'unit_cost': 8.0,
                    'weight': 0.5,
                    'volume': 0.2,
                    'shelf_life_days': 30,
                    'demand_pattern': 'stable'
                },
                {
                    'id': 'pharmaceutical',
                    'name': 'Pharmaceutical',
                    'category': 'pharmaceutical',
                    'unit_cost': 50.0,
                    'weight': 0.1,
                    'volume': 0.05,
                    'shelf_life_days': 730,
                    'demand_pattern': 'stable'
                }
            ],
            'suppliers': [
                {
                    'id': 'electronics_supplier',
                    'name': 'Electronics Supplier',
                    'location': [37.7749, -122.4194],  # SF
                    'reliability_score': 0.92,
                    'lead_time_days': 7,
                    'capacity_limit': 1500,
                    'cost_multiplier': 1.0,
                    'is_active': True
                },
                {
                    'id': 'clothing_supplier',
                    'name': 'Clothing Supplier',
                    'location': [34.0522, -118.2437],  # LA
                    'reliability_score': 0.88,
                    'lead_time_days': 5,
                    'capacity_limit': 3000,
                    'cost_multiplier': 1.1,
                    'is_active': True
                },
                {
                    'id': 'food_supplier',
                    'name': 'Food Supplier',
                    'location': [41.8781, -87.6298],  # Chicago
                    'reliability_score': 0.95,
                    'lead_time_days': 3,
                    'capacity_limit': 5000,
                    'cost_multiplier': 0.9,
                    'is_active': True
                },
                {
                    'id': 'pharma_supplier',
                    'name': 'Pharmaceutical Supplier',
                    'location': [40.7128, -74.0060],  # NYC
                    'reliability_score': 0.98,
                    'lead_time_days': 4,
                    'capacity_limit': 800,
                    'cost_multiplier': 1.2,
                    'is_active': True
                }
            ],
            'warehouses': [
                {
                    'id': 'west_warehouse',
                    'name': 'West Coast Warehouse',
                    'location': [37.7749, -122.4194],  # SF
                    'capacity': 8000,
                    'operating_cost_per_day': 2000.0
                },
                {
                    'id': 'central_warehouse',
                    'name': 'Central Warehouse',
                    'location': [39.8283, -98.5795],  # Kansas City
                    'capacity': 12000,
                    'operating_cost_per_day': 2500.0
                },
                {
                    'id': 'east_warehouse',
                    'name': 'East Coast Warehouse',
                    'location': [40.7128, -74.0060],  # NYC
                    'capacity': 10000,
                    'operating_cost_per_day': 2200.0
                }
            ],
            'initial_inventory': {
                'electronics': {
                    'west_warehouse': 200,
                    'central_warehouse': 150,
                    'east_warehouse': 180
                },
                'clothing': {
                    'west_warehouse': 500,
                    'central_warehouse': 400,
                    'east_warehouse': 450
                },
                'food': {
                    'west_warehouse': 800,
                    'central_warehouse': 1000,
                    'east_warehouse': 900
                },
                'pharmaceutical': {
                    'west_warehouse': 100,
                    'central_warehouse': 120,
                    'east_warehouse': 110
                }
            },
            'demand_patterns': {
                'electronics': {
                    'base_demand': 50,
                    'volatility': 0.4,
                    'trend': 0.02
                },
                'clothing': {
                    'base_demand': 100,
                    'seasonal_multiplier': 1.5,
                    'peak_periods': [168, 336, 504, 672]  # Every week
                },
                'food': {
                    'base_demand': 200,
                    'volatility': 0.1,
                    'trend': 0.0
                },
                'pharmaceutical': {
                    'base_demand': 30,
                    'volatility': 0.05,
                    'trend': 0.01
                }
            }
        }


class ScenarioRunner:
    """Runner for executing supply chain scenarios"""
    
    def __init__(self):
        self.config = ScenarioConfig()
        self.simulator = None
        self.disruption_simulator = None
        self.adaptation_engine = None
        
    async def run_scenario(self, scenario_name: str, steps: int = 100) -> Dict[str, Any]:
        """Run a complete scenario"""
        scenario_config = self.config.get_scenario(scenario_name)
        
        # Initialize simulator
        from core import SupplyChainSimulator
        self.simulator = SupplyChainSimulator()
        
        # Setup scenario
        await self._setup_scenario(scenario_config)
        
        # Run simulation
        results = await self._run_simulation(steps)
        
        return {
            'scenario_name': scenario_name,
            'scenario_config': scenario_config,
            'results': results,
            'final_state': self.simulator.get_system_state()
        }
    
    async def _setup_scenario(self, config: Dict[str, Any]):
        """Setup scenario in simulator"""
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
        
        # Create agents
        sourcing_agent = SourcingAgent()
        inventory_agent = InventoryAgent()
        logistics_agent = LogisticsAgent()
        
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
        
        # Initialize disruption simulator
        self.disruption_simulator = DisruptionSimulator(self.simulator)
        self.adaptation_engine = AdaptationEngine(self.simulator)
        
        # Adjust disruption probabilities
        if 'disruption_probabilities' in config:
            self.disruption_simulator.adjust_disruption_probabilities(
                config['disruption_probabilities']
            )
    
    async def _run_simulation(self, steps: int) -> Dict[str, Any]:
        """Run the simulation for specified steps"""
        results = {
            'steps_completed': 0,
            'disruptions_occurred': 0,
            'adaptations_triggered': 0,
            'performance_metrics': []
        }
        
        for step in range(steps):
            # Run simulation step
            await self.simulator.run_simulation_step()
            
            # Simulate disruptions
            disruptions = await self.disruption_simulator.simulate_disruptions(step)
            results['disruptions_occurred'] += len(disruptions)
            
            # Trigger adaptations for new disruptions
            for disruption in disruptions:
                adaptation_result = await self.adaptation_engine.trigger_adaptation(disruption)
                if adaptation_result['success']:
                    results['adaptations_triggered'] += 1
            
            # Collect performance metrics
            system_state = self.simulator.get_system_state()
            results['performance_metrics'].append({
                'step': step,
                'system_state': system_state,
                'agent_performance': {
                    agent_id: agent.get_performance_summary()
                    for agent_id, agent in self.simulator.agents.items()
                }
            })
            
            results['steps_completed'] = step + 1
        
        return results
    
    def save_results(self, results: Dict[str, Any], filename: str):
        """Save simulation results to file"""
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, default=str)
    
    def load_results(self, filename: str) -> Dict[str, Any]:
        """Load simulation results from file"""
        with open(filename, 'r') as f:
            return json.load(f)


def create_custom_scenario(name: str, description: str, **kwargs) -> Dict[str, Any]:
    """Create a custom scenario configuration"""
    return {
        'name': name,
        'description': description,
        'duration_hours': kwargs.get('duration_hours', 168),
        'products': kwargs.get('products', []),
        'suppliers': kwargs.get('suppliers', []),
        'warehouses': kwargs.get('warehouses', []),
        'initial_inventory': kwargs.get('initial_inventory', {}),
        'disruption_probabilities': kwargs.get('disruption_probabilities', {}),
        'planned_disruptions': kwargs.get('planned_disruptions', []),
        'demand_patterns': kwargs.get('demand_patterns', {}),
        'logistics_constraints': kwargs.get('logistics_constraints', {})
    }
