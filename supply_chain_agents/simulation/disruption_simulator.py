"""
Disruption Simulator - Generates and manages supply chain disruptions
"""

import numpy as np
import random
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from enum import Enum
import asyncio

from core import Disruption, SupplyChainSimulator, MessageType


class DisruptionType(Enum):
    SUPPLIER_OUTAGE = "supplier_outage"
    TRANSPORT_DELAY = "transport_delay"
    DEMAND_SPIKE = "demand_spike"
    WAREHOUSE_OUTAGE = "warehouse_outage"
    COST_INCREASE = "cost_increase"
    LEAD_TIME_DELAY = "lead_time_delay"
    ROUTE_BLOCKAGE = "route_blockage"
    VEHICLE_BREAKDOWN = "vehicle_breakdown"
    WEATHER_DELAY = "weather_delay"
    QUALITY_ISSUE = "quality_issue"


class DisruptionSimulator:
    """Simulates various types of supply chain disruptions"""
    
    def __init__(self, simulator: SupplyChainSimulator):
        self.simulator = simulator
        self.disruption_probabilities = {
            DisruptionType.SUPPLIER_OUTAGE: 0.05,
            DisruptionType.TRANSPORT_DELAY: 0.08,
            DisruptionType.DEMAND_SPIKE: 0.06,
            DisruptionType.WAREHOUSE_OUTAGE: 0.03,
            DisruptionType.COST_INCREASE: 0.04,
            DisruptionType.LEAD_TIME_DELAY: 0.07,
            DisruptionType.ROUTE_BLOCKAGE: 0.02,
            DisruptionType.VEHICLE_BREAKDOWN: 0.03,
            DisruptionType.WEATHER_DELAY: 0.05,
            DisruptionType.QUALITY_ISSUE: 0.02
        }
        
        self.disruption_templates = {
            DisruptionType.SUPPLIER_OUTAGE: {
                'severity_range': (0.3, 0.9),
                'duration_range': (24, 168),  # 1-7 days
                'affected_entities': 'suppliers',
                'impact_metrics': ['reliability', 'capacity']
            },
            DisruptionType.TRANSPORT_DELAY: {
                'severity_range': (0.2, 0.7),
                'duration_range': (6, 72),  # 6 hours - 3 days
                'affected_entities': 'routes',
                'impact_metrics': ['lead_time', 'cost']
            },
            DisruptionType.DEMAND_SPIKE: {
                'severity_range': (0.4, 1.5),
                'duration_range': (12, 120),  # 12 hours - 5 days
                'affected_entities': 'products',
                'impact_metrics': ['demand', 'inventory']
            },
            DisruptionType.WAREHOUSE_OUTAGE: {
                'severity_range': (0.5, 1.0),
                'duration_range': (48, 240),  # 2-10 days
                'affected_entities': 'warehouses',
                'impact_metrics': ['capacity', 'availability']
            },
            DisruptionType.COST_INCREASE: {
                'severity_range': (0.1, 0.5),
                'duration_range': (168, 720),  # 1 week - 1 month
                'affected_entities': 'suppliers',
                'impact_metrics': ['cost', 'profitability']
            },
            DisruptionType.LEAD_TIME_DELAY: {
                'severity_range': (0.2, 0.8),
                'duration_range': (24, 168),  # 1-7 days
                'affected_entities': 'suppliers',
                'impact_metrics': ['lead_time', 'planning']
            },
            DisruptionType.ROUTE_BLOCKAGE: {
                'severity_range': (0.6, 1.0),
                'duration_range': (12, 96),  # 12 hours - 4 days
                'affected_entities': 'routes',
                'impact_metrics': ['accessibility', 'cost']
            },
            DisruptionType.VEHICLE_BREAKDOWN: {
                'severity_range': (0.4, 0.8),
                'duration_range': (6, 48),  # 6 hours - 2 days
                'affected_entities': 'vehicles',
                'impact_metrics': ['capacity', 'delivery_time']
            },
            DisruptionType.WEATHER_DELAY: {
                'severity_range': (0.3, 0.7),
                'duration_range': (12, 72),  # 12 hours - 3 days
                'affected_entities': 'routes',
                'impact_metrics': ['safety', 'delivery_time']
            },
            DisruptionType.QUALITY_ISSUE: {
                'severity_range': (0.2, 0.6),
                'duration_range': (24, 168),  # 1-7 days
                'affected_entities': 'suppliers',
                'impact_metrics': ['quality', 'reliability']
            }
        }
        
        self.disruption_history: List[Disruption] = []
        self.active_disruptions: List[Disruption] = []
        
    async def simulate_disruptions(self, simulation_step: int) -> List[Disruption]:
        """Simulate disruptions for a given simulation step"""
        new_disruptions = []
        
        # Check for new disruptions based on probabilities
        for disruption_type, probability in self.disruption_probabilities.items():
            if random.random() < probability:
                disruption = await self._generate_disruption(disruption_type, simulation_step)
                if disruption:
                    new_disruptions.append(disruption)
                    self.active_disruptions.append(disruption)
                    self.disruption_history.append(disruption)
        
        # Update active disruptions
        await self._update_active_disruptions()
        
        return new_disruptions
    
    async def _generate_disruption(self, disruption_type: DisruptionType, 
                                 simulation_step: int) -> Optional[Disruption]:
        """Generate a specific type of disruption"""
        template = self.disruption_templates[disruption_type]
        
        # Generate disruption parameters
        severity = random.uniform(*template['severity_range'])
        duration_hours = random.randint(*template['duration_range'])
        
        # Select affected entities
        affected_entities = await self._select_affected_entities(
            template['affected_entities'], disruption_type
        )
        
        if not affected_entities:
            return None
        
        # Calculate impact metrics
        impact_metrics = await self._calculate_impact_metrics(
            disruption_type, severity, affected_entities
        )
        
        # Create disruption
        disruption = Disruption(
            type=disruption_type.value,
            severity=severity,
            affected_entities=affected_entities,
            start_time=self.simulator.current_time,
            duration_hours=duration_hours,
            impact_metrics=impact_metrics
        )
        
        # Notify simulator
        self.simulator.add_disruption(disruption)
        
        return disruption
    
    async def _select_affected_entities(self, entity_type: str, 
                                      disruption_type: DisruptionType) -> List[str]:
        """Select entities affected by the disruption"""
        affected_entities = []
        
        if entity_type == 'suppliers':
            available_suppliers = [s_id for s_id, supplier in self.simulator.suppliers.items()]
            if available_suppliers:
                # Select 1-3 suppliers based on disruption severity
                num_affected = min(len(available_suppliers), random.randint(1, 3))
                affected_entities = random.sample(available_suppliers, num_affected)
        
        elif entity_type == 'warehouses':
            available_warehouses = [w_id for w_id, warehouse in self.simulator.warehouses.items()]
            if available_warehouses:
                num_affected = min(len(available_warehouses), random.randint(1, 2))
                affected_entities = random.sample(available_warehouses, num_affected)
        
        elif entity_type == 'products':
            available_products = [p_id for p_id, product in self.simulator.products.items()]
            if available_products:
                num_affected = min(len(available_products), random.randint(1, 5))
                affected_entities = random.sample(available_products, num_affected)
        
        elif entity_type == 'routes':
            # Generate route IDs for simulation
            route_ids = [f"route_{i}" for i in range(random.randint(1, 3))]
            affected_entities = route_ids
        
        elif entity_type == 'vehicles':
            # Generate vehicle IDs for simulation
            vehicle_ids = [f"vehicle_{i}" for i in range(random.randint(1, 2))]
            affected_entities = vehicle_ids
        
        return affected_entities
    
    async def _calculate_impact_metrics(self, disruption_type: DisruptionType, 
                                      severity: float, affected_entities: List[str]) -> Dict[str, float]:
        """Calculate impact metrics for the disruption"""
        impact_metrics = {}
        
        if disruption_type == DisruptionType.SUPPLIER_OUTAGE:
            impact_metrics['capacity_reduction'] = severity
            impact_metrics['reliability_impact'] = severity * 0.8
        
        elif disruption_type == DisruptionType.TRANSPORT_DELAY:
            impact_metrics['delay_factor'] = 1 + severity
            impact_metrics['cost_increase'] = severity * 0.3
        
        elif disruption_type == DisruptionType.DEMAND_SPIKE:
            impact_metrics['demand_multiplier'] = 1 + severity
            impact_metrics['inventory_pressure'] = severity
        
        elif disruption_type == DisruptionType.WAREHOUSE_OUTAGE:
            impact_metrics['capacity_loss'] = severity
            impact_metrics['service_impact'] = severity * 0.9
        
        elif disruption_type == DisruptionType.COST_INCREASE:
            impact_metrics['cost_multiplier'] = 1 + severity
            impact_metrics['profit_impact'] = -severity * 0.5
        
        elif disruption_type == DisruptionType.LEAD_TIME_DELAY:
            impact_metrics['lead_time_multiplier'] = 1 + severity
            impact_metrics['planning_complexity'] = severity * 0.6
        
        elif disruption_type == DisruptionType.ROUTE_BLOCKAGE:
            impact_metrics['accessibility_loss'] = severity
            impact_metrics['reroute_cost'] = severity * 0.4
        
        elif disruption_type == DisruptionType.VEHICLE_BREAKDOWN:
            impact_metrics['capacity_loss'] = severity
            impact_metrics['maintenance_cost'] = severity * 0.3
        
        elif disruption_type == DisruptionType.WEATHER_DELAY:
            impact_metrics['delay_factor'] = 1 + severity * 0.5
            impact_metrics['safety_risk'] = severity * 0.7
        
        elif disruption_type == DisruptionType.QUALITY_ISSUE:
            impact_metrics['quality_reduction'] = severity
            impact_metrics['rework_cost'] = severity * 0.4
        
        return impact_metrics
    
    async def _update_active_disruptions(self):
        """Update status of active disruptions"""
        current_time = self.simulator.current_time
        still_active = []
        
        for disruption in self.active_disruptions:
            elapsed_hours = (current_time - disruption.start_time).total_seconds() / 3600
            
            if elapsed_hours < disruption.duration_hours:
                still_active.append(disruption)
            else:
                # Disruption has ended
                await self._handle_disruption_end(disruption)
        
        self.active_disruptions = still_active
    
    async def _handle_disruption_end(self, disruption: Disruption):
        """Handle the end of a disruption"""
        # Notify agents that disruption has ended
        await self.simulator.broker.broadcast_message(
            "disruption_simulator",
            MessageType.NOTIFICATION,
            {
                'type': 'disruption_ended',
                'disruption': disruption.__dict__
            }
        )
    
    async def create_custom_disruption(self, disruption_type: str, severity: float,
                                     affected_entities: List[str], duration_hours: int) -> Disruption:
        """Create a custom disruption for testing"""
        disruption = Disruption(
            type=disruption_type,
            severity=severity,
            affected_entities=affected_entities,
            start_time=self.simulator.current_time,
            duration_hours=duration_hours,
            impact_metrics={}
        )
        
        # Calculate impact metrics
        disruption.impact_metrics = await self._calculate_impact_metrics(
            DisruptionType(disruption_type), severity, affected_entities
        )
        
        # Add to simulator
        self.simulator.add_disruption(disruption)
        self.active_disruptions.append(disruption)
        self.disruption_history.append(disruption)
        
        return disruption
    
    def get_disruption_statistics(self) -> Dict[str, Any]:
        """Get statistics about disruptions"""
        if not self.disruption_history:
            return {'total_disruptions': 0}
        
        disruption_types = [d.type for d in self.disruption_history]
        type_counts = {}
        for dt in disruption_types:
            type_counts[dt] = type_counts.get(dt, 0) + 1
        
        avg_severity = np.mean([d.severity for d in self.disruption_history])
        avg_duration = np.mean([d.duration_hours for d in self.disruption_history])
        
        return {
            'total_disruptions': len(self.disruption_history),
            'active_disruptions': len(self.active_disruptions),
            'disruption_types': type_counts,
            'average_severity': avg_severity,
            'average_duration_hours': avg_duration,
            'most_common_type': max(type_counts.items(), key=lambda x: x[1])[0] if type_counts else None
        }
    
    def adjust_disruption_probabilities(self, adjustments: Dict[str, float]):
        """Adjust disruption probabilities for different types"""
        for disruption_type_str, new_probability in adjustments.items():
            try:
                disruption_type = DisruptionType(disruption_type_str)
                self.disruption_probabilities[disruption_type] = new_probability
            except ValueError:
                print(f"Invalid disruption type: {disruption_type_str}")
    
    def get_disruption_forecast(self, horizon_steps: int = 100) -> Dict[str, Any]:
        """Forecast potential disruptions"""
        forecast = {}
        
        for disruption_type, probability in self.disruption_probabilities.items():
            expected_count = probability * horizon_steps
            forecast[disruption_type.value] = {
                'expected_count': expected_count,
                'probability': probability,
                'risk_level': 'high' if probability > 0.05 else 'medium' if probability > 0.02 else 'low'
            }
        
        return forecast


class AdaptationEngine:
    """Engine for real-time adaptation to disruptions"""
    
    def __init__(self, simulator: SupplyChainSimulator):
        self.simulator = simulator
        self.adaptation_strategies = {
            'supplier_outage': self._adapt_to_supplier_outage,
            'transport_delay': self._adapt_to_transport_delay,
            'demand_spike': self._adapt_to_demand_spike,
            'warehouse_outage': self._adapt_to_warehouse_outage,
            'cost_increase': self._adapt_to_cost_increase,
            'lead_time_delay': self._adapt_to_lead_time_delay,
            'route_blockage': self._adapt_to_route_blockage,
            'vehicle_breakdown': self._adapt_to_vehicle_breakdown,
            'weather_delay': self._adapt_to_weather_delay,
            'quality_issue': self._adapt_to_quality_issue
        }
        
        self.adaptation_history: List[Dict[str, Any]] = []
        
    async def trigger_adaptation(self, disruption: Disruption) -> Dict[str, Any]:
        """Trigger adaptation strategies for a disruption"""
        adaptation_result = {
            'disruption_id': disruption.id,
            'disruption_type': disruption.type,
            'adaptation_strategies': [],
            'success': False,
            'timestamp': datetime.now()
        }
        
        if disruption.type in self.adaptation_strategies:
            strategy_result = await self.adaptation_strategies[disruption.type](disruption)
            adaptation_result['adaptation_strategies'] = strategy_result
            adaptation_result['success'] = len(strategy_result) > 0
        
        self.adaptation_history.append(adaptation_result)
        return adaptation_result
    
    async def _adapt_to_supplier_outage(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to supplier outage"""
        strategies = []
        
        # Strategy 1: Activate backup suppliers
        strategies.append({
            'strategy': 'activate_backup_suppliers',
            'description': 'Activate backup suppliers for affected products',
            'priority': 'high',
            'estimated_effectiveness': 0.8
        })
        
        # Strategy 2: Increase safety stock
        strategies.append({
            'strategy': 'increase_safety_stock',
            'description': 'Increase safety stock levels for critical products',
            'priority': 'medium',
            'estimated_effectiveness': 0.6
        })
        
        # Strategy 3: Expedite alternative sourcing
        strategies.append({
            'strategy': 'expedite_alternative_sourcing',
            'description': 'Expedite sourcing from alternative suppliers',
            'priority': 'high',
            'estimated_effectiveness': 0.7
        })
        
        return strategies
    
    async def _adapt_to_transport_delay(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to transport delay"""
        strategies = []
        
        # Strategy 1: Use alternative routes
        strategies.append({
            'strategy': 'use_alternative_routes',
            'description': 'Route deliveries through alternative paths',
            'priority': 'high',
            'estimated_effectiveness': 0.7
        })
        
        # Strategy 2: Expedite critical deliveries
        strategies.append({
            'strategy': 'expedite_critical_deliveries',
            'description': 'Prioritize and expedite critical deliveries',
            'priority': 'high',
            'estimated_effectiveness': 0.8
        })
        
        # Strategy 3: Use local distribution
        strategies.append({
            'strategy': 'use_local_distribution',
            'description': 'Use local distribution centers when possible',
            'priority': 'medium',
            'estimated_effectiveness': 0.5
        })
        
        return strategies
    
    async def _adapt_to_demand_spike(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to demand spike"""
        strategies = []
        
        # Strategy 1: Increase production capacity
        strategies.append({
            'strategy': 'increase_production_capacity',
            'description': 'Increase production capacity to meet demand',
            'priority': 'high',
            'estimated_effectiveness': 0.6
        })
        
        # Strategy 2: Expedite procurement
        strategies.append({
            'strategy': 'expedite_procurement',
            'description': 'Expedite procurement of additional inventory',
            'priority': 'high',
            'estimated_effectiveness': 0.7
        })
        
        # Strategy 3: Implement demand management
        strategies.append({
            'strategy': 'implement_demand_management',
            'description': 'Implement demand management strategies',
            'priority': 'medium',
            'estimated_effectiveness': 0.4
        })
        
        return strategies
    
    async def _adapt_to_warehouse_outage(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to warehouse outage"""
        strategies = []
        
        # Strategy 1: Redistribute inventory
        strategies.append({
            'strategy': 'redistribute_inventory',
            'description': 'Redistribute inventory to operational warehouses',
            'priority': 'high',
            'estimated_effectiveness': 0.8
        })
        
        # Strategy 2: Use temporary storage
        strategies.append({
            'strategy': 'use_temporary_storage',
            'description': 'Use temporary storage facilities',
            'priority': 'medium',
            'estimated_effectiveness': 0.6
        })
        
        # Strategy 3: Expedite repairs
        strategies.append({
            'strategy': 'expedite_repairs',
            'description': 'Expedite warehouse repairs and restoration',
            'priority': 'high',
            'estimated_effectiveness': 0.5
        })
        
        return strategies
    
    async def _adapt_to_cost_increase(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to cost increase"""
        strategies = []
        
        # Strategy 1: Negotiate better terms
        strategies.append({
            'strategy': 'negotiate_better_terms',
            'description': 'Negotiate better terms with suppliers',
            'priority': 'medium',
            'estimated_effectiveness': 0.4
        })
        
        # Strategy 2: Find alternative suppliers
        strategies.append({
            'strategy': 'find_alternative_suppliers',
            'description': 'Find alternative suppliers with better pricing',
            'priority': 'high',
            'estimated_effectiveness': 0.6
        })
        
        # Strategy 3: Optimize procurement quantities
        strategies.append({
            'strategy': 'optimize_procurement_quantities',
            'description': 'Optimize procurement quantities to reduce costs',
            'priority': 'medium',
            'estimated_effectiveness': 0.3
        })
        
        return strategies
    
    async def _adapt_to_lead_time_delay(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to lead time delay"""
        strategies = []
        
        # Strategy 1: Increase safety stock
        strategies.append({
            'strategy': 'increase_safety_stock',
            'description': 'Increase safety stock to buffer against delays',
            'priority': 'high',
            'estimated_effectiveness': 0.7
        })
        
        # Strategy 2: Expedite critical orders
        strategies.append({
            'strategy': 'expedite_critical_orders',
            'description': 'Expedite critical orders with suppliers',
            'priority': 'high',
            'estimated_effectiveness': 0.6
        })
        
        # Strategy 3: Use local suppliers
        strategies.append({
            'strategy': 'use_local_suppliers',
            'description': 'Use local suppliers with shorter lead times',
            'priority': 'medium',
            'estimated_effectiveness': 0.5
        })
        
        return strategies
    
    async def _adapt_to_route_blockage(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to route blockage"""
        strategies = []
        
        # Strategy 1: Find alternative routes
        strategies.append({
            'strategy': 'find_alternative_routes',
            'description': 'Find and use alternative delivery routes',
            'priority': 'high',
            'estimated_effectiveness': 0.8
        })
        
        # Strategy 2: Use different transportation modes
        strategies.append({
            'strategy': 'use_different_transportation_modes',
            'description': 'Use different transportation modes (air, rail, etc.)',
            'priority': 'medium',
            'estimated_effectiveness': 0.6
        })
        
        # Strategy 3: Delay non-critical deliveries
        strategies.append({
            'strategy': 'delay_non_critical_deliveries',
            'description': 'Delay non-critical deliveries to prioritize urgent ones',
            'priority': 'low',
            'estimated_effectiveness': 0.3
        })
        
        return strategies
    
    async def _adapt_to_vehicle_breakdown(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to vehicle breakdown"""
        strategies = []
        
        # Strategy 1: Use backup vehicles
        strategies.append({
            'strategy': 'use_backup_vehicles',
            'description': 'Use backup vehicles to replace broken ones',
            'priority': 'high',
            'estimated_effectiveness': 0.8
        })
        
        # Strategy 2: Expedite repairs
        strategies.append({
            'strategy': 'expedite_repairs',
            'description': 'Expedite vehicle repairs and maintenance',
            'priority': 'high',
            'estimated_effectiveness': 0.5
        })
        
        # Strategy 3: Redistribute loads
        strategies.append({
            'strategy': 'redistribute_loads',
            'description': 'Redistribute loads to operational vehicles',
            'priority': 'medium',
            'estimated_effectiveness': 0.6
        })
        
        return strategies
    
    async def _adapt_to_weather_delay(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to weather delay"""
        strategies = []
        
        # Strategy 1: Wait for weather improvement
        strategies.append({
            'strategy': 'wait_for_weather_improvement',
            'description': 'Wait for weather conditions to improve',
            'priority': 'low',
            'estimated_effectiveness': 0.9
        })
        
        # Strategy 2: Use weather-resistant routes
        strategies.append({
            'strategy': 'use_weather_resistant_routes',
            'description': 'Use routes less affected by weather',
            'priority': 'medium',
            'estimated_effectiveness': 0.6
        })
        
        # Strategy 3: Expedite when safe
        strategies.append({
            'strategy': 'expedite_when_safe',
            'description': 'Expedite deliveries when weather conditions improve',
            'priority': 'medium',
            'estimated_effectiveness': 0.7
        })
        
        return strategies
    
    async def _adapt_to_quality_issue(self, disruption: Disruption) -> List[Dict[str, Any]]:
        """Adapt to quality issue"""
        strategies = []
        
        # Strategy 1: Implement quality controls
        strategies.append({
            'strategy': 'implement_quality_controls',
            'description': 'Implement additional quality control measures',
            'priority': 'high',
            'estimated_effectiveness': 0.8
        })
        
        # Strategy 2: Find alternative suppliers
        strategies.append({
            'strategy': 'find_alternative_suppliers',
            'description': 'Find alternative suppliers with better quality',
            'priority': 'high',
            'estimated_effectiveness': 0.7
        })
        
        # Strategy 3: Implement rework processes
        strategies.append({
            'strategy': 'implement_rework_processes',
            'description': 'Implement rework processes for affected products',
            'priority': 'medium',
            'estimated_effectiveness': 0.5
        })
        
        return strategies
    
    def get_adaptation_statistics(self) -> Dict[str, Any]:
        """Get statistics about adaptations"""
        if not self.adaptation_history:
            return {'total_adaptations': 0}
        
        successful_adaptations = sum(1 for a in self.adaptation_history if a['success'])
        success_rate = successful_adaptations / len(self.adaptation_history)
        
        strategy_counts = {}
        for adaptation in self.adaptation_history:
            for strategy in adaptation['adaptation_strategies']:
                strategy_name = strategy['strategy']
                strategy_counts[strategy_name] = strategy_counts.get(strategy_name, 0) + 1
        
        return {
            'total_adaptations': len(self.adaptation_history),
            'successful_adaptations': successful_adaptations,
            'success_rate': success_rate,
            'strategy_counts': strategy_counts,
            'most_used_strategy': max(strategy_counts.items(), key=lambda x: x[1])[0] if strategy_counts else None
        }
