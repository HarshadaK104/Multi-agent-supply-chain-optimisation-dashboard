#!/usr/bin/env python3
"""
Simple Dashboard Launcher
Easy way to start the supply chain dashboard
"""

import os
import sys
import webbrowser
import time
import subprocess
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler

def start_simple_server(port=8000):
    """Start a simple HTTP server for the standalone dashboard"""
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    class Handler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=os.getcwd(), **kwargs)
    
    httpd = HTTPServer(('localhost', port), Handler)
    print(f"🌐 Simple dashboard server started on http://localhost:{port}")
    print(f"📊 Dashboard: http://localhost:{port}/simple_dashboard.html")
    return httpd

def start_full_server(port=8080):
    """Start the full-featured dashboard server"""
    try:
        from simple_dashboard_server import run_dashboard_server
        run_dashboard_server(port)
    except ImportError as e:
        print(f"❌ Error importing dashboard server: {e}")
        print("📝 Make sure all dependencies are installed:")
        print("   pip install dash dash-bootstrap-components plotly pandas numpy matplotlib seaborn scipy scikit-learn pydantic fastapi uvicorn websockets asyncio-mqtt python-dateutil")
        return None
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"❌ Port {port} is already in use!")
            print("🔧 Try one of these solutions:")
            print(f"   1. Kill existing process: lsof -ti:{port} | xargs kill -9")
            print(f"   2. Use a different port: python simple_dashboard_server.py --port {port + 1}")
            print(f"   3. Use the simple dashboard instead (option 1)")
        else:
            print(f"❌ Server error: {e}")
        return None

def main():
    print("🚀 Supply Chain Dashboard Launcher")
    print("=" * 40)
    
    print("\nChoose dashboard mode:")
    print("1. Simple Dashboard (standalone, no Python backend)")
    print("2. Full Dashboard (with Python backend integration)")
    print("3. Open existing dashboard file")
    
    choice = input("\nEnter your choice (1-3): ").strip()
    
    if choice == "1":
        port = 8000
        print(f"\n🚀 Starting simple dashboard server...")
        httpd = start_simple_server(port)
        
        # Open browser
        url = f"http://localhost:{port}/simple_dashboard.html"
        print(f"🌐 Opening browser: {url}")
        webbrowser.open(url)
        
        print("\n✅ Dashboard is running!")
        print("🎮 Use the controls in the dashboard to manage the simulation")
        print("🔄 Press Ctrl+C to stop the server")
        
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\n🛑 Shutting down server...")
            httpd.shutdown()
    
    elif choice == "2":
        port = 8080
        print(f"\n🚀 Starting full-featured dashboard server...")
        print("📊 This includes real-time integration with the supply chain system")
        
        # Open browser after a short delay
        def open_browser():
            time.sleep(2)
            url = f"http://localhost:{port}/simple_dashboard.html"
            print(f"🌐 Opening browser: {url}")
            webbrowser.open(url)
        
        browser_thread = threading.Thread(target=open_browser, daemon=True)
        browser_thread.start()
        
        start_full_server(port)
    
    elif choice == "3":
        file_path = os.path.join(os.path.dirname(__file__), "simple_dashboard.html")
        if os.path.exists(file_path):
            print(f"🌐 Opening dashboard file: {file_path}")
            webbrowser.open(f"file://{os.path.abspath(file_path)}")
            print("✅ Dashboard opened in browser!")
            print("📝 Note: This is standalone mode - no Python backend integration")
        else:
            print("❌ Dashboard file not found!")
    
    else:
        print("❌ Invalid choice. Please run the script again and choose 1, 2, or 3.")

if __name__ == "__main__":
    main()
