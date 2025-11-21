"""
Logistics Agent - Handles transportation, routing optimization, and delivery management
"""

import numpy as np
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
from scipy.spatial.distance import cdist
from scipy.optimize import minimize
import asyncio
import math

from core import BaseAgent, AgentType, MessageType, Message, Warehouse, Order


class LogisticsAgent(BaseAgent):
    """Agent responsible for logistics optimization and transportation management"""
    
    def __init__(self, agent_id: str = "logistics_agent"):
        super().__init__(agent_id, AgentType.LOGISTICS)
        
        # Transportation parameters
        self.vehicle_capacity = 1000  # kg
        self.vehicle_speed = 60  # km/h
        self.fuel_cost_per_km = 0.5
        self.driver_cost_per_hour = 25
        self.vehicle_fixed_cost = 100
        
        # Route optimization parameters
        self.max_route_distance = 500  # km
        self.max_route_time = 8  # hours
        self.time_window_buffer = 0.5  # hours
        
        # Delivery tracking
        self.active_deliveries: Dict[str, Dict[str, Any]] = {}
        self.delivery_history: List[Dict[str, Any]] = []
        self.route_cache: Dict[str, Dict[str, Any]] = {}
        
        # Performance metrics
        self.on_time_delivery_target = 0.95
        self.cost_optimization_weight = 0.7
        self.time_optimization_weight = 0.3
        
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming messages"""
        if message.message_type == MessageType.REQUEST:
            if message.content.get('type') == 'delivery_request':
                return await self._handle_delivery_request(message)
            elif message.content.get('type') == 'route_optimization':
                return await self._handle_route_optimization_request(message)
            elif message.content.get('type') == 'delivery_status':
                return await self._handle_delivery_status_request(message)
        
        elif message.message_type == MessageType.DISRUPTION:
            return await self._handle_disruption(message)
        
        return None
    
    async def make_decision(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Make logistics decisions based on current context"""
        decisions = {}
        
        # Optimize active routes
        route_optimizations = await self._optimize_active_routes()
        decisions['route_optimizations'] = route_optimizations
        
        # Plan new deliveries
        delivery_plans = await self._plan_new_deliveries()
        decisions['delivery_plans'] = delivery_plans
        
        # Calculate logistics metrics
        logistics_metrics = await self._calculate_logistics_metrics()
        decisions['logistics_metrics'] = logistics_metrics
        
        # Update delivery statuses
        delivery_updates = await self._update_delivery_statuses()
        decisions['delivery_updates'] = delivery_updates
        
        return decisions
    
    async def _handle_delivery_request(self, message: Message) -> Message:
        """Handle delivery requests"""
        order_id = message.content.get('order_id')
        origin = message.content.get('origin')
        destination = message.content.get('destination')
        quantity = message.content.get('quantity', 0)
        priority = message.content.get('priority', 1)
        deadline = message.content.get('deadline')
        
        # Plan delivery
        delivery_plan = await self._plan_delivery(origin, destination, quantity, priority, deadline)
        
        return await self.send_message(
            message.sender,
            MessageType.RESPONSE,
            {
                'type': 'delivery_plan',
                'order_id': order_id,
                'delivery_plan': delivery_plan
            }
        )
    
    async def _handle_route_optimization_request(self, message: Message) -> Message:
        """Handle route optimization requests"""
        locations = message.content.get('locations', [])
        constraints = message.content.get('constraints', {})
        
        optimized_route = await self._optimize_route(locations, constraints)
        
        return await self.send_message(
            message.sender,
            MessageType.RESPONSE,
            {
                'type': 'optimized_route',
                'route': optimized_route
            }
        )
    
    async def _handle_delivery_status_request(self, message: Message) -> Message:
        """Handle delivery status requests"""
        order_id = message.content.get('order_id')
        
        delivery_status = await self._get_delivery_status(order_id)
        
        return await self.send_message(
            message.sender,
            MessageType.RESPONSE,
            {
                'type': 'delivery_status',
                'order_id': order_id,
                'status': delivery_status
            }
        )
    
    async def _handle_disruption(self, message: Message) -> Message:
        """Handle logistics disruptions"""
        disruption = message.content.get('disruption', {})
        disruption_type = disruption.get('type', '')
        
        if disruption_type == 'transport_delay':
            await self._handle_transport_delay(disruption)
        elif disruption_type == 'route_blockage':
            await self._handle_route_blockage(disruption)
        elif disruption_type == 'vehicle_breakdown':
            await self._handle_vehicle_breakdown(disruption)
        elif disruption_type == 'weather_delay':
            await self._handle_weather_delay(disruption)
        
        # Notify other agents about logistics strategy changes
        return await self.send_message(
            "broadcast",
            MessageType.NOTIFICATION,
            {
                'type': 'logistics_strategy_update',
                'disruption_impact': disruption.get('severity', 0.5),
                'alternative_routes': await self._identify_alternative_routes(),
                'delivery_delays': await self._calculate_delivery_delays()
            }
        )
    
    async def _plan_delivery(self, origin: Tuple[float, float], destination: Tuple[float, float], 
                           quantity: int, priority: int, deadline: Optional[datetime]) -> Dict[str, Any]:
        """Plan a delivery from origin to destination"""
        # Calculate distance and estimated time
        distance = self._calculate_distance(origin, destination)
        estimated_time = distance / self.vehicle_speed
        
        # Calculate costs
        fuel_cost = distance * self.fuel_cost_per_km
        driver_cost = estimated_time * self.driver_cost_per_hour
        total_cost = self.vehicle_fixed_cost + fuel_cost + driver_cost
        
        # Adjust for priority
        priority_multiplier = {1: 1.0, 2: 1.2, 3: 1.5, 4: 2.0}.get(priority, 1.0)
        adjusted_cost = total_cost * priority_multiplier
        
        # Check if delivery can meet deadline
        can_meet_deadline = True
        if deadline:
            current_time = datetime.now()
            required_departure = deadline - timedelta(hours=estimated_time + self.time_window_buffer)
            can_meet_deadline = current_time <= required_departure
        
        # Generate delivery ID
        delivery_id = f"delivery_{len(self.active_deliveries) + 1}"
        
        # Create delivery plan
        delivery_plan = {
            'delivery_id': delivery_id,
            'origin': origin,
            'destination': destination,
            'quantity': quantity,
            'distance': distance,
            'estimated_time': estimated_time,
            'estimated_cost': adjusted_cost,
            'priority': priority,
            'deadline': deadline,
            'can_meet_deadline': can_meet_deadline,
            'status': 'planned',
            'planned_departure': datetime.now(),
            'estimated_arrival': datetime.now() + timedelta(hours=estimated_time)
        }
        
        # Add to active deliveries
        self.active_deliveries[delivery_id] = delivery_plan
        
        return delivery_plan
    
    async def _optimize_route(self, locations: List[Tuple[float, float]], 
                            constraints: Dict[str, Any]) -> Dict[str, Any]:
        """Optimize route through multiple locations"""
        if len(locations) < 2:
            return {'route': locations, 'total_distance': 0, 'total_time': 0, 'total_cost': 0}
        
        # Check cache first
        cache_key = str(sorted(locations))
        if cache_key in self.route_cache:
            return self.route_cache[cache_key]
        
        # Use nearest neighbor heuristic for initial solution
        route = await self._nearest_neighbor_route(locations)
        
        # Apply 2-opt improvement
        improved_route = await self._two_opt_improvement(route)
        
        # Calculate route metrics
        total_distance = self._calculate_route_distance(improved_route)
        total_time = total_distance / self.vehicle_speed
        total_cost = self._calculate_route_cost(improved_route)
        
        optimized_route = {
            'route': improved_route,
            'total_distance': total_distance,
            'total_time': total_time,
            'total_cost': total_cost,
            'optimization_method': 'nearest_neighbor_2opt'
        }
        
        # Cache the result
        self.route_cache[cache_key] = optimized_route
        
        return optimized_route
    
    async def _nearest_neighbor_route(self, locations: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Generate route using nearest neighbor heuristic"""
        if not locations:
            return []
        
        route = [locations[0]]  # Start at first location
        remaining = locations[1:]
        
        while remaining:
            current = route[-1]
            nearest_idx = min(range(len(remaining)), 
                            key=lambda i: self._calculate_distance(current, remaining[i]))
            route.append(remaining.pop(nearest_idx))
        
        return route
    
    async def _two_opt_improvement(self, route: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        """Apply 2-opt improvement to route"""
        if len(route) < 4:
            return route
        
        improved_route = route.copy()
        improved = True
        
        while improved:
            improved = False
            best_distance = self._calculate_route_distance(improved_route)
            
            for i in range(1, len(improved_route) - 2):
                for j in range(i + 1, len(improved_route)):
                    if j - i == 1:
                        continue
                    
                    # Create new route by reversing segment i to j
                    new_route = improved_route[:i] + improved_route[i:j+1][::-1] + improved_route[j+1:]
                    new_distance = self._calculate_route_distance(new_route)
                    
                    if new_distance < best_distance:
                        improved_route = new_route
                        best_distance = new_distance
                        improved = True
                        break
                if improved:
                    break
        
        return improved_route
    
    def _calculate_distance(self, point1: Tuple[float, float], point2: Tuple[float, float]) -> float:
        """Calculate Euclidean distance between two points"""
        return math.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    def _calculate_route_distance(self, route: List[Tuple[float, float]]) -> float:
        """Calculate total distance of a route"""
        if len(route) < 2:
            return 0
        
        total_distance = 0
        for i in range(len(route) - 1):
            total_distance += self._calculate_distance(route[i], route[i + 1])
        
        return total_distance
    
    def _calculate_route_cost(self, route: List[Tuple[float, float]]) -> float:
        """Calculate total cost of a route"""
        distance = self._calculate_route_distance(route)
        time = distance / self.vehicle_speed
        
        fuel_cost = distance * self.fuel_cost_per_km
        driver_cost = time * self.driver_cost_per_hour
        fixed_cost = self.vehicle_fixed_cost
        
        return fixed_cost + fuel_cost + driver_cost
    
    async def _optimize_active_routes(self) -> Dict[str, Any]:
        """Optimize all active delivery routes"""
        optimizations = {}
        
        for delivery_id, delivery in self.active_deliveries.items():
            if delivery['status'] == 'in_transit':
                # Re-optimize route considering current position
                current_location = delivery.get('current_location', delivery['origin'])
                remaining_destinations = [delivery['destination']]
                
                if len(remaining_destinations) > 1:
                    optimized_route = await self._optimize_route(remaining_destinations, {})
                    
                    # Update delivery plan
                    delivery['optimized_route'] = optimized_route
                    delivery['updated_estimated_time'] = optimized_route['total_time']
                    delivery['updated_estimated_cost'] = optimized_route['total_cost']
                    
                    optimizations[delivery_id] = {
                        'optimization_applied': True,
                        'time_saved': delivery['estimated_time'] - optimized_route['total_time'],
                        'cost_saved': delivery['estimated_cost'] - optimized_route['total_cost']
                    }
        
        return optimizations
    
    async def _plan_new_deliveries(self) -> Dict[str, Any]:
        """Plan new deliveries based on pending orders"""
        # This would typically receive orders from other agents
        # For simulation, we'll create some example deliveries
        
        delivery_plans = {}
        
        # Example: Plan delivery for high-priority orders
        if len(self.active_deliveries) < 5:  # Limit concurrent deliveries
            # Create a sample delivery
            origin = (40.7128, -74.0060)  # NYC
            destination = (34.0522, -118.2437)  # LA
            quantity = 100
            priority = 2
            
            delivery_plan = await self._plan_delivery(origin, destination, quantity, priority, None)
            delivery_plans[delivery_plan['delivery_id']] = delivery_plan
        
        return delivery_plans
    
    async def _calculate_logistics_metrics(self) -> Dict[str, Any]:
        """Calculate key logistics performance metrics"""
        metrics = {}
        
        # Delivery performance
        total_deliveries = len(self.delivery_history) + len(self.active_deliveries)
        on_time_deliveries = sum(1 for delivery in self.delivery_history 
                               if delivery.get('on_time', False))
        
        on_time_rate = on_time_deliveries / total_deliveries if total_deliveries > 0 else 1
        
        # Cost metrics
        total_cost = sum(delivery.get('actual_cost', delivery.get('estimated_cost', 0)) 
                        for delivery in self.delivery_history)
        avg_cost_per_delivery = total_cost / len(self.delivery_history) if self.delivery_history else 0
        
        # Distance metrics
        total_distance = sum(delivery.get('actual_distance', delivery.get('distance', 0)) 
                           for delivery in self.delivery_history)
        avg_distance_per_delivery = total_distance / len(self.delivery_history) if self.delivery_history else 0
        
        # Active delivery metrics
        active_deliveries_count = len(self.active_deliveries)
        delayed_deliveries = sum(1 for delivery in self.active_deliveries.values() 
                               if delivery.get('is_delayed', False))
        
        metrics = {
            'on_time_delivery_rate': on_time_rate,
            'total_deliveries': total_deliveries,
            'active_deliveries': active_deliveries_count,
            'delayed_deliveries': delayed_deliveries,
            'avg_cost_per_delivery': avg_cost_per_delivery,
            'avg_distance_per_delivery': avg_distance_per_delivery,
            'total_cost': total_cost,
            'total_distance': total_distance,
            'service_level': on_time_rate
        }
        
        return metrics
    
    async def _update_delivery_statuses(self) -> Dict[str, Any]:
        """Update status of active deliveries"""
        updates = {}
        current_time = datetime.now()
        
        for delivery_id, delivery in self.active_deliveries.items():
            if delivery['status'] == 'planned':
                # Check if delivery should start
                if current_time >= delivery['planned_departure']:
                    delivery['status'] = 'in_transit'
                    delivery['actual_departure'] = current_time
                    updates[delivery_id] = {'status_change': 'started_transit'}
            
            elif delivery['status'] == 'in_transit':
                # Simulate progress
                elapsed_time = (current_time - delivery['actual_departure']).total_seconds() / 3600
                progress = min(1.0, elapsed_time / delivery['estimated_time'])
                
                delivery['progress'] = progress
                
                # Check if delivery is complete
                if progress >= 1.0:
                    delivery['status'] = 'delivered'
                    delivery['actual_arrival'] = current_time
                    delivery['on_time'] = current_time <= delivery['estimated_arrival']
                    
                    # Move to history
                    self.delivery_history.append(delivery.copy())
                    del self.active_deliveries[delivery_id]
                    
                    updates[delivery_id] = {
                        'status_change': 'delivered',
                        'on_time': delivery['on_time']
                    }
        
        return updates
    
    async def _get_delivery_status(self, order_id: str) -> Dict[str, Any]:
        """Get status of a specific delivery"""
        # Find delivery by order_id
        for delivery_id, delivery in self.active_deliveries.items():
            if delivery.get('order_id') == order_id:
                return {
                    'order_id': order_id,
                    'delivery_id': delivery_id,
                    'status': delivery['status'],
                    'progress': delivery.get('progress', 0),
                    'estimated_arrival': delivery['estimated_arrival'],
                    'current_location': delivery.get('current_location', delivery['origin'])
                }
        
        # Check delivery history
        for delivery in self.delivery_history:
            if delivery.get('order_id') == order_id:
                return {
                    'order_id': order_id,
                    'status': 'delivered',
                    'actual_arrival': delivery.get('actual_arrival'),
                    'on_time': delivery.get('on_time', False)
                }
        
        return {
            'order_id': order_id,
            'status': 'not_found'
        }
    
    async def _handle_transport_delay(self, disruption: Dict[str, Any]):
        """Handle transport delay disruption"""
        affected_deliveries = disruption.get('affected_entities', [])
        delay_factor = 1 + disruption.get('severity', 0.5)
        
        for delivery_id in affected_deliveries:
            if delivery_id in self.active_deliveries:
                delivery = self.active_deliveries[delivery_id]
                delivery['estimated_time'] *= delay_factor
                delivery['estimated_arrival'] += timedelta(hours=delivery['estimated_time'] * (delay_factor - 1))
                delivery['is_delayed'] = True
        
        self.update_metrics('transport_delays', delay_factor)
    
    async def _handle_route_blockage(self, disruption: Dict[str, Any]):
        """Handle route blockage disruption"""
        affected_routes = disruption.get('affected_entities', [])
        
        for route_id in affected_routes:
            # Find deliveries using this route
            for delivery_id, delivery in self.active_deliveries.items():
                if delivery.get('route_id') == route_id:
                    # Re-route delivery
                    new_route = await self._find_alternative_route(delivery['origin'], delivery['destination'])
                    delivery['alternative_route'] = new_route
                    delivery['is_rerouted'] = True
        
        self.update_metrics('route_blockages', len(affected_routes))
    
    async def _handle_vehicle_breakdown(self, disruption: Dict[str, Any]):
        """Handle vehicle breakdown disruption"""
        affected_vehicles = disruption.get('affected_entities', [])
        
        for vehicle_id in affected_vehicles:
            # Find deliveries using this vehicle
            for delivery_id, delivery in self.active_deliveries.items():
                if delivery.get('vehicle_id') == vehicle_id:
                    delivery['status'] = 'delayed'
                    delivery['is_delayed'] = True
                    delivery['delay_reason'] = 'vehicle_breakdown'
        
        self.update_metrics('vehicle_breakdowns', len(affected_vehicles))
    
    async def _handle_weather_delay(self, disruption: Dict[str, Any]):
        """Handle weather delay disruption"""
        affected_area = disruption.get('affected_entities', [])
        delay_factor = 1 + disruption.get('severity', 0.3)
        
        for delivery_id, delivery in self.active_deliveries.items():
            # Check if delivery passes through affected area
            if self._route_passes_through_area(delivery, affected_area):
                delivery['estimated_time'] *= delay_factor
                delivery['estimated_arrival'] += timedelta(hours=delivery['estimated_time'] * (delay_factor - 1))
                delivery['is_delayed'] = True
                delivery['delay_reason'] = 'weather'
        
        self.update_metrics('weather_delays', delay_factor)
    
    async def _identify_alternative_routes(self) -> Dict[str, List[Tuple[float, float]]]:
        """Identify alternative routes for affected deliveries"""
        alternative_routes = {}
        
        for delivery_id, delivery in self.active_deliveries.items():
            if delivery.get('is_delayed', False):
                alt_route = await self._find_alternative_route(delivery['origin'], delivery['destination'])
                alternative_routes[delivery_id] = alt_route
        
        return alternative_routes
    
    async def _find_alternative_route(self, origin: Tuple[float, float], 
                                    destination: Tuple[float, float]) -> List[Tuple[float, float]]:
        """Find alternative route between origin and destination"""
        # Simple alternative route by adding intermediate waypoint
        mid_lat = (origin[0] + destination[0]) / 2
        mid_lon = (origin[1] + destination[1]) / 2
        
        # Add some offset to create alternative path
        offset_lat = mid_lat + np.random.uniform(-0.5, 0.5)
        offset_lon = mid_lon + np.random.uniform(-0.5, 0.5)
        
        waypoint = (offset_lat, offset_lon)
        
        return [origin, waypoint, destination]
    
    async def _calculate_delivery_delays(self) -> Dict[str, float]:
        """Calculate expected delays for active deliveries"""
        delays = {}
        
        for delivery_id, delivery in self.active_deliveries.items():
            if delivery.get('is_delayed', False):
                original_time = delivery.get('original_estimated_time', delivery['estimated_time'])
                current_time = delivery['estimated_time']
                delay_hours = current_time - original_time
                delays[delivery_id] = delay_hours
        
        return delays
    
    def _route_passes_through_area(self, delivery: Dict[str, Any], affected_area: List[str]) -> bool:
        """Check if delivery route passes through affected area"""
        # Simplified check - in real implementation, would check actual route
        origin = delivery['origin']
        destination = delivery['destination']
        
        # Check if origin or destination is in affected area
        for area in affected_area:
            if self._point_in_area(origin, area) or self._point_in_area(destination, area):
                return True
        
        return False
    
    def _point_in_area(self, point: Tuple[float, float], area: str) -> bool:
        """Check if point is in specified area (simplified)"""
        # Simplified area checking - in real implementation, would use proper geographic boundaries
        area_bounds = {
            'northeast': (35, 50, -80, -65),
            'southeast': (25, 35, -85, -75),
            'midwest': (35, 50, -105, -80),
            'west': (30, 50, -125, -105)
        }
        
        if area in area_bounds:
            lat_min, lat_max, lon_min, lon_max = area_bounds[area]
            return lat_min <= point[0] <= lat_max and lon_min <= point[1] <= lon_max
        
        return False
