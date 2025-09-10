# Mock Orchestrator - Reference Implementation

## 🎭 Overview

The Mock Orchestrator is a simple WebSocket server designed as a reference implementation for participants who want to build their own orchestrator systems for coordinating AiBot agents.

## ✨ Features

- **🌐 WebSocket Server**: Lightweight server running on `localhost:8080`
- **🤖 Agent Registration**: Automatic registration and tracking of connecting AiBot agents
- **💬 Interactive Command Interface**: Terminal-based command interface for real-time agent control
- **📊 Status Monitoring**: Real-time status updates and heartbeat monitoring from connected agents
- **🏓 Health Checking**: Ping/Pong mechanism for connection health monitoring
- **🔧 Debug Logging**: Comprehensive logging for debugging communication issues
- **📝 Command History**: All interactions logged for review and debugging

## 🚀 Quick Start

### 1. Start Mock Orchestrator
```bash
cd AiBot/orchestrator
python Mock_Orchestrator.py
```

Output:
```
🚀 Starting orchestrator server on localhost:8080
🌐 Orchestrator server running on ws://localhost:8080
⏳ Waiting for RPi agents to connect...
🎯 Command>
```

### 2. Connect AiBot Agent
In a separate terminal:
```bash
cd AiBot
python main.py -m orchestrator
```

Output:
```
🌐 Orchestrator mode: ws://localhost:8080
🤖 Connecting to orchestrator...
✅ Connected to orchestrator successfully
🔄 Agent is running and listening for orchestrator commands...
```

### 3. Send Commands
In the Mock Orchestrator terminal:
```bash
🎯 Command> list
🤖 Connected Agents:
--------------------------------------------------
Agent ID: rpi_agent_01
  Type: robot
  Location: lab_station_1
  Connected: 14:32:15
  Capabilities: movement, camera, object_detection
  Status: connected

🎯 Command> rpi_agent_01 move forward 2 seconds at speed 50
✅ Response from rpi_agent_01:
   Request: cmd_12345
   Success: True
   Response: Movement executed: Robot moved forward at 50% speed for 2 seconds
```

## 🔧 Available Commands

| Command | Description | Example |
|---------|-------------|---------|
| `help` | Show help message | `help` |
| `list` | List connected agents | `list` |
| `<agent_id> <command>` | Send command to specific agent | `rpi_agent_01 move forward 10 speed 50` |
| `status <agent_id>` | Get agent status | `status rpi_agent_01` |
| `ping <agent_id>` | Ping agent | `ping rpi_agent_01` |
| `quit` | Shutdown orchestrator | `quit` |

## 📝 Example Commands

### Movement Commands
```bash
rpi_agent_01 move forward 5 seconds at speed 30
rpi_agent_01 turn right 90 degrees  
rpi_agent_01 move backward 2 meters
rpi_agent_01 strafe left 1 meter
```

### Camera Commands
```bash
rpi_agent_01 pan camera to center
rpi_agent_01 tilt camera up 45 degrees
rpi_agent_01 scan environment 180 degrees
```

### Object Detection Commands
```bash
rpi_agent_01 detect objects in view
rpi_agent_01 find red ball
rpi_agent_01 track person
```

### System Commands
```bash
rpi_agent_01 get system info
rpi_agent_01 check sensor status
rpi_agent_01 report battery level
```

## 🏗️ Architecture

```
┌─────────────────────────┐    WebSocket     ┌─────────────────────────┐
│   Mock Orchestrator     │ ←────────────→   │       AiBot Agent       │
│                         │                  │                         │
│ • Command Interface     │                  │ • Plugin System         │
│ • Agent Registry        │                  │ • Hardware Controllers  │
│ • Status Monitor        │                  │ • LLM Integration       │
│ • WebSocket Server      │                  │ • WebSocket Client      │
└─────────────────────────┘                  └─────────────────────────┘
```

## 🛠️ Customization for Competition

Participants can use this Mock Orchestrator as a foundation to build more sophisticated orchestrator systems:

### Example Extensions

```python
class AdvancedOrchestrator(SimpleOrchestrator):
    def __init__(self):
        super().__init__()
        self.task_queue = asyncio.Queue()
        self.agent_capabilities = {}
        self.mission_planner = MissionPlanner()
    
    async def plan_multi_agent_mission(self, mission: dict):
        """Plan coordinated mission across multiple agents"""
        tasks = self.mission_planner.decompose_mission(mission)
        for task in tasks:
            optimal_agent = self.select_optimal_agent(task)
            await self.assign_task(optimal_agent, task)
    
    def select_optimal_agent(self, task: dict) -> str:
        """Select best agent based on capabilities and location"""
        # Custom logic for intelligent agent selection
        pass
```

### Potential Enhancements
- **🎯 Task Planning**: Decompose complex missions into subtasks
- **🤝 Multi-Agent Coordination**: Coordinate multiple robots simultaneously  
- **📍 Spatial Reasoning**: Location-aware task assignment
- **⏱️ Scheduling**: Time-based task scheduling and prioritization
- **🌐 Web Dashboard**: Web-based monitoring and control interface
- **📊 Analytics**: Performance metrics and mission analytics
- **🔒 Security**: Authentication and authorization for agent communication
- **🔄 Fault Tolerance**: Redundancy and failover mechanisms

## 🧪 Testing and Debugging

### Debug Mode
Set logging level to DEBUG for detailed communication logs:
```python
logging.basicConfig(level=logging.DEBUG)
```

### Connection Testing
Use the ping command to test agent connectivity:
```bash
🎯 Command> ping rpi_agent_01
🏓 Received pong from rpi_agent_01
```

### Message Tracing
All WebSocket messages are logged for debugging:
```
📨 Received register from rpi_agent_01
✅ Agent rpi_agent_01 registered successfully
📋 Agent rpi_agent_01 response to cmd_12345: Movement completed (success: True)
```

## 📚 Additional Resources

- **[WebSocket Communication Guide](../documentation/08-websocket-communication-plugins.md)**: Complete WebSocket protocol documentation
- **[AiBot Architecture](../documentation/02-architecture.md)**: System architecture overview
- **[Development Guide](../documentation/09-development-guide.md)**: Advanced development topics

## 🤝 Contributing

Feel free to extend and modify the Mock Orchestrator for your competition needs. The code is designed to be simple and educational, making it easy to understand and customize for specific requirements.
