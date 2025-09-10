# AiBot - WebSocket Communication & Mock Orchestrator

## 🌐 WebSocket Communication

AiBot supports orchestrator mode for coordinated operations via WebSocket communication protocol. A simple Mock Orchestrator is provided as a reference implementation.

### Communication Architecture

```
┌─────────────────┐    WebSocket     ┌─────────────────┐
│ Mock Orchestrator│ ←────────────→   │     AiBot       │
│  (Reference)    │                  │   (RPi Agent)   │
└─────────────────┘                  └─────────────────┘
        │                                     │
        ▼                                     ▼
┌─────────────────┐                  ┌─────────────────┐
│  Command Queue  │                  │ Plugin System   │
│ Agent Registry  │                  │ Hardware Layer  │
│ Status Monitor  │                  │ Status Monitor  │
└─────────────────┘                  └─────────────────┘
```

### Connection Configuration

```python
# In config/aibot_config.py
ORCHESTRATOR_URL = "ws://localhost:8080"  # Set to None for interactive-only mode
AGENT_ID = "rpi5_agent"
HEARTBEAT_INTERVAL = 30
MAX_RECONNECT_ATTEMPTS = -1               # -1 for unlimited
RECONNECT_DELAY = 5

# WebSocket Configuration
WEBSOCKET_PING_INTERVAL = 20
WEBSOCKET_PING_TIMEOUT = 10
WEBSOCKET_CLOSE_TIMEOUT = 10
```

### Message Protocol

AiBot implements a structured message protocol for reliable communication:

#### Message Types

**1. Connection Management**
```json
{
  "type": "register",
  "agent_id": "rpi5_agent",
  "capabilities": ["movement", "camera", "object_detection"],
  "timestamp": "2024-01-15T10:30:00Z"
}

{
  "type": "heartbeat",
  "agent_id": "rpi5_agent",
  "status": "active",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**2. Command Messages**
```json
{
  "type": "command",
  "agent_id": "rpi5_agent",
  "command": "move_forward",
  "parameters": {
    "speed": 50,
    "duration": 2.0,
    "maintain_heading": true
  },
  "task_id": "task_12345",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**3. Status Updates**
```json
{
  "type": "status",
  "agent_id": "rpi5_agent",
  "status": "executing",
  "task_id": "task_12345",
  "details": {
    "function": "move_forward",
    "progress": "in_progress"
  },
  "timestamp": "2024-01-15T10:30:00Z"
}
```

**4. Response Messages**
```json
{
  "type": "response",
  "agent_id": "rpi5_agent",
  "task_id": "task_12345",
  "success": true,
  "result": "Movement completed successfully",
  "execution_time": 2.1,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Connection Lifecycle

**1. Initial Connection**
```
1. Connect to WebSocket URL
2. Send registration message with capabilities
3. Wait for acknowledgment
4. Start heartbeat timer
5. Enter listening mode
```

**2. Command Processing**
```
1. Receive command message
2. Validate command parameters
3. Send status update (executing)
4. Execute command via plugin system
5. Send response with results
6. Update agent status
```

**3. Error Handling**
```
1. Detect connection loss
2. Attempt reconnection with backoff
3. Queue commands during disconnection
4. Resume operations when reconnected
5. Report any failed commands
```

## 🎭 Mock Orchestrator - Reference Implementation

AiBot includes a simple Mock Orchestrator as a reference implementation for participants to build their own orchestrator systems.

### **Starting the Mock Orchestrator**

```bash
# Terminal 1: Start Mock Orchestrator Server
cd AiBot/orchestrator
python Mock_Orchestrator.py

🚀 Starting orchestrator server on localhost:8080
🌐 Orchestrator server running on ws://localhost:8080
⏳ Waiting for RPi agents to connect...
🎯 Command>
```

### **Connecting AiBot to Mock Orchestrator**

```bash
# Terminal 2: Start AiBot in orchestrator mode
cd AiBot
python main.py -m orchestrator

🌐 Orchestrator mode: ws://localhost:8080
🤖 Connecting to orchestrator...
✅ Connected to orchestrator successfully
🔄 Agent is running and listening for orchestrator commands...
```

### **Sending Commands via Mock Orchestrator**

```bash
# In Mock Orchestrator terminal:
🎯 Command> help
🔧 Available Commands:
help                              - Show this help message
list                              - List connected agents
<agent_id> <full_command>         - Send command directly to agent
status <agent_id>                 - Get agent status
ping <agent_id>                   - Ping agent
quit                              - Shutdown orchestrator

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

### **Mock Orchestrator Features**
- **📝 Interactive Command Interface**: Send natural language commands to any connected agent
- **📊 Agent Registry**: Automatic registration and tracking of connected AiBot agents  
- **🔍 Status Monitoring**: Real-time agent status updates and heartbeat monitoring
- **🏓 Ping/Pong**: Connection health checking with ping commands
- **📋 Command History**: All commands and responses are logged for debugging
- **🔧 Debug Mode**: Comprehensive logging for troubleshooting communication issues

### **Building Custom Orchestrators**

Participants can use the Mock Orchestrator as a foundation to build more sophisticated systems:

```python
# Example: Enhanced orchestrator with task queuing
class AdvancedOrchestrator(SimpleOrchestrator):
    def __init__(self):
        super().__init__()
        self.task_queue = asyncio.Queue()
        self.agent_capabilities = {}
    
    async def schedule_task(self, task: dict):
        """Add task to queue with priority"""
        await self.task_queue.put(task)
    
    async def assign_optimal_agent(self, task: dict) -> str:
        """Select best agent based on capabilities and location"""
        # Custom logic for agent selection
        pass
```

### Implementation Details

```python
# src/aibot/communication/orchestrator_client.py
class OrchestratorClient:
    async def connect(self):
        """Establish WebSocket connection and register agent"""
    
    async def send_message(self, message: dict):
        """Send structured message to orchestrator"""
    
    async def handle_command(self, message: dict):
        """Process incoming command via plugin system"""
    
    async def send_heartbeat(self):
        """Send periodic heartbeat to maintain connection"""
    
    async def reconnect(self):
        """Handle reconnection with exponential backoff"""
```

## 🔌 Plugin System Architecture

AiBot uses a modular plugin system based on Microsoft's Semantic Kernel framework for extensible AI-driven functionality.

### Plugin Structure

```
src/aibot/plugins/
├── movement_plugin.py           # Robot movement control
├── camera_pan_tilt_plugin.py    # Camera positioning
├── arm_gripper_plugin.py        # Robotic arm and gripper control
├── object_detection_plugin.py   # Object detection & tracking
├── robot_alignment_plugin.py    # Robot-camera alignment
├── orchestrator_plugin.py       # WebSocket orchestrator communication
└── ultrasonic_sensor_plugin.py  # Ultrasonic distance sensing
```

### Core Plugin Classes

#### MovementPlugin
**Purpose**: Complete robot movement control with precision and safety
```python
@kernel_function
async def move_forward(self, speed: int = 50, duration: float = 1.0, maintain_heading: bool = True) -> str

@kernel_function
async def rotate_right_degrees(self, degrees: float, speed: int = 50, timeout: float = 10.0) -> str

@kernel_function
async def get_movement_status(self) -> str
```

**Key Features:**
- ✅ All 8 movement directions (including diagonal)
- ✅ Precise angle rotation (degrees-based)
- ✅ Gyroscope-stabilized movement
- ✅ Emergency stop functionality
- ✅ Status monitoring and reporting

#### CameraPanTiltPlugin
**Purpose**: Camera positioning and field of view control
```python
@kernel_function
async def pan_camera(self, angle: int) -> str

@kernel_function
async def tilt_camera(self, angle: int) -> str

@kernel_function
async def center_camera(self) -> str
```

**Key Features:**
- ✅ 180° pan and tilt range
- ✅ Smooth servo movement
- ✅ Position memory and centering
- ✅ Safety limits to prevent damage

#### ObjectDetectionPlugin
**Purpose**: AI-powered object detection and tracking with distance estimation
```python
@kernel_function
async def detect_objects(self, confidence_threshold: float = 0.5) -> str

@kernel_function
async def search_for_objects(self, target_classes: str, scan_increment: int = 15) -> str

@kernel_function
async def estimate_object_distance(self, object_class: str) -> str
```

**Key Features:**
- ✅ Real-time object detection
- ✅ Environmental scanning
- ✅ Distance estimation algorithms
- ✅ Object tracking and comparison
- ✅ 80+ object class support (COCO dataset)

#### OrchestratorPlugin
**Purpose**: WebSocket orchestrator communication and coordination
```python
@kernel_function
async def get_next_task(self, request: str, agent_id: str = None, timeout: float = 15.0) -> str

@kernel_function
async def report_object_found(self, shape: str, color: str, location: str, task_id: str = None) -> str

@kernel_function
async def report_object_not_found(self, searched_area: str, task_id: str = None) -> str

@kernel_function
async def report_task_completed(self, task_id: str, result: str = "success", completion_time: float = None) -> str

@kernel_function
async def report_error(self, error_message: str, error_type: str = "general", task_id: str = None) -> str
```

**Key Features:**
- ✅ **WebSocket Communication**: Direct communication with orchestrator systems
- ✅ **Task Coordination**: Request and receive tasks from orchestrator
- ✅ **Status Reporting**: Report task progress and completion status
- ✅ **Error Handling**: Communicate errors and issues to orchestrator
- ✅ **Object Discovery**: Report found/not found objects during search operations
- ✅ **Flexible Configuration**: Enable/disable orchestrator mode with fallback to interactive mode
- ✅ **Timeout Management**: Configurable timeouts for orchestrator communication
- ✅ **Agent ID Management**: Support for multiple robot identification

**Usage Examples:**
```python
# Request next task from orchestrator
task = await kernel.invoke_function("orchestrator", "get_next_task", request="Ready for next task")

# Report object discovery
result = await kernel.invoke_function("orchestrator", "report_object_found", 
                                    shape="circle", color="red", location="center_area")

# Report task completion
status = await kernel.invoke_function("orchestrator", "report_task_completed", 
                                    task_id="task_123", result="success")
```

**Configuration:**
```python
# Enable orchestrator mode
orchestrator_plugin = OrchestratorPlugin(
    orchestrator_url="ws://localhost:8080",
    agent_id="rpi_agent_01",
    enable_orchestrator=True
)

# Interactive mode (orchestrator disabled)
orchestrator_plugin = OrchestratorPlugin(enable_orchestrator=False)
```

#### RobotAlignmentPlugin
**Purpose**: Intelligent robot-camera coordination
```python
@kernel_function
async def align_robot_to_camera(self, rotation_speed: int = 50) -> str

@kernel_function
def is_robot_aligned(self, tolerance: float = 5.0) -> str

@kernel_function
def get_alignment_info(self) -> str
```

**Key Features:**
- ✅ Automatic robot orientation to camera direction
- ✅ Precision alignment with configurable tolerance
- ✅ Smart duration calculation
- ✅ Coordinate system synchronization

### Plugin Integration

#### Semantic Kernel Integration
```python
# Agent initialization with plugins
kernel = Kernel()

# Add all plugins to kernel
kernel.add_plugin(MovementPlugin(movement_controller), plugin_name="movement")
kernel.add_plugin(CameraPanTiltPlugin(camera_controller), plugin_name="camera")
kernel.add_plugin(ObjectDetectionPlugin(detection_system), plugin_name="detection")
kernel.add_plugin(RobotAlignmentPlugin(camera_controller, movement_controller), plugin_name="alignment")

# AI agent can now call any plugin function
result = await kernel.invoke_function(plugin_name="movement", function_name="move_forward", speed=50)
```

#### Function Calling Architecture
```python
# Natural language → Function mapping
"move forward slowly" → movement.move_forward(speed=30, duration=1.0)
"look left" → camera.pan_camera(angle=45)
"find a person" → detection.search_for_objects(target_classes="person")
"align to where camera is looking" → alignment.align_robot_to_camera()
```

### Custom Plugin Development

#### Creating New Plugins
```python
from semantic_kernel import kernel_function

class CustomPlugin:
    def __init__(self, hardware_controller):
        self._controller = hardware_controller
    
    @kernel_function(description="Custom function description")
    async def custom_function(self, parameter: str) -> str:
        """
        Custom function that can be called by AI agents
        
        Args:
            parameter: Description of parameter
            
        Returns:
            Human-readable result string
        """
        try:
            # Implement custom functionality
            result = self._controller.do_something(parameter)
            return f"Successfully executed: {result}"
        except Exception as e:
            return f"Error in custom function: {str(e)}"
```

#### Plugin Registration
```python
# Register custom plugin
kernel.add_plugin(CustomPlugin(hardware_controller), plugin_name="custom")

# Plugin functions are automatically available to AI agents
```

### Error Handling & Safety

#### Plugin-Level Safety
- **Parameter Validation**: All functions validate input parameters
- **Range Checking**: Speed, angle, and duration values are clamped to safe ranges
- **Timeout Protection**: Long-running operations have automatic timeouts
- **Exception Handling**: Comprehensive error catching with informative messages

#### System-Level Safety
- **Emergency Stop**: Global stop function accessible from any plugin
- **Hardware Monitoring**: Continuous monitoring of hardware status
- **Resource Management**: Automatic cleanup of hardware resources
- **Failure Recovery**: Graceful handling of hardware or communication failures

### Performance Characteristics

#### Execution Metrics
- **Function Call Latency**: 50-200ms for most plugin functions
- **Movement Commands**: 200-800ms including safety delays
- **Object Detection**: 500-1500ms depending on resolution and complexity
- **Camera Movement**: 100-500ms for servo positioning

#### Resource Usage
- **Memory**: Each plugin uses 10-50MB of RAM
- **CPU**: Background processing at 5-15% CPU utilization
- **Network**: WebSocket communication at <1KB/s average

### Debugging & Monitoring

#### Plugin Debugging
```python
# Enable debug logging for specific plugins
LOG_LEVEL = "DEBUG"

# Plugin execution traces appear in logs:
# 2024-01-15 10:30:00 - movement_plugin - INFO - Executing move_forward(speed=50, duration=2.0)
# 2024-01-15 10:30:02 - movement_plugin - INFO - Movement completed successfully
```

#### Health Monitoring
```python
# Get plugin status
status = await kernel.invoke_function("movement", "get_movement_status")
health = await kernel.invoke_function("camera", "get_camera_position")
```

The plugin system provides a robust, extensible foundation for AI-driven robotics applications with built-in safety, monitoring, and error handling capabilities.
