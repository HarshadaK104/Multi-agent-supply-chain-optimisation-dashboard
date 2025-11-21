"""
Supply Chain Multi-Agent System
Core data models and base agent framework
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import asyncio
import json
import uuid
import numpy as np
import pandas as pd


class AgentType(Enum):
    SOURCING = "sourcing"
    INVENTORY = "inventory"
    LOGISTICS = "logistics"
    COORDINATOR = "coordinator"


class MessageType(Enum):
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ALERT = "alert"
    DISRUPTION = "disruption"


@dataclass
class Message:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    sender: str = ""
    recipient: str = ""
    message_type: MessageType = MessageType.NOTIFICATION
    content: Dict[str, Any] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)
    priority: int = 1  # 1=low, 2=medium, 3=high, 4=critical


@dataclass
class Product:
    id: str
    name: str
    category: str
    unit_cost: float
    weight: float
    volume: float
    shelf_life_days: int = 30
    demand_pattern: str = "stable"  # stable, seasonal, volatile


@dataclass
class Supplier:
    id: str
    name: str
    location: Tuple[float, float]  # lat, lon
    reliability_score: float  # 0-1
    lead_time_days: int
    capacity_limit: int
    cost_multiplier: float = 1.0
    is_active: bool = True


@dataclass
class Warehouse:
    id: str
    name: str
    location: Tuple[float, float]
    capacity: int
    current_inventory: Dict[str, int] = field(default_factory=dict)
    operating_cost_per_day: float = 1000.0


@dataclass
class Order:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    product_id: str = ""
    quantity: int = 0
    destination: str = ""
    priority: int = 1
    deadline: Optional[datetime] = None
    status: str = "pending"  # pending, processing, shipped, delivered, cancelled


@dataclass
class Disruption:
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    type: str = ""  # supplier_outage, transport_delay, demand_spike, etc.
    severity: float = 0.5  # 0-1
    affected_entities: List[str] = field(default_factory=list)
    start_time: datetime = field(default_factory=datetime.now)
    duration_hours: int = 24
    impact_metrics: Dict[str, float] = field(default_factory=dict)


class BaseAgent(ABC):
    """Base class for all supply chain agents"""
    
    def __init__(self, agent_id: str, agent_type: AgentType):
        self.agent_id = agent_id
        self.agent_type = agent_type
        self.message_queue: List[Message] = []
        self.state: Dict[str, Any] = {}
        self.metrics: Dict[str, List[float]] = {}
        self.is_active = True
        
    @abstractmethod
    async def process_message(self, message: Message) -> Optional[Message]:
        """Process incoming messages and return response if needed"""
        pass
    
    @abstractmethod
    async def make_decision(self, context: Dict[str, Any]) -> Dict[str, Any]:
        """Make decisions based on current context"""
        pass
    
    async def send_message(self, recipient: str, message_type: MessageType, 
                          content: Dict[str, Any], priority: int = 1) -> Message:
        """Send a message to another agent"""
        message = Message(
            sender=self.agent_id,
            recipient=recipient,
            message_type=message_type,
            content=content,
            priority=priority
        )
        return message
    
    def update_metrics(self, metric_name: str, value: float):
        """Update performance metrics"""
        if metric_name not in self.metrics:
            self.metrics[metric_name] = []
        self.metrics[metric_name].append(value)
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get summary of agent performance"""
        summary = {}
        for metric_name, values in self.metrics.items():
            if values:
                summary[metric_name] = {
                    'current': values[-1],
                    'average': np.mean(values),
                    'min': np.min(values),
                    'max': np.max(values),
                    'trend': np.polyfit(range(len(values)), values, 1)[0] if len(values) > 1 else 0
                }
        return summary


class MessageBroker:
    """Central message broker for agent communication"""
    
    def __init__(self):
        self.agents: Dict[str, BaseAgent] = {}
        self.message_history: List[Message] = []
        
    def register_agent(self, agent: BaseAgent):
        """Register an agent with the broker"""
        self.agents[agent.agent_id] = agent
        
    async def route_message(self, message: Message):
        """Route message to appropriate agent"""
        if message.recipient in self.agents:
            agent = self.agents[message.recipient]
            agent.message_queue.append(message)
            self.message_history.append(message)
            
    async def broadcast_message(self, sender: str, message_type: MessageType, 
                              content: Dict[str, Any], exclude_sender: bool = True):
        """Broadcast message to all agents"""
        for agent_id, agent in self.agents.items():
            if exclude_sender and agent_id == sender:
                continue
            message = Message(
                sender=sender,
                recipient=agent_id,
                message_type=message_type,
                content=content
            )
            await self.route_message(message)


class SupplyChainSimulator:
    """Main simulation orchestrator"""
    
    def __init__(self):
        self.broker = MessageBroker()
        self.agents: Dict[str, BaseAgent] = {}
        self.products: Dict[str, Product] = {}
        self.suppliers: Dict[str, Supplier] = {}
        self.warehouses: Dict[str, Warehouse] = {}
        self.orders: List[Order] = []
        self.disruptions: List[Disruption] = []
        self.current_time = datetime.now()
        self.simulation_step = 0
        
    def add_agent(self, agent: BaseAgent):
        """Add an agent to the simulation"""
        self.agents[agent.agent_id] = agent
        self.broker.register_agent(agent)
        
    def add_product(self, product: Product):
        """Add a product to the simulation"""
        self.products[product.id] = product
        
    def add_supplier(self, supplier: Supplier):
        """Add a supplier to the simulation"""
        self.suppliers[supplier.id] = supplier
        
    def add_warehouse(self, warehouse: Warehouse):
        """Add a warehouse to the simulation"""
        self.warehouses[warehouse.id] = warehouse
        
    def add_disruption(self, disruption: Disruption):
        """Add a disruption to the simulation"""
        self.disruptions.append(disruption)
        # Notify all agents about the disruption
        asyncio.create_task(self.broker.broadcast_message(
            "simulator", MessageType.DISRUPTION, 
            {"disruption": disruption.__dict__}
        ))
        
    async def run_simulation_step(self):
        """Run one simulation step"""
        self.simulation_step += 1
        self.current_time += timedelta(hours=1)
        
        # Process messages for all agents
        for agent in self.agents.values():
            while agent.message_queue:
                message = agent.message_queue.pop(0)
                response = await agent.process_message(message)
                if response:
                    await self.broker.route_message(response)
        
        # Update disruption status
        active_disruptions = []
        for disruption in self.disruptions:
            if (self.current_time - disruption.start_time).total_seconds() < disruption.duration_hours * 3600:
                active_disruptions.append(disruption)
        self.disruptions = active_disruptions
        
    def get_system_state(self) -> Dict[str, Any]:
        """Get current system state"""
        return {
            'current_time': self.current_time,
            'simulation_step': self.simulation_step,
            'active_disruptions': len(self.disruptions),
            'total_orders': len(self.orders),
            'agent_count': len(self.agents),
            'warehouse_utilization': {
                warehouse_id: sum(warehouse.current_inventory.values()) / warehouse.capacity
                for warehouse_id, warehouse in self.warehouses.items()
            }
        }
