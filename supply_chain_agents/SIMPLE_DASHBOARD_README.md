# Simple Supply Chain Dashboard

A clean, modern web-based dashboard for monitoring and controlling the Supply Chain Multi-Agent System.

## 🚀 Quick Start

### Option 1: Standalone Dashboard (No Server Required)
Simply open the HTML file in your browser:
```bash
open simple_dashboard.html
# or
python -m http.server 8000
# Then visit http://localhost:8000/simple_dashboard.html
```

### Option 2: Full-Featured Dashboard with Python Backend
Run the Python server for real-time integration with the supply chain system:
```bash
python simple_dashboard_server.py
# Then visit http://localhost:8080/simple_dashboard.html
```

## 📊 Features

### **Real-Time Monitoring**
- **System Status**: Live simulation state tracking
- **Agent Performance**: Individual agent metrics and KPIs
- **Disruption Tracking**: Real-time disruption monitoring
- **Inventory Levels**: Current stock levels across warehouses
- **Logistics Metrics**: Delivery performance and route optimization

### **Interactive Controls**
- ▶️ **Start Simulation**: Begin the supply chain simulation
- ⏸️ **Pause**: Pause the running simulation
- 🔄 **Reset**: Reset simulation to initial state
- 🎯 **Run Demo**: Quick demo with predefined scenario

### **Visual Design**
- **Modern UI**: Clean, responsive design with gradient backgrounds
- **Card-Based Layout**: Organized information in easy-to-read cards
- **Color-Coded Status**: Visual indicators for system health
- **Real-Time Logs**: Live system activity feed
- **Mobile Responsive**: Works on desktop, tablet, and mobile

## 🎮 How to Use

### 1. **Start the Dashboard**
```bash
# Simple version (standalone)
python -m http.server 8000
# Visit: http://localhost:8000/simple_dashboard.html

# Full version (with Python backend)
python simple_dashboard_server.py
# Visit: http://localhost:8080/simple_dashboard.html
```

### 2. **Control the Simulation**
- Click **"Start Simulation"** to begin
- Use **"Pause"** to temporarily stop
- Click **"Reset"** to restart from the beginning
- Try **"Run Demo"** for a quick demonstration

### 3. **Monitor Performance**
- Watch real-time metrics update every 2 seconds
- Check the system log for detailed activity
- Monitor agent performance across all three agents:
  - 🤝 **Sourcing Agent**: Supplier management and procurement
  - 📦 **Inventory Agent**: Stock management and forecasting
  - 🚚 **Logistics Agent**: Transportation and delivery optimization

## 🔧 Technical Details

### **Architecture**
- **Frontend**: Pure HTML5, CSS3, and JavaScript (no frameworks)
- **Backend**: Python HTTP server with asyncio support
- **Communication**: RESTful API with JSON data exchange
- **Real-time Updates**: Polling-based updates every 2 seconds

### **API Endpoints**
- `GET /api/data` - Fetch current dashboard data
- `POST /api/start` - Start simulation
- `POST /api/pause` - Pause simulation
- `POST /api/reset` - Reset simulation

### **Data Structure**
```json
{
  "system_status": "Running",
  "simulation_step": 42,
  "active_disruptions": 3,
  "total_orders": 156,
  "logs": [
    {
      "timestamp": "14:30:15",
      "level": "info",
      "message": "Simulation step 42 completed"
    }
  ]
}
```

## 🎨 Customization

### **Styling**
The dashboard uses CSS custom properties for easy theming:
```css
:root {
  --primary-color: #667eea;
  --secondary-color: #764ba2;
  --success-color: #48bb78;
  --warning-color: #ed8936;
  --error-color: #f56565;
}
```

### **Adding New Metrics**
1. Add HTML elements in the dashboard cards
2. Update the JavaScript `updateDashboardWithData()` function
3. Modify the Python server's `DashboardData` class

### **Custom Scenarios**
Modify the `simple_dashboard_server.py` to:
- Add new simulation scenarios
- Customize agent parameters
- Adjust disruption patterns
- Modify update frequencies

## 🚨 Troubleshooting

### **Dashboard Not Loading**
- Check if the server is running on the correct port
- Verify browser console for JavaScript errors
- Ensure all files are in the same directory

### **No Real-Time Updates**
- Check browser network tab for API calls
- Verify server logs for errors
- Try refreshing the page

### **Simulation Not Starting**
- Check Python server console for errors
- Verify all dependencies are installed
- Try running the standalone version first

## 📱 Browser Compatibility

- ✅ Chrome 80+
- ✅ Firefox 75+
- ✅ Safari 13+
- ✅ Edge 80+
- ✅ Mobile browsers (iOS Safari, Chrome Mobile)

## 🔮 Future Enhancements

- **WebSocket Support**: Real-time bidirectional communication
- **Chart Integration**: Add Chart.js for data visualization
- **Export Features**: Download simulation results
- **Multi-User Support**: Multiple concurrent users
- **Custom Dashboards**: User-configurable layouts
- **Alert System**: Email/SMS notifications
- **Historical Data**: Long-term trend analysis

## 📄 Files

- `simple_dashboard.html` - Main dashboard interface
- `simple_dashboard_server.py` - Python backend server
- `README.md` - This documentation

---

**Enjoy monitoring your supply chain system! 🚀**

