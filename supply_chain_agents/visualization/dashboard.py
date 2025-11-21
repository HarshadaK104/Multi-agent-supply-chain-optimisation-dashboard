"""
Supply Chain Multi-Agent Dashboard
Real-time visualization of agent decisions and system performance
"""

import dash
from dash import dcc, html, Input, Output, callback_context
import plotly.graph_objs as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import asyncio
import json
from typing import Dict, List, Any

import dash_bootstrap_components as dbc
from dash_bootstrap_components.themes import BOOTSTRAP

from core import SupplyChainSimulator
from simulation.disruption_simulator import DisruptionSimulator, AdaptationEngine


class SupplyChainDashboard:
    """Interactive dashboard for supply chain multi-agent system"""
    
    def __init__(self, simulator: SupplyChainSimulator):
        self.simulator = simulator
        self.app = dash.Dash(__name__, external_stylesheets=[BOOTSTRAP])
        self.setup_layout()
        self.setup_callbacks()
        
        # Data storage for visualization
        self.metrics_history = {
            'simulation_steps': [],
            'inventory_levels': {},
            'delivery_performance': [],
            'supplier_performance': {},
            'disruption_events': [],
            'cost_metrics': [],
            'agent_decisions': []
        }
        
    def setup_layout(self):
        """Setup the dashboard layout"""
        self.app.layout = dbc.Container([
            dbc.Row([
                dbc.Col([
                    html.H1("Supply Chain Multi-Agent System", className="text-center mb-4"),
                    html.Hr()
                ])
            ]),
            
            # Control Panel
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Simulation Controls"),
                        dbc.CardBody([
                            dbc.Row([
                                dbc.Col([
                                    dbc.Button("Start Simulation", id="start-btn", color="success", className="me-2"),
                                    dbc.Button("Pause Simulation", id="pause-btn", color="warning", className="me-2"),
                                    dbc.Button("Stop Simulation", id="stop-btn", color="danger", className="me-2"),
                                ], width=8),
                                dbc.Col([
                                    html.Label("Speed:"),
                                    dcc.Slider(
                                        id="speed-slider",
                                        min=1, max=10, step=1, value=5,
                                        marks={i: str(i) for i in range(1, 11)}
                                    )
                                ], width=4)
                            ]),
                            dbc.Row([
                                dbc.Col([
                                    html.Label("Current Step:"),
                                    html.Div(id="current-step", className="h5")
                                ], width=6),
                                dbc.Col([
                                    html.Label("Active Disruptions:"),
                                    html.Div(id="active-disruptions", className="h5")
                                ], width=6)
                            ], className="mt-3")
                        ])
                    ])
                ], width=12)
            ], className="mb-4"),
            
            # Key Metrics Row
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("System Performance", className="card-title"),
                            html.Div(id="system-performance")
                        ])
                    ])
                ], width=3),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("Agent Activity", className="card-title"),
                            html.Div(id="agent-activity")
                        ])
                    ])
                ], width=3),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("Disruption Status", className="card-title"),
                            html.Div(id="disruption-status")
                        ])
                    ])
                ], width=3),
                dbc.Col([
                    dbc.Card([
                        dbc.CardBody([
                            html.H4("Cost Efficiency", className="card-title"),
                            html.Div(id="cost-efficiency")
                        ])
                    ])
                ], width=3)
            ], className="mb-4"),
            
            # Charts Row 1
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Inventory Levels Over Time"),
                        dbc.CardBody([
                            dcc.Graph(id="inventory-chart")
                        ])
                    ])
                ], width=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Delivery Performance"),
                        dbc.CardBody([
                            dcc.Graph(id="delivery-chart")
                        ])
                    ])
                ], width=6)
            ], className="mb-4"),
            
            # Charts Row 2
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Supplier Performance"),
                        dbc.CardBody([
                            dcc.Graph(id="supplier-chart")
                        ])
                    ])
                ], width=6),
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Disruption Events"),
                        dbc.CardBody([
                            dcc.Graph(id="disruption-chart")
                        ])
                    ])
                ], width=6)
            ], className="mb-4"),
            
            # Agent Decision Log
            dbc.Row([
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader("Agent Decision Log"),
                        dbc.CardBody([
                            html.Div(id="decision-log", style={'height': '300px', 'overflow-y': 'scroll'})
                        ])
                    ])
                ], width=12)
            ], className="mb-4"),
            
            # Real-time Updates
            dcc.Interval(
                id='interval-component',
                interval=2000,  # Update every 2 seconds
                n_intervals=0
            )
        ], fluid=True)
    
    def setup_callbacks(self):
        """Setup dashboard callbacks"""
        
        @self.app.callback(
            [Output('current-step', 'children'),
             Output('active-disruptions', 'children'),
             Output('system-performance', 'children'),
             Output('agent-activity', 'children'),
             Output('disruption-status', 'children'),
             Output('cost-efficiency', 'children')],
            [Input('interval-component', 'n_intervals')]
        )
        def update_metrics(n):
            system_state = self.simulator.get_system_state()
            
            current_step = f"Step {system_state['simulation_step']}"
            active_disruptions = f"{system_state['active_disruptions']} Active"
            
            # System Performance
            service_level = 0.95  # Placeholder
            system_perf = f"Service Level: {service_level:.1%}"
            
            # Agent Activity
            agent_count = system_state['agent_count']
            agent_activity = f"{agent_count} Agents Active"
            
            # Disruption Status
            disruption_status = "Normal" if system_state['active_disruptions'] == 0 else "Disrupted"
            
            # Cost Efficiency
            cost_efficiency = "85.2%"  # Placeholder
            
            return current_step, active_disruptions, system_perf, agent_activity, disruption_status, cost_efficiency
        
        @self.app.callback(
            Output('inventory-chart', 'figure'),
            [Input('interval-component', 'n_intervals')]
        )
        def update_inventory_chart(n):
            # Generate sample inventory data
            steps = list(range(max(1, n-20), n+1))
            products = ['Product A', 'Product B', 'Product C']
            
            fig = go.Figure()
            
            for product in products:
                # Generate realistic inventory levels with some noise
                base_level = 100 + np.random.normal(0, 10)
                trend = np.random.normal(0, 0.5)
                levels = [max(0, base_level + trend * (step - steps[0]) + np.random.normal(0, 5)) 
                         for step in steps]
                
                fig.add_trace(go.Scatter(
                    x=steps,
                    y=levels,
                    mode='lines+markers',
                    name=product,
                    line=dict(width=2)
                ))
            
            fig.update_layout(
                title="Inventory Levels Over Time",
                xaxis_title="Simulation Step",
                yaxis_title="Inventory Level",
                hovermode='x unified'
            )
            
            return fig
        
        @self.app.callback(
            Output('delivery-chart', 'figure'),
            [Input('interval-component', 'n_intervals')]
        )
        def update_delivery_chart(n):
            # Generate sample delivery performance data
            steps = list(range(max(1, n-20), n+1))
            
            # On-time delivery rate
            on_time_rate = [0.95 + np.random.normal(0, 0.02) for _ in steps]
            on_time_rate = [max(0, min(1, rate)) for rate in on_time_rate]
            
            # Average delivery time
            avg_time = [2.5 + np.random.normal(0, 0.3) for _ in steps]
            avg_time = [max(0, time) for time in avg_time]
            
            fig = go.Figure()
            
            fig.add_trace(go.Scatter(
                x=steps,
                y=on_time_rate,
                mode='lines+markers',
                name='On-Time Rate',
                yaxis='y',
                line=dict(color='green', width=2)
            ))
            
            fig.add_trace(go.Scatter(
                x=steps,
                y=avg_time,
                mode='lines+markers',
                name='Avg Delivery Time (days)',
                yaxis='y2',
                line=dict(color='blue', width=2)
            ))
            
            fig.update_layout(
                title="Delivery Performance",
                xaxis_title="Simulation Step",
                yaxis=dict(title="On-Time Rate", side="left"),
                yaxis2=dict(title="Average Delivery Time (days)", side="right", overlaying="y"),
                hovermode='x unified'
            )
            
            return fig
        
        @self.app.callback(
            Output('supplier-chart', 'figure'),
            [Input('interval-component', 'n_intervals')]
        )
        def update_supplier_chart(n):
            # Generate sample supplier performance data
            suppliers = ['Supplier A', 'Supplier B', 'Supplier C', 'Supplier D']
            
            # Reliability scores
            reliability = [0.85 + np.random.normal(0, 0.1) for _ in suppliers]
            reliability = [max(0, min(1, score)) for score in reliability]
            
            # Quality scores
            quality = [0.90 + np.random.normal(0, 0.05) for _ in suppliers]
            quality = [max(0, min(1, score)) for score in quality]
            
            fig = go.Figure()
            
            fig.add_trace(go.Bar(
                x=suppliers,
                y=reliability,
                name='Reliability',
                marker_color='lightblue'
            ))
            
            fig.add_trace(go.Bar(
                x=suppliers,
                y=quality,
                name='Quality',
                marker_color='lightgreen'
            ))
            
            fig.update_layout(
                title="Supplier Performance",
                xaxis_title="Suppliers",
                yaxis_title="Score",
                barmode='group',
                hovermode='x unified'
            )
            
            return fig
        
        @self.app.callback(
            Output('disruption-chart', 'figure'),
            [Input('interval-component', 'n_intervals')]
        )
        def update_disruption_chart(n):
            # Generate sample disruption data
            disruption_types = ['Supplier Outage', 'Transport Delay', 'Demand Spike', 'Weather Delay']
            counts = [np.random.poisson(2) for _ in disruption_types]
            
            fig = go.Figure(data=[
                go.Bar(x=disruption_types, y=counts, marker_color='red')
            ])
            
            fig.update_layout(
                title="Disruption Events (Last 24h)",
                xaxis_title="Disruption Type",
                yaxis_title="Count",
                hovermode='x unified'
            )
            
            return fig
        
        @self.app.callback(
            Output('decision-log', 'children'),
            [Input('interval-component', 'n_intervals')]
        )
        def update_decision_log(n):
            # Generate sample decision log entries
            decisions = []
            
            for i in range(5):
                agent = np.random.choice(['Sourcing Agent', 'Inventory Agent', 'Logistics Agent'])
                action = np.random.choice(['Procurement Order', 'Inventory Reorder', 'Route Optimization', 'Supplier Selection'])
                timestamp = datetime.now() - timedelta(minutes=np.random.randint(0, 60))
                
                decision_entry = dbc.Row([
                    dbc.Col([
                        html.Small(timestamp.strftime("%H:%M:%S"), className="text-muted")
                    ], width=2),
                    dbc.Col([
                        html.Strong(agent)
                    ], width=3),
                    dbc.Col([
                        action
                    ], width=4),
                    dbc.Col([
                        dbc.Badge("Success", color="success", size="sm")
                    ], width=3)
                ], className="mb-2")
                
                decisions.append(decision_entry)
            
            return decisions
    
    def run(self, debug=True, port=8050):
        """Run the dashboard"""
        self.app.run_server(debug=debug, port=port)


class RealTimeMonitor:
    """Real-time monitoring of agent decisions and system performance"""
    
    def __init__(self, simulator: SupplyChainSimulator):
        self.simulator = simulator
        self.monitoring_data = {
            'agent_decisions': [],
            'system_metrics': [],
            'disruption_events': [],
            'performance_trends': {}
        }
        
    async def start_monitoring(self):
        """Start real-time monitoring"""
        while True:
            await self._collect_metrics()
            await asyncio.sleep(1)  # Collect metrics every second
    
    async def _collect_metrics(self):
        """Collect current system metrics"""
        current_time = datetime.now()
        
        # Collect agent performance metrics
        agent_metrics = {}
        for agent_id, agent in self.simulator.agents.items():
            performance = agent.get_performance_summary()
            agent_metrics[agent_id] = performance
        
        # Collect system state
        system_state = self.simulator.get_system_state()
        
        # Store metrics
        self.monitoring_data['system_metrics'].append({
            'timestamp': current_time,
            'system_state': system_state,
            'agent_metrics': agent_metrics
        })
        
        # Keep only recent data (last 1000 entries)
        if len(self.monitoring_data['system_metrics']) > 1000:
            self.monitoring_data['system_metrics'] = self.monitoring_data['system_metrics'][-1000:]
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary for dashboard"""
        if not self.monitoring_data['system_metrics']:
            return {}
        
        latest_metrics = self.monitoring_data['system_metrics'][-1]
        
        summary = {
            'current_time': latest_metrics['timestamp'],
            'simulation_step': latest_metrics['system_state']['simulation_step'],
            'active_disruptions': latest_metrics['system_state']['active_disruptions'],
            'agent_count': latest_metrics['system_state']['agent_count'],
            'warehouse_utilization': latest_metrics['system_state']['warehouse_utilization']
        }
        
        return summary
    
    def get_agent_performance_trends(self) -> Dict[str, List[float]]:
        """Get agent performance trends"""
        trends = {}
        
        for agent_id in self.simulator.agents.keys():
            trends[agent_id] = []
            
            for metrics in self.monitoring_data['system_metrics']:
                if agent_id in metrics['agent_metrics']:
                    agent_perf = metrics['agent_metrics'][agent_id]
                    # Calculate overall performance score
                    if agent_perf:
                        overall_score = np.mean([metric['current'] for metric in agent_perf.values()])
                        trends[agent_id].append(overall_score)
        
        return trends
    
    def export_data(self, filename: str):
        """Export monitoring data to file"""
        with open(filename, 'w') as f:
            json.dump(self.monitoring_data, f, indent=2, default=str)


class AlertSystem:
    """Alert system for critical events and performance issues"""
    
    def __init__(self, simulator: SupplyChainSimulator):
        self.simulator = simulator
        self.alerts = []
        self.alert_thresholds = {
            'service_level': 0.90,
            'inventory_turnover': 6.0,
            'delivery_delay': 2.0,
            'supplier_reliability': 0.80,
            'cost_increase': 0.20
        }
        
    def check_alerts(self) -> List[Dict[str, Any]]:
        """Check for alert conditions"""
        new_alerts = []
        
        # Check system state
        system_state = self.simulator.get_system_state()
        
        # Check for high disruption count
        if system_state['active_disruptions'] > 3:
            new_alerts.append({
                'type': 'critical',
                'message': f"High number of active disruptions: {system_state['active_disruptions']}",
                'timestamp': datetime.now(),
                'category': 'disruption'
            })
        
        # Check warehouse utilization
        for warehouse_id, utilization in system_state['warehouse_utilization'].items():
            if utilization > 0.95:
                new_alerts.append({
                    'type': 'warning',
                    'message': f"High warehouse utilization: {warehouse_id} at {utilization:.1%}",
                    'timestamp': datetime.now(),
                    'category': 'capacity'
                })
        
        # Store alerts
        self.alerts.extend(new_alerts)
        
        # Keep only recent alerts (last 100)
        if len(self.alerts) > 100:
            self.alerts = self.alerts[-100:]
        
        return new_alerts
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get currently active alerts"""
        # Return alerts from last hour
        cutoff_time = datetime.now() - timedelta(hours=1)
        return [alert for alert in self.alerts if alert['timestamp'] > cutoff_time]
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """Get alert summary statistics"""
        if not self.alerts:
            return {'total_alerts': 0}
        
        alert_types = {}
        alert_categories = {}
        
        for alert in self.alerts:
            alert_type = alert['type']
            alert_category = alert['category']
            
            alert_types[alert_type] = alert_types.get(alert_type, 0) + 1
            alert_categories[alert_category] = alert_categories.get(alert_category, 0) + 1
        
        return {
            'total_alerts': len(self.alerts),
            'alert_types': alert_types,
            'alert_categories': alert_categories,
            'recent_alerts': len(self.get_active_alerts())
        }
