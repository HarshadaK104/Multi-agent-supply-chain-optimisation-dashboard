#!/usr/bin/env python3
"""
Simple Dashboard Server for Supply Chain Multi-Agent System
Serves a web-based dashboard with real-time updates
"""

import asyncio
import json
import os
import sys
from datetime import datetime
from http.server import HTTPServer, SimpleHTTPRequestHandler
import threading
import time

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from core import SupplyChainSimulator, Product, Supplier, Warehouse
from agents.sourcing_agent import SourcingAgent
from agents.inventory_agent import InventoryAgent
from agents.logistics_agent import LogisticsAgent
from simulation.disruption_simulator import DisruptionSimulator, AdaptationEngine


class DashboardData:
    """Manages dashboard data and updates"""
    
    def __init__(self):
        self.data = {
            'system_status': 'Stopped',
            'simulation_step': 0,
            'active_disruptions': 0,
            'total_orders': 0,
            'active_suppliers': 2,
            'procurement_orders': 0,
            'cost_efficiency': 95,
            'lead_time_avg': 6.5,
            'total_inventory': 500,
            'service_level': 98,
            'stockouts': 0,
            'turnover_rate': 12.5,
            'active_routes': 3,
            'on_time_delivery': 96,
            'avg_delivery_time': 2.3,
            'transport_cost': 1250,
            'logs': []
        }
        self.simulator = None
        self.running = False
        self.step_count = 0
    
    def initialize_system(self):
        """Initialize the supply chain system"""
        print("Initializing supply chain system...")
        
        # Create simulator
        self.simulator = SupplyChainSimulator()
        
        # Create agents
        sourcing_agent = SourcingAgent()
        inventory_agent = InventoryAgent()
        logistics_agent = LogisticsAgent()
        
        # Add agents to simulator
        self.simulator.add_agent(sourcing_agent)
        self.simulator.add_agent(inventory_agent)
        self.simulator.add_agent(logistics_agent)
        
        # Create test entities
        product_a = Product(
            id="product_a",
            name="Electronics Product",
            category="electronics",
            unit_cost=100.0,
            weight=1.0,
            volume=0.5,
            shelf_life_days=365,
            demand_pattern="stable"
        )
        
        product_b = Product(
            id="product_b",
            name="Clothing Item",
            category="clothing",
            unit_cost=25.0,
            weight=0.3,
            volume=0.1,
            shelf_life_days=180,
            demand_pattern="seasonal"
        )
        
        supplier_1 = Supplier(
            id="supplier_1",
            name="Electronics Supplier",
            location=(40.7128, -74.0060),
            reliability_score=0.9,
            lead_time_days=7,
            capacity_limit=1000,
            cost_multiplier=1.0,
            is_active=True
        )
        
        supplier_2 = Supplier(
            id="supplier_2",
            name="Clothing Supplier",
            location=(34.0522, -118.2437),
            reliability_score=0.85,
            lead_time_days=5,
            capacity_limit=2000,
            cost_multiplier=1.1,
            is_active=True
        )
        
        warehouse_1 = Warehouse(
            id="warehouse_1",
            name="East Coast Warehouse",
            location=(40.7589, -73.9851),
            capacity=5000,
            operating_cost_per_day=1000.0
        )
        
        warehouse_2 = Warehouse(
            id="warehouse_2",
            name="West Coast Warehouse",
            location=(37.7749, -122.4194),
            capacity=3000,
            operating_cost_per_day=800.0
        )
        
        # Add entities to simulator
        self.simulator.add_product(product_a)
        self.simulator.add_product(product_b)
        self.simulator.add_supplier(supplier_1)
        self.simulator.add_supplier(supplier_2)
        self.simulator.add_warehouse(warehouse_1)
        self.simulator.add_warehouse(warehouse_2)
        
        # Setup supplier relationships
        sourcing_agent.add_supplier_relationship("supplier_1", {
            'base_cost': 100.0,
            'base_lead_time': 7,
            'cost_multiplier': 1.0,
            'capacity_limit': 1000,
            'is_active': True
        })
        
        sourcing_agent.add_supplier_relationship("supplier_2", {
            'base_cost': 25.0,
            'base_lead_time': 5,
            'cost_multiplier': 1.1,
            'capacity_limit': 2000,
            'is_active': True
        })
        
        # Initialize inventory
        inventory_agent.initialize_inventory("product_a", "warehouse_1", 100)
        inventory_agent.initialize_inventory("product_a", "warehouse_2", 50)
        inventory_agent.initialize_inventory("product_b", "warehouse_1", 200)
        inventory_agent.initialize_inventory("product_b", "warehouse_2", 150)
        
        # Setup product parameters
        inventory_agent.set_product_parameters("product_a", reorder_point=50, max_stock=200)
        inventory_agent.set_product_parameters("product_b", reorder_point=100, max_stock=300)
        
        # Initialize disruption simulator
        self.disruption_simulator = DisruptionSimulator(self.simulator)
        self.adaptation_engine = AdaptationEngine(self.simulator)
        
        self.add_log("info", "System initialized successfully")
        self.add_log("success", "All agents connected and ready")
        
        print("✓ System initialized successfully")
    
    def add_log(self, level, message):
        """Add a log entry"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = {
            'timestamp': timestamp,
            'level': level,
            'message': message
        }
        self.data['logs'].insert(0, log_entry)
        
        # Keep only last 50 log entries
        if len(self.data['logs']) > 50:
            self.data['logs'] = self.data['logs'][:50]
    
    async def run_simulation_step(self):
        """Run one simulation step"""
        if not self.simulator or not self.running:
            return
        
        try:
            # Run simulation step
            await self.simulator.run_simulation_step()
            self.step_count += 1
            
            # Simulate disruptions
            disruptions = await self.disruption_simulator.simulate_disruptions(self.step_count)
            
            # Trigger adaptations for new disruptions
            adaptations_triggered = 0
            for disruption in disruptions:
                adaptation_result = await self.adaptation_engine.trigger_adaptation(disruption)
                if adaptation_result['success']:
                    adaptations_triggered += 1
            
            # Update dashboard data
            system_state = self.simulator.get_system_state()
            self.data['simulation_step'] = self.step_count
            self.data['active_disruptions'] = system_state['active_disruptions']
            self.data['total_orders'] = system_state['total_orders']
            
            # Simulate some realistic variations
            self.data['procurement_orders'] += len(disruptions)
            self.data['total_inventory'] = max(400, self.data['total_inventory'] + 
                                             (1 if adaptations_triggered > 0 else -1))
            self.data['active_routes'] = 2 + (self.step_count % 3)
            
            # Add log entries
            if disruptions:
                self.add_log("warning", f"Disruption detected: {disruptions[0].type}")
            
            if adaptations_triggered > 0:
                self.add_log("success", f"Adaptation triggered successfully")
            
            if self.step_count % 10 == 0:
                self.add_log("info", f"Simulation step {self.step_count} completed")
                
        except Exception as e:
            self.add_log("error", f"Simulation error: {str(e)}")
    
    def start_simulation(self):
        """Start the simulation"""
        self.running = True
        self.data['system_status'] = 'Running'
        self.add_log("success", "Simulation started")
    
    def pause_simulation(self):
        """Pause the simulation"""
        self.running = False
        self.data['system_status'] = 'Paused'
        self.add_log("warning", "Simulation paused")
    
    def reset_simulation(self):
        """Reset the simulation"""
        self.running = False
        self.step_count = 0
        self.data['simulation_step'] = 0
        self.data['system_status'] = 'Stopped'
        self.add_log("info", "Simulation reset")
    
    def get_data(self):
        """Get current dashboard data"""
        return self.data


class DashboardHandler(SimpleHTTPRequestHandler):
    """Custom HTTP handler for the dashboard"""
    
    def __init__(self, *args, dashboard_data=None, **kwargs):
        self.dashboard_data = dashboard_data
        super().__init__(*args, **kwargs)
    
    def do_POST(self):
        """Handle POST requests"""
        if self.path == '/api/start':
            # Start simulation
            self.dashboard_data.start_simulation()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'started'}).encode())
            return
        
        elif self.path == '/api/pause':
            # Pause simulation
            self.dashboard_data.pause_simulation()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'paused'}).encode())
            return
        
        elif self.path == '/api/reset':
            # Reset simulation
            self.dashboard_data.reset_simulation()
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'reset'}).encode())
            return
        
        else:
            # Return 404 for unknown POST endpoints
            self.send_response(404)
            self.end_headers()
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/api/data':
            # Return dashboard data as JSON
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            data = self.dashboard_data.get_data()
            self.wfile.write(json.dumps(data).encode())
            return
        
        else:
            # Serve static files
            super().do_GET()


def create_handler(dashboard_data):
    """Create a handler with dashboard data"""
    def handler(*args, **kwargs):
        return DashboardHandler(*args, dashboard_data=dashboard_data, **kwargs)
    return handler


async def simulation_loop(dashboard_data):
    """Main simulation loop"""
    while True:
        if dashboard_data.running:
            await dashboard_data.run_simulation_step()
        await asyncio.sleep(2)  # Update every 2 seconds


def run_dashboard_server(port=8080):
    """Run the dashboard server"""
    print(f"🚀 Starting Supply Chain Dashboard Server on port {port}")
    
    # Initialize dashboard data
    dashboard_data = DashboardData()
    dashboard_data.initialize_system()
    
    # Create HTTP server with port conflict handling
    handler = create_handler(dashboard_data)
    
    # Try to bind to the port, if it fails, try other ports
    for attempt_port in range(port, port + 10):
        try:
            httpd = HTTPServer(('localhost', attempt_port), handler)
            if attempt_port != port:
                print(f"⚠️  Port {port} was in use, using port {attempt_port} instead")
            print(f"📊 Dashboard available at: http://localhost:{attempt_port}/simple_dashboard.html")
            break
        except OSError as e:
            if e.errno == 48:  # Address already in use
                continue
            else:
                raise e
    else:
        print(f"❌ Could not find an available port starting from {port}")
        return
    
    # Start simulation loop in background
    def run_async_loop():
        asyncio.run(simulation_loop(dashboard_data))
    
    simulation_thread = threading.Thread(target=run_async_loop, daemon=True)
    simulation_thread.start()
    
    print("✅ Dashboard server started successfully!")
    print("🎮 Use the controls in the dashboard to manage the simulation")
    print("🔄 Press Ctrl+C to stop the server")
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Shutting down dashboard server...")
        httpd.shutdown()


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Supply Chain Dashboard Server")
    parser.add_argument("--port", type=int, default=8080, help="Port to run the server on")
    args = parser.parse_args()
    
    run_dashboard_server(args.port)
