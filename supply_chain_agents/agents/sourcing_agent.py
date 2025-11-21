"""
Sourcing Agent - Handles supplier selection, procurement, and supplier relationship management
"""

import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
import asyncio

from core import BaseAgent, AgentType, MessageType, Message, Supplier, Product, Order


class SourcingAgent(BaseAgent):
    """Agent responsible for sourcing decisions and supplier management"""
    
    def __init__(self, agent_id: str = "sourcing_agent"):
        super().__init__(agent_id, AgentType.SOURCING)
        
        # Supplier evaluation criteria weights
        self.criteria_weights = {
            'cost': 0.3,
            'reliability': 0.25,
            'lead_time': 0.2,
            'quality': 0.15,
            'capacity': 0.1
        }
        
        # Supplier performance tracking
        self.supplier_performance: Dict[str, Dict[str, List[float]]] = {}
        self.supplier_relationships: Dict[str, Dict[str, Any]] = {}
        
        # Demand forecasting model
        self.demand_forecaster = RandomForestRegressor(n_estimators=100, random_state=42)
        self.demand_scaler = StandardScaler()
        self.demand_history: Dict[str, List[float]] = {}
        
        # Procurement parameters
        self.safety_stock_multiplier = 1.5
        self.reorder_point_buffer = 0.2
        self.max_supplier_diversity = 3
        
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming messages"""
        if message.message_type == MessageType.REQUEST:
            if message.content.get('type') == 'procurement_request':
                return await self._handle_procurement_request(message)
            elif message.content.get('type') == 'supplier_evaluation':
                return await self._handle_supplier_evaluation_request(message)
            elif message.content.get('type') == 'demand_forecast':
                return await self._handle_demand_forecast_request(message)
        
        elif message.message_type == MessageType.DISRUPTION:
            return await self._handle_disruption(message)
        
        return None
    
    async def make_decision(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Make sourcing decisions based on current context"""
        decisions = {}
        
        # Analyze current inventory levels
        inventory_context = context.get('inventory', {})
        for product_id, inventory_data in inventory_context.items():
            if inventory_data['current_stock'] < inventory_data['reorder_point']:
                procurement_decision = await self._decide_procurement(product_id, inventory_data)
                decisions[f'procurement_{product_id}'] = procurement_decision
        
        # Evaluate supplier performance
        supplier_evaluations = await self._evaluate_suppliers()
        decisions['supplier_evaluations'] = supplier_evaluations
        
        # Update demand forecasts
        demand_forecasts = await self._update_demand_forecasts()
        decisions['demand_forecasts'] = demand_forecasts
        
        return decisions
    
    async def _handle_procurement_request(self, message: Message) -> Message:
        """Handle procurement requests from inventory agent"""
        product_id = message.content.get('product_id')
        quantity = message.content.get('quantity', 0)
        urgency = message.content.get('urgency', 'normal')
        
        # Select best supplier for this product
        supplier_decision = await self._select_supplier(product_id, quantity, urgency)
        
        # Create procurement order
        procurement_order = {
            'product_id': product_id,
            'quantity': quantity,
            'supplier_id': supplier_decision['supplier_id'],
            'estimated_cost': supplier_decision['estimated_cost'],
            'lead_time': supplier_decision['lead_time'],
            'confidence': supplier_decision['confidence']
        }
        
        return await self.send_message(
            message.sender,
            MessageType.RESPONSE,
            {
                'type': 'procurement_response',
                'procurement_order': procurement_order
            }
        )
    
    async def _handle_supplier_evaluation_request(self, message: Message) -> Message:
        """Handle supplier evaluation requests"""
        supplier_id = message.content.get('supplier_id')
        evaluation = await self._evaluate_single_supplier(supplier_id)
        
        return await self.send_message(
            message.sender,
            MessageType.RESPONSE,
            {
                'type': 'supplier_evaluation_response',
                'supplier_id': supplier_id,
                'evaluation': evaluation
            }
        )
    
    async def _handle_demand_forecast_request(self, message: Message) -> Message:
        """Handle demand forecast requests"""
        product_id = message.content.get('product_id')
        forecast_horizon = message.content.get('forecast_horizon', 30)
        
        forecast = await self._generate_demand_forecast(product_id, forecast_horizon)
        
        return await self.send_message(
            message.sender,
            MessageType.RESPONSE,
            {
                'type': 'demand_forecast_response',
                'product_id': product_id,
                'forecast': forecast
            }
        )
    
    async def _handle_disruption(self, message: Message) -> Message:
        """Handle supply chain disruptions"""
        disruption = message.content.get('disruption', {})
        disruption_type = disruption.get('type', '')
        
        if disruption_type == 'supplier_outage':
            await self._handle_supplier_outage(disruption)
        elif disruption_type == 'cost_increase':
            await self._handle_cost_increase(disruption)
        elif disruption_type == 'lead_time_delay':
            await self._handle_lead_time_delay(disruption)
        
        # Notify other agents about sourcing strategy changes
        return await self.send_message(
            "broadcast",
            MessageType.NOTIFICATION,
            {
                'type': 'sourcing_strategy_update',
                'disruption_impact': disruption.get('severity', 0.5),
                'alternative_suppliers': await self._identify_alternative_suppliers()
            }
        )
    
    async def _select_supplier(self, product_id: str, quantity: int, urgency: str) -> Dict[str, Any]:
        """Select the best supplier for a given product and quantity"""
        # Get available suppliers for this product
        available_suppliers = await self._get_available_suppliers(product_id)
        
        if not available_suppliers:
            return {
                'supplier_id': None,
                'estimated_cost': float('inf'),
                'lead_time': float('inf'),
                'confidence': 0.0,
                'reason': 'No available suppliers'
            }
        
        # Score each supplier
        supplier_scores = []
        for supplier_id in available_suppliers:
            score = await self._calculate_supplier_score(supplier_id, product_id, quantity, urgency)
            supplier_scores.append((supplier_id, score))
        
        # Select best supplier
        supplier_scores.sort(key=lambda x: x[1]['total_score'], reverse=True)
        best_supplier_id, best_score = supplier_scores[0]
        
        # Calculate estimated cost and lead time
        supplier_data = self.supplier_relationships.get(best_supplier_id, {})
        base_cost = supplier_data.get('base_cost', 100.0)
        cost_multiplier = supplier_data.get('cost_multiplier', 1.0)
        base_lead_time = supplier_data.get('base_lead_time', 7)
        
        # Adjust for urgency
        urgency_multiplier = {'low': 1.0, 'normal': 1.0, 'high': 1.2, 'critical': 1.5}.get(urgency, 1.0)
        
        estimated_cost = base_cost * quantity * cost_multiplier * urgency_multiplier
        lead_time = max(1, int(base_lead_time * urgency_multiplier))
        
        return {
            'supplier_id': best_supplier_id,
            'estimated_cost': estimated_cost,
            'lead_time': lead_time,
            'confidence': best_score['total_score'],
            'reason': f"Selected based on {best_score['criteria']}"
        }
    
    async def _calculate_supplier_score(self, supplier_id: str, product_id: str, 
                                      quantity: int, urgency: str) -> Dict[str, Any]:
        """Calculate comprehensive supplier score"""
        supplier_data = self.supplier_relationships.get(supplier_id, {})
        performance_data = self.supplier_performance.get(supplier_id, {})
        
        # Cost score (lower is better)
        base_cost = supplier_data.get('base_cost', 100.0)
        cost_score = max(0, 1 - (base_cost - 50) / 200)  # Normalize to 0-1
        
        # Reliability score
        reliability_history = performance_data.get('reliability', [0.8])
        reliability_score = np.mean(reliability_history)
        
        # Lead time score (shorter is better)
        base_lead_time = supplier_data.get('base_lead_time', 7)
        lead_time_score = max(0, 1 - (base_lead_time - 1) / 20)  # Normalize to 0-1
        
        # Quality score
        quality_history = performance_data.get('quality', [0.9])
        quality_score = np.mean(quality_history)
        
        # Capacity score
        capacity_limit = supplier_data.get('capacity_limit', 1000)
        capacity_score = min(1.0, quantity / capacity_limit)
        
        # Calculate weighted total score
        scores = {
            'cost': cost_score,
            'reliability': reliability_score,
            'lead_time': lead_time_score,
            'quality': quality_score,
            'capacity': capacity_score
        }
        
        total_score = sum(scores[criterion] * weight 
                         for criterion, weight in self.criteria_weights.items())
        
        # Adjust for urgency
        if urgency == 'critical':
            total_score *= 1.2  # Boost score for critical orders
        
        return {
            'total_score': total_score,
            'scores': scores,
            'criteria': 'weighted_composite'
        }
    
    async def _get_available_suppliers(self, product_id: str) -> List[str]:
        """Get list of available suppliers for a product"""
        # In a real system, this would query a supplier-product mapping database
        # For simulation, return all active suppliers
        return [supplier_id for supplier_id, data in self.supplier_relationships.items()
                if data.get('is_active', True)]
    
    async def _evaluate_suppliers(self) -> Dict[str, Any]:
        """Evaluate all suppliers and return rankings"""
        evaluations = {}
        
        for supplier_id in self.supplier_relationships.keys():
            evaluation = await self._evaluate_single_supplier(supplier_id)
            evaluations[supplier_id] = evaluation
        
        # Sort suppliers by overall score
        sorted_suppliers = sorted(evaluations.items(), 
                                key=lambda x: x[1]['overall_score'], reverse=True)
        
        return {
            'evaluations': evaluations,
            'rankings': sorted_suppliers,
            'top_supplier': sorted_suppliers[0][0] if sorted_suppliers else None
        }
    
    async def _evaluate_single_supplier(self, supplier_id: str) -> Dict[str, Any]:
        """Evaluate a single supplier"""
        performance_data = self.supplier_performance.get(supplier_id, {})
        relationship_data = self.supplier_relationships.get(supplier_id, {})
        
        # Calculate performance metrics
        reliability = np.mean(performance_data.get('reliability', [0.8]))
        quality = np.mean(performance_data.get('quality', [0.9]))
        on_time_delivery = np.mean(performance_data.get('on_time_delivery', [0.85]))
        
        # Calculate overall score
        overall_score = (reliability * 0.4 + quality * 0.3 + on_time_delivery * 0.3)
        
        return {
            'supplier_id': supplier_id,
            'overall_score': overall_score,
            'reliability': reliability,
            'quality': quality,
            'on_time_delivery': on_time_delivery,
            'total_orders': len(performance_data.get('order_history', [])),
            'relationship_strength': relationship_data.get('relationship_strength', 0.5),
            'recommendation': 'excellent' if overall_score > 0.9 else 
                            'good' if overall_score > 0.7 else 
                            'fair' if overall_score > 0.5 else 'poor'
        }
    
    async def _generate_demand_forecast(self, product_id: str, horizon_days: int) -> Dict[str, Any]:
        """Generate demand forecast for a product"""
        if product_id not in self.demand_history:
            # Initialize with default demand pattern
            self.demand_history[product_id] = [100, 105, 98, 110, 95, 102, 108]
        
        demand_data = self.demand_history[product_id]
        
        # Simple moving average forecast
        window_size = min(7, len(demand_data))
        recent_demand = demand_data[-window_size:]
        base_forecast = np.mean(recent_demand)
        
        # Add trend component
        if len(demand_data) > 1:
            trend = np.polyfit(range(len(demand_data)), demand_data, 1)[0]
        else:
            trend = 0
        
        # Generate forecast
        forecast_values = []
        for day in range(1, horizon_days + 1):
            forecast_value = base_forecast + (trend * day)
            # Add some randomness for realism
            forecast_value += np.random.normal(0, base_forecast * 0.1)
            forecast_values.append(max(0, forecast_value))
        
        return {
            'product_id': product_id,
            'forecast_horizon': horizon_days,
            'forecast_values': forecast_values,
            'confidence': 0.8,  # Simplified confidence score
            'trend': trend,
            'base_demand': base_forecast
        }
    
    async def _update_demand_forecasts(self) -> Dict[str, Any]:
        """Update demand forecasts for all products"""
        forecasts = {}
        
        for product_id in self.demand_history.keys():
            forecast = await self._generate_demand_forecast(product_id, 30)
            forecasts[product_id] = forecast
        
        return forecasts
    
    async def _decide_procurement(self, product_id: str, inventory_data: Dict[str, Any]) -> Dict[str, Any]:
        """Decide on procurement for a product"""
        current_stock = inventory_data['current_stock']
        reorder_point = inventory_data['reorder_point']
        max_stock = inventory_data.get('max_stock', reorder_point * 3)
        
        # Calculate procurement quantity
        procurement_quantity = max_stock - current_stock
        
        # Select supplier
        supplier_decision = await self._select_supplier(product_id, procurement_quantity, 'normal')
        
        return {
            'product_id': product_id,
            'procurement_quantity': procurement_quantity,
            'supplier_id': supplier_decision['supplier_id'],
            'estimated_cost': supplier_decision['estimated_cost'],
            'lead_time': supplier_decision['lead_time'],
            'confidence': supplier_decision['confidence']
        }
    
    async def _handle_supplier_outage(self, disruption: Dict[str, Any]):
        """Handle supplier outage disruption"""
        affected_supplier = disruption.get('affected_entities', [])
        
        for supplier_id in affected_supplier:
            if supplier_id in self.supplier_relationships:
                self.supplier_relationships[supplier_id]['is_active'] = False
        
        # Update supplier performance metrics
        self.update_metrics('supplier_outages', len(affected_supplier))
    
    async def _handle_cost_increase(self, disruption: Dict[str, Any]):
        """Handle cost increase disruption"""
        affected_suppliers = disruption.get('affected_entities', [])
        cost_increase_factor = 1 + disruption.get('severity', 0.5)
        
        for supplier_id in affected_suppliers:
            if supplier_id in self.supplier_relationships:
                current_multiplier = self.supplier_relationships[supplier_id].get('cost_multiplier', 1.0)
                self.supplier_relationships[supplier_id]['cost_multiplier'] = current_multiplier * cost_increase_factor
        
        self.update_metrics('cost_increases', cost_increase_factor)
    
    async def _handle_lead_time_delay(self, disruption: Dict[str, Any]):
        """Handle lead time delay disruption"""
        affected_suppliers = disruption.get('affected_entities', [])
        delay_factor = 1 + disruption.get('severity', 0.5)
        
        for supplier_id in affected_suppliers:
            if supplier_id in self.supplier_relationships:
                current_lead_time = self.supplier_relationships[supplier_id].get('base_lead_time', 7)
                self.supplier_relationships[supplier_id]['base_lead_time'] = int(current_lead_time * delay_factor)
        
        self.update_metrics('lead_time_delays', delay_factor)
    
    async def _identify_alternative_suppliers(self) -> List[str]:
        """Identify alternative suppliers when primary suppliers are disrupted"""
        active_suppliers = [supplier_id for supplier_id, data in self.supplier_relationships.items()
                           if data.get('is_active', True)]
        
        # Sort by performance score
        supplier_scores = []
        for supplier_id in active_suppliers:
            evaluation = await self._evaluate_single_supplier(supplier_id)
            supplier_scores.append((supplier_id, evaluation['overall_score']))
        
        supplier_scores.sort(key=lambda x: x[1], reverse=True)
        
        return [supplier_id for supplier_id, _ in supplier_scores[:self.max_supplier_diversity]]
    
    def update_supplier_performance(self, supplier_id: str, metric: str, value: float):
        """Update supplier performance metrics"""
        if supplier_id not in self.supplier_performance:
            self.supplier_performance[supplier_id] = {}
        
        if metric not in self.supplier_performance[supplier_id]:
            self.supplier_performance[supplier_id][metric] = []
        
        self.supplier_performance[supplier_id][metric].append(value)
        
        # Keep only recent performance data
        if len(self.supplier_performance[supplier_id][metric]) > 100:
            self.supplier_performance[supplier_id][metric] = self.supplier_performance[supplier_id][metric][-100:]
    
    def add_supplier_relationship(self, supplier_id: str, supplier_data: Dict[str, Any]):
        """Add or update supplier relationship data"""
        self.supplier_relationships[supplier_id] = supplier_data
    
    def update_demand_history(self, product_id: str, demand_value: float):
        """Update demand history for forecasting"""
        if product_id not in self.demand_history:
            self.demand_history[product_id] = []
        
        self.demand_history[product_id].append(demand_value)
        
        # Keep only recent demand data
        if len(self.demand_history[product_id]) > 365:
            self.demand_history[product_id] = self.demand_history[product_id][-365:]
