#!/usr/bin/env python3
"""
Dashboard Server Manager
Helper script to manage dashboard servers
"""

import subprocess
import sys
import os

def kill_port_processes(ports):
    """Kill processes running on specified ports"""
    for port in ports:
        try:
            # Find processes using the port
            result = subprocess.run(['lsof', '-ti', f':{port}'], 
                                 capture_output=True, text=True)
            if result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                print(f"🔍 Found processes on port {port}: {', '.join(pids)}")
                
                # Kill the processes
                for pid in pids:
                    try:
                        subprocess.run(['kill', '-9', pid], check=True)
                        print(f"✅ Killed process {pid} on port {port}")
                    except subprocess.CalledProcessError:
                        print(f"❌ Failed to kill process {pid}")
            else:
                print(f"✅ No processes found on port {port}")
        except FileNotFoundError:
            print("❌ 'lsof' command not found. Please install it or manually kill processes.")
        except Exception as e:
            print(f"❌ Error checking port {port}: {e}")

def check_port_status(ports):
    """Check status of specified ports"""
    for port in ports:
        try:
            result = subprocess.run(['lsof', '-ti', f':{port}'], 
                                 capture_output=True, text=True)
            if result.stdout.strip():
                pids = result.stdout.strip().split('\n')
                print(f"🔴 Port {port}: IN USE by processes {', '.join(pids)}")
            else:
                print(f"🟢 Port {port}: AVAILABLE")
        except FileNotFoundError:
            print("❌ 'lsof' command not found.")
        except Exception as e:
            print(f"❌ Error checking port {e}")

def main():
    print("🔧 Dashboard Server Manager")
    print("=" * 30)
    
    # Common dashboard ports
    dashboard_ports = [8000, 8080, 8081, 8082, 9000]
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == "kill":
            print("🛑 Killing dashboard server processes...")
            kill_port_processes(dashboard_ports)
            
        elif command == "status":
            print("📊 Checking port status...")
            check_port_status(dashboard_ports)
            
        elif command == "clean":
            print("🧹 Cleaning up all dashboard processes...")
            kill_port_processes(dashboard_ports)
            print("✅ Cleanup complete!")
            
        else:
            print(f"❌ Unknown command: {command}")
            print("Available commands: kill, status, clean")
    else:
        print("📋 Available commands:")
        print("  python dashboard_manager.py status  - Check port status")
        print("  python dashboard_manager.py kill     - Kill processes on dashboard ports")
        print("  python dashboard_manager.py clean   - Clean up all dashboard processes")
        print()
        print("🔍 Checking current status...")
        check_port_status(dashboard_ports)

if __name__ == "__main__":
    main()

