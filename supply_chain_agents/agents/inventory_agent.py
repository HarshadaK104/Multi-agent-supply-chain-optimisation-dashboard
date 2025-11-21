"""
Inventory Agent - Handles stock management, demand forecasting, and inventory optimization
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import StandardScaler
from scipy import stats
import asyncio

from core import BaseAgent, AgentType, MessageType, Message, Product, Warehouse, Order


class InventoryAgent(BaseAgent):
    """Agent responsible for inventory management and demand forecasting"""
    
    def __init__(self, agent_id: str = "inventory_agent"):
        super().__init__(agent_id, AgentType.INVENTORY)
        
        # Inventory management parameters
        self.safety_stock_multiplier = 1.5
        self.reorder_point_multiplier = 1.2
        self.max_inventory_turns = 12  # Target inventory turnover per year
        
        # Demand forecasting
        self.demand_forecaster = RandomForestRegressor(n_estimators=100, random_state=42)
        self.demand_scaler = StandardScaler()
        self.demand_history: Dict[str, List[float]] = {}
        self.seasonal_patterns: Dict[str, Dict[str, float]] = {}
        
        # Inventory tracking
        self.current_inventory: Dict[str, Dict[str, Any]] = {}
        self.reorder_points: Dict[str, float] = {}
        self.max_stock_levels: Dict[str, float] = {}
        self.lead_times: Dict[str, int] = {}
        
        # Performance metrics
        self.service_level_target = 0.95
        self.stockout_costs: Dict[str, float] = {}
        self.holding_costs: Dict[str, float] = {}
        
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming messages"""
        if message.message_type == MessageType.REQUEST:
            if message.content.get('type') == 'inventory_check':
                return await self._handle_inventory_check(message)
            elif message.content.get('type') == 'demand_update':
                return await self._handle_demand_update(message)
            elif message.content.get('type') == 'stock_replenishment':
                return await self._handle_stock_replenishment(message)
        
        elif message.message_type == MessageType.DISRUPTION:
            return await self._handle_disruption(message)
        
        return None
    
    async def make_decision(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Make inventory management decisions"""
        decisions = {}
        
        # Check all products for reorder needs
        reorder_decisions = await self._check_reorder_needs()
        decisions['reorder_decisions'] = reorder_decisions
        
        # Update demand forecasts
        demand_forecasts = await self._update_demand_forecasts()
        decisions['demand_forecasts'] = demand_forecasts
        
        # Optimize inventory levels
        optimization_decisions = await self._optimize_inventory_levels()
        decisions['optimization_decisions'] = optimization_decisions
        
        # Calculate inventory metrics
        inventory_metrics = await self._calculate_inventory_metrics()
        decisions['inventory_metrics'] = inventory_metrics
        
        return decisions
    
    async def _handle_inventory_check(self, message: Message) -> Message:
        """Handle inventory check requests"""
        product_id = message.content.get('product_id')
        warehouse_id = message.content.get('warehouse_id')
        
        inventory_status = await self._get_inventory_status(product_id, warehouse_id)
        
        return await self.send_message(
            message.sender,
            MessageType.RESPONSE,
            {
                'type': 'inventory_status',
                'product_id': product_id,
                'warehouse_id': warehouse_id,
                'inventory_status': inventory_status
            }
        )
    
    async def _handle_demand_update(self, message: Message) -> Message:
        """Handle demand update notifications"""
        product_id = message.content.get('product_id')
        demand_value = message.content.get('demand_value')
        timestamp = message.content.get('timestamp', datetime.now())
        
        # Update demand history
        self.update_demand_history(product_id, demand_value)
        
        # Recalculate reorder points
        await self._recalculate_reorder_points(product_id)
        
        return await self.send_message(
            message.sender,
            MessageType.RESPONSE,
            {
                'type': 'demand_update_confirmed',
                'product_id': product_id,
                'reorder_point_updated': True
            }
        )
    
    async def _handle_stock_replenishment(self, message: Message) -> Message:
        """Handle stock replenishment notifications"""
        product_id = message.content.get('product_id')
        quantity = message.content.get('quantity')
        warehouse_id = message.content.get('warehouse_id')
        
        # Update inventory levels
        await self._update_inventory_level(product_id, warehouse_id, quantity)
        
        # Check if additional reorders are needed
        reorder_needed = await self._check_single_product_reorder(product_id, warehouse_id)
        
        return await self.send_message(
            message.sender,
            MessageType.RESPONSE,
            {
                'type': 'stock_replenishment_confirmed',
                'product_id': product_id,
                'warehouse_id': warehouse_id,
                'additional_reorder_needed': reorder_needed
            }
        )
    
    async def _handle_disruption(self, message: Message) -> Message:
        """Handle supply chain disruptions"""
        disruption = message.content.get('disruption', {})
        disruption_type = disruption.get('type', '')
        
        if disruption_type == 'demand_spike':
            await self._handle_demand_spike(disruption)
        elif disruption_type == 'supplier_delay':
            await self._handle_supplier_delay(disruption)
        elif disruption_type == 'warehouse_outage':
            await self._handle_warehouse_outage(disruption)
        
        # Notify other agents about inventory strategy changes
        return await self.send_message(
            "broadcast",
            MessageType.NOTIFICATION,
            {
                'type': 'inventory_strategy_update',
                'disruption_impact': disruption.get('severity', 0.5),
                'adjusted_reorder_points': self.reorder_points,
                'emergency_stock_levels': await self._calculate_emergency_stock_levels()
            }
        )
    
    async def _check_reorder_needs(self) -> Dict[str, Any]:
        """Check all products for reorder needs"""
        reorder_decisions = {}
        
        for product_id in self.current_inventory.keys():
            for warehouse_id in self.current_inventory[product_id].keys():
                reorder_decision = await self._check_single_product_reorder(product_id, warehouse_id)
                if reorder_decision['reorder_needed']:
                    key = f"{product_id}_{warehouse_id}"
                    reorder_decisions[key] = reorder_decision
        
        return reorder_decisions
    
    async def _check_single_product_reorder(self, product_id: str, warehouse_id: str) -> Dict[str, Any]:
        """Check if a single product needs reordering"""
        current_stock = self.current_inventory.get(product_id, {}).get(warehouse_id, {}).get('current_stock', 0)
        reorder_point = self.reorder_points.get(product_id, 0)
        
        reorder_needed = current_stock <= reorder_point
        
        if reorder_needed:
            # Calculate reorder quantity
            max_stock = self.max_stock_levels.get(product_id, reorder_point * 3)
            reorder_quantity = max_stock - current_stock
            
            # Get demand forecast for lead time
            lead_time = self.lead_times.get(product_id, 7)
            demand_forecast = await self._get_demand_forecast(product_id, lead_time)
            expected_demand = sum(demand_forecast.get('forecast_values', [0]))
            
            # Adjust reorder quantity based on expected demand
            adjusted_quantity = max(reorder_quantity, int(expected_demand * 1.2))
            
            return {
                'reorder_needed': True,
                'product_id': product_id,
                'warehouse_id': warehouse_id,
                'current_stock': current_stock,
                'reorder_point': reorder_point,
                'reorder_quantity': adjusted_quantity,
                'urgency': 'high' if current_stock <= reorder_point * 0.5 else 'normal',
                'expected_demand': expected_demand
            }
        
        return {
            'reorder_needed': False,
            'product_id': product_id,
            'warehouse_id': warehouse_id,
            'current_stock': current_stock,
            'reorder_point': reorder_point
        }
    
    async def _get_demand_forecast(self, product_id: str, horizon_days: int) -> Dict[str, Any]:
        """Get demand forecast for a product"""
        if product_id not in self.demand_history:
            return {'forecast_values': [0] * horizon_days, 'confidence': 0.0}
        
        demand_data = self.demand_history[product_id]
        
        # Use different forecasting methods based on data availability
        if len(demand_data) < 7:
            # Simple average for limited data
            base_forecast = np.mean(demand_data)
            forecast_values = [base_forecast] * horizon_days
            confidence = 0.5
        elif len(demand_data) < 30:
            # Moving average with trend
            window_size = min(7, len(demand_data))
            recent_demand = demand_data[-window_size:]
            base_forecast = np.mean(recent_demand)
            
            # Calculate trend
            trend = np.polyfit(range(len(demand_data)), demand_data, 1)[0]
            
            forecast_values = []
            for day in range(horizon_days):
                forecast_value = base_forecast + (trend * day)
                forecast_values.append(max(0, forecast_value))
            
            confidence = 0.7
        else:
            # Advanced forecasting with seasonality
            forecast_values, confidence = await self._advanced_forecast(demand_data, horizon_days)
        
        return {
            'forecast_values': forecast_values,
            'confidence': confidence,
            'product_id': product_id,
            'horizon_days': horizon_days
        }
    
    async def _advanced_forecast(self, demand_data: List[float], horizon_days: int) -> Tuple[List[float], float]:
        """Advanced forecasting with seasonality and trend analysis"""
        try:
            # Convert to numpy array
            data = np.array(demand_data)
            
            # Detect seasonality (assuming weekly patterns)
            if len(data) >= 14:
                weekly_pattern = []
                for i in range(7):
                    weekly_values = data[i::7]
                    if len(weekly_values) > 0:
                        weekly_pattern.append(np.mean(weekly_values))
                    else:
                        weekly_pattern.append(np.mean(data))
                
                # Normalize weekly pattern
                weekly_pattern = np.array(weekly_pattern)
                weekly_pattern = weekly_pattern / np.mean(weekly_pattern)
            else:
                weekly_pattern = np.ones(7)
            
            # Calculate trend
            if len(data) > 1:
                trend = np.polyfit(range(len(data)), data, 1)[0]
            else:
                trend = 0
            
            # Calculate base level
            base_level = np.mean(data[-min(14, len(data)):])
            
            # Generate forecast
            forecast_values = []
            for day in range(horizon_days):
                seasonal_factor = weekly_pattern[day % 7]
                trend_component = trend * day
                forecast_value = (base_level + trend_component) * seasonal_factor
                forecast_values.append(max(0, forecast_value))
            
            # Calculate confidence based on data stability
            if len(data) > 7:
                recent_std = np.std(data[-7:])
                recent_mean = np.mean(data[-7:])
                cv = recent_std / recent_mean if recent_mean > 0 else 1
                confidence = max(0.1, min(0.9, 1 - cv))
            else:
                confidence = 0.5
            
            return forecast_values, confidence
            
        except Exception as e:
            # Fallback to simple average
            base_forecast = np.mean(demand_data)
            return [base_forecast] * horizon_days, 0.5
    
    async def _update_demand_forecasts(self) -> Dict[str, Any]:
        """Update demand forecasts for all products"""
        forecasts = {}
        
        for product_id in self.demand_history.keys():
            forecast = await self._get_demand_forecast(product_id, 30)
            forecasts[product_id] = forecast
        
        return forecasts
    
    async def _optimize_inventory_levels(self) -> Dict[str, Any]:
        """Optimize inventory levels based on demand patterns and costs"""
        optimization_decisions = {}
        
        for product_id in self.current_inventory.keys():
            optimization = await self._optimize_single_product(product_id)
            optimization_decisions[product_id] = optimization
        
        return optimization_decisions
    
    async def _optimize_single_product(self, product_id: str) -> Dict[str, Any]:
        """Optimize inventory levels for a single product"""
        if product_id not in self.demand_history:
            return {'optimization_applied': False, 'reason': 'No demand history'}
        
        demand_data = self.demand_history[product_id]
        
        # Calculate optimal reorder point using service level approach
        mean_demand = np.mean(demand_data)
        std_demand = np.std(demand_data)
        lead_time = self.lead_times.get(product_id, 7)
        
        # Calculate safety stock for target service level
        z_score = stats.norm.ppf(self.service_level_target)
        safety_stock = z_score * std_demand * np.sqrt(lead_time)
        
        # Calculate optimal reorder point
        optimal_reorder_point = mean_demand * lead_time + safety_stock
        
        # Calculate optimal max stock level
        holding_cost = self.holding_costs.get(product_id, 0.1)
        stockout_cost = self.stockout_costs.get(product_id, 10.0)
        
        # Economic order quantity approximation
        annual_demand = mean_demand * 365
        eoq = np.sqrt(2 * annual_demand * 50 / holding_cost)  # Assuming $50 ordering cost
        
        optimal_max_stock = optimal_reorder_point + eoq
        
        # Update reorder points and max stock levels
        old_reorder_point = self.reorder_points.get(product_id, 0)
        old_max_stock = self.max_stock_levels.get(product_id, 0)
        
        self.reorder_points[product_id] = optimal_reorder_point
        self.max_stock_levels[product_id] = optimal_max_stock
        
        return {
            'optimization_applied': True,
            'old_reorder_point': old_reorder_point,
            'new_reorder_point': optimal_reorder_point,
            'old_max_stock': old_max_stock,
            'new_max_stock': optimal_max_stock,
            'safety_stock': safety_stock,
            'service_level': self.service_level_target,
            'confidence': 0.8
        }
    
    async def _calculate_inventory_metrics(self) -> Dict[str, Any]:
        """Calculate key inventory performance metrics"""
        metrics = {}
        
        total_inventory_value = 0
        total_demand = 0
        stockout_events = 0
        
        for product_id in self.current_inventory.keys():
            product_metrics = {}
            
            # Calculate inventory value
            current_stock = sum(warehouse.get('current_stock', 0) 
                               for warehouse in self.current_inventory[product_id].values())
            product_metrics['current_stock'] = current_stock
            
            # Calculate inventory turnover
            if product_id in self.demand_history:
                annual_demand = np.sum(self.demand_history[product_id][-365:]) if len(self.demand_history[product_id]) >= 365 else np.sum(self.demand_history[product_id])
                avg_inventory = current_stock
                turnover = annual_demand / avg_inventory if avg_inventory > 0 else 0
                product_metrics['inventory_turnover'] = turnover
                total_demand += annual_demand
            
            # Check for stockouts
            reorder_point = self.reorder_points.get(product_id, 0)
            if current_stock <= reorder_point * 0.1:  # Near stockout
                stockout_events += 1
                product_metrics['stockout_risk'] = 'high'
            elif current_stock <= reorder_point:
                product_metrics['stockout_risk'] = 'medium'
            else:
                product_metrics['stockout_risk'] = 'low'
            
            metrics[product_id] = product_metrics
            total_inventory_value += current_stock * 10  # Assuming $10 per unit average cost
        
        # Overall metrics
        overall_metrics = {
            'total_inventory_value': total_inventory_value,
            'total_demand': total_demand,
            'stockout_events': stockout_events,
            'inventory_turnover_ratio': total_demand / total_inventory_value if total_inventory_value > 0 else 0,
            'service_level': 1 - (stockout_events / len(self.current_inventory)) if self.current_inventory else 1
        }
        
        return {
            'product_metrics': metrics,
            'overall_metrics': overall_metrics
        }
    
    async def _get_inventory_status(self, product_id: str, warehouse_id: str) -> Dict[str, Any]:
        """Get current inventory status for a product at a warehouse"""
        current_stock = self.current_inventory.get(product_id, {}).get(warehouse_id, {}).get('current_stock', 0)
        reorder_point = self.reorder_points.get(product_id, 0)
        max_stock = self.max_stock_levels.get(product_id, 0)
        
        # Calculate days of supply
        if product_id in self.demand_history and self.demand_history[product_id]:
            avg_daily_demand = np.mean(self.demand_history[product_id][-30:]) if len(self.demand_history[product_id]) >= 30 else np.mean(self.demand_history[product_id])
            days_of_supply = current_stock / avg_daily_demand if avg_daily_demand > 0 else float('inf')
        else:
            days_of_supply = float('inf')
        
        return {
            'product_id': product_id,
            'warehouse_id': warehouse_id,
            'current_stock': current_stock,
            'reorder_point': reorder_point,
            'max_stock': max_stock,
            'days_of_supply': days_of_supply,
            'stock_status': 'low' if current_stock <= reorder_point else 'adequate',
            'utilization': current_stock / max_stock if max_stock > 0 else 0
        }
    
    async def _recalculate_reorder_points(self, product_id: str):
        """Recalculate reorder points for a product"""
        if product_id not in self.demand_history:
            return
        
        demand_data = self.demand_history[product_id]
        if len(demand_data) < 7:
            return
        
        # Calculate new reorder point
        mean_demand = np.mean(demand_data[-30:]) if len(demand_data) >= 30 else np.mean(demand_data)
        std_demand = np.std(demand_data[-30:]) if len(demand_data) >= 30 else np.std(demand_data)
        lead_time = self.lead_times.get(product_id, 7)
        
        z_score = stats.norm.ppf(self.service_level_target)
        safety_stock = z_score * std_demand * np.sqrt(lead_time)
        
        new_reorder_point = mean_demand * lead_time + safety_stock
        self.reorder_points[product_id] = new_reorder_point
        
        # Update metrics
        self.update_metrics('reorder_point_updates', 1)
    
    async def _update_inventory_level(self, product_id: str, warehouse_id: str, quantity: int):
        """Update inventory level for a product at a warehouse"""
        if product_id not in self.current_inventory:
            self.current_inventory[product_id] = {}
        
        if warehouse_id not in self.current_inventory[product_id]:
            self.current_inventory[product_id][warehouse_id] = {'current_stock': 0}
        
        self.current_inventory[product_id][warehouse_id]['current_stock'] += quantity
        
        # Update metrics
        self.update_metrics('inventory_updates', quantity)
    
    async def _handle_demand_spike(self, disruption: Dict[str, Any]):
        """Handle demand spike disruption"""
        affected_products = disruption.get('affected_entities', [])
        spike_factor = 1 + disruption.get('severity', 0.5)
        
        for product_id in affected_products:
            if product_id in self.demand_history:
                # Increase recent demand values
                recent_demand = self.demand_history[product_id][-7:]
                adjusted_demand = [d * spike_factor for d in recent_demand]
                self.demand_history[product_id][-7:] = adjusted_demand
                
                # Recalculate reorder points
                await self._recalculate_reorder_points(product_id)
        
        self.update_metrics('demand_spikes', spike_factor)
    
    async def _handle_supplier_delay(self, disruption: Dict[str, Any]):
        """Handle supplier delay disruption"""
        affected_products = disruption.get('affected_entities', [])
        delay_factor = 1 + disruption.get('severity', 0.5)
        
        for product_id in affected_products:
            # Increase lead time
            current_lead_time = self.lead_times.get(product_id, 7)
            self.lead_times[product_id] = int(current_lead_time * delay_factor)
            
            # Recalculate reorder points with new lead time
            await self._recalculate_reorder_points(product_id)
        
        self.update_metrics('supplier_delays', delay_factor)
    
    async def _handle_warehouse_outage(self, disruption: Dict[str, Any]):
        """Handle warehouse outage disruption"""
        affected_warehouses = disruption.get('affected_entities', [])
        
        for warehouse_id in affected_warehouses:
            # Mark warehouse as unavailable
            for product_id in self.current_inventory.keys():
                if warehouse_id in self.current_inventory[product_id]:
                    self.current_inventory[product_id][warehouse_id]['is_available'] = False
        
        self.update_metrics('warehouse_outages', len(affected_warehouses))
    
    async def _calculate_emergency_stock_levels(self) -> Dict[str, float]:
        """Calculate emergency stock levels during disruptions"""
        emergency_levels = {}
        
        for product_id in self.current_inventory.keys():
            if product_id in self.demand_history:
                # Calculate emergency stock as 2x normal safety stock
                demand_data = self.demand_history[product_id]
                mean_demand = np.mean(demand_data[-30:]) if len(demand_data) >= 30 else np.mean(demand_data)
                std_demand = np.std(demand_data[-30:]) if len(demand_data) >= 30 else np.std(demand_data)
                lead_time = self.lead_times.get(product_id, 7)
                
                z_score = stats.norm.ppf(0.99)  # 99% service level for emergency
                emergency_safety_stock = z_score * std_demand * np.sqrt(lead_time)
                emergency_level = mean_demand * lead_time + emergency_safety_stock
                
                emergency_levels[product_id] = emergency_level
        
        return emergency_levels
    
    def update_demand_history(self, product_id: str, demand_value: float):
        """Update demand history for a product"""
        if product_id not in self.demand_history:
            self.demand_history[product_id] = []
        
        self.demand_history[product_id].append(demand_value)
        
        # Keep only recent demand data (2 years)
        if len(self.demand_history[product_id]) > 730:
            self.demand_history[product_id] = self.demand_history[product_id][-730:]
    
    def set_product_parameters(self, product_id: str, reorder_point: float = None, 
                              max_stock: float = None, lead_time: int = None,
                              holding_cost: float = None, stockout_cost: float = None):
        """Set parameters for a product"""
        if reorder_point is not None:
            self.reorder_points[product_id] = reorder_point
        if max_stock is not None:
            self.max_stock_levels[product_id] = max_stock
        if lead_time is not None:
            self.lead_times[product_id] = lead_time
        if holding_cost is not None:
            self.holding_costs[product_id] = holding_cost
        if stockout_cost is not None:
            self.stockout_costs[product_id] = stockout_cost
    
    def initialize_inventory(self, product_id: str, warehouse_id: str, initial_stock: int):
        """Initialize inventory for a product at a warehouse"""
        if product_id not in self.current_inventory:
            self.current_inventory[product_id] = {}
        
        self.current_inventory[product_id][warehouse_id] = {
            'current_stock': initial_stock,
            'is_available': True
        }
