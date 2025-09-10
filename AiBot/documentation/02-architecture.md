# AiBot - System Architecture

## 🏗️ System Architecture Overview

AiBot follows a modular, layered architecture that separates concerns and enables easy extensibility.

### Core Components

```
AiBot/
├── 🚀 Entry Points & Control
│   ├── main.py                    # Command-line entry point with mode selection
│   └── config/aibot_config.py     # User configuration file
│
├── 📦 Source Code (src/aibot/)
│   ├── core/                      # Application core
│   │   ├── app.py                 # Main application orchestrator
│   │   └── config.py              # Configuration management
│   ├── agents/                    # AI agents
│   │   ├── aibot_agent.py         # Azure AI Foundry LLM integration
│   │   └── prompt_agent.py        # Command analysis and classification
│   ├── hardware/                  # Hardware controllers
│   │   ├── movement_controller.py # Motor movement control
│   │   ├── camera_pan_tilt_controller.py # Camera pan-tilt control
│   │   ├── arm_gripper_controller.py # Robotic arm and gripper control
│   │   ├── mpu6050_controller.py  # MPU6050 gyroscope/accelerometer control
│   │   └── pca9685_controller.py  # PWM driver interface
│   ├── plugins/                   # Semantic Kernel plugins
│   │   ├── movement_plugin.py     # Movement control functions
│   │   ├── camera_pan_tilt_plugin.py # Camera pan-tilt control functions
│   │   ├── arm_gripper_plugin.py  # Robotic arm and gripper control functions
│   │   ├── object_detection_plugin.py # Hailo NPU object detection functions
│   │   ├── robot_alignment_plugin.py # Robot-camera alignment functions
│   │   ├── orchestrator_plugin.py # WebSocket orchestrator communication functions
│   │   └── ultrasonic_sensor_plugin.py # Ultrasonic distance sensing functions
│   └── communication/             # Communication protocols
│       ├── message_protocol.py    # WebSocket message definitions
│       └── orchestrator_client.py # WebSocket client implementation
│
├── 🎭 Mock Orchestrator (Reference Implementation)
│   └── orchestrator/              # Optional orchestrator system  
│       └── Mock_Orchestrator.py   # Simple WebSocket orchestrator for testing/reference
│
├── 🧪 Testing & Validation
│   ├── test_bot_movement.py       # Movement system testing
│   ├── test_camera_controller.py  # Camera and servo testing
│   ├── test_ultrasonic_sensor.py  # Ultrasonic sensor testing
│   └── mpu6050_data_visualizer.py # Real-time MPU6050 sensor data visualization
│
└── 📚 Documentation & Setup
    ├── requirements.txt           # Python dependencies
    ├── setup.sh                   # Automated setup script
    ├── activate_venv.sh           # Virtual environment activation
    └── README.md                  # This documentation
```

## Modular Design Philosophy

### **Layer 1: Entry Points & Orchestration**
- `main.py`: Clean command-line interface with mode selection
- `app.py`: Application lifecycle management and coordination
- `setup.sh`: Automated environment setup and dependency management

### **Layer 2: AI & Intelligence**
- `aibot_agent.py`: Natural language processing and decision making using Azure AI Foundry
- `prompt_agent.py`: Intelligent command analysis and classification system with Azure OpenAI integration
- Semantic Kernel plugins: Function calling and execution framework

### **Layer 3: Hardware Abstraction**
- Hardware controllers: GPIO, PWM, and motor control
- Safety mechanisms: Auto-stop and error handling

### **Layer 4: Communication**
- WebSocket client: Real-time orchestrator communication
- Message protocol: Structured command and response handling

## Multi-Function Command Execution

AiBot supports sequential execution of multiple commands to complete complex tasks:

### **How it Works:**
1. **User Input**: `"make a square"` or `"move forward then turn right"`
2. **LLM Processing**: Azure AI Foundry agent analyzes the request and generates multiple function calls
3. **Function Parsing**: System parses both semicolon-separated and newline-separated function calls
4. **Sequential Execution**: Each function executes one after another with safety delays
5. **Status Reporting**: Detailed feedback for each step in the sequence

### **Example Flow:**
```
User: "make a square"
LLM Response: 
CALL_FUNCTION:move_forward
CALL_FUNCTION:turn_right
CALL_FUNCTION:move_forward
CALL_FUNCTION:turn_right
CALL_FUNCTION:move_forward
CALL_FUNCTION:turn_right
CALL_FUNCTION:move_forward
CALL_FUNCTION:turn_right

Execution:
Step 1: Movement executed: Robot moved forward at 50% speed for 1 second
Step 2: Movement executed: Robot turned right at 50% speed for 1 second  
Step 3: Movement executed: Robot moved forward at 50% speed for 1 second
Step 4: Movement executed: Robot turned right at 50% speed for 1 second
...
```

### **Safety Features:**
- 0.2-second delay between function calls
- Individual error handling (one failure doesn't stop the sequence)
- Auto-stop mechanism for each movement command
- Detailed logging and user feedback

## Prompt Agent Architecture

### **Command Analysis & Classification System**

The `prompt_agent.py` module implements an intelligent command analysis system that uses Azure OpenAI to classify robot commands and generate detailed execution instructions.

#### **Core Components**

```python
class CommandType(Enum):
    TRACK_FIND_OBJECT = "track_find_object"  # Object tracking and finding
    DROP_OBJECT = "drop_object"              # Object dropping and placement
    UNKNOWN = "unknown"                      # Unrecognized commands

class PromptAgent:
    def __init__(self, **config)             # Azure OpenAI configuration
    async def initialize(self) -> bool       # Initialize Semantic Kernel and agents
    async def analyze_command(self, command) # Full command analysis
    async def get_command_analysis(self, command) # Simplified integration analysis
    async def batch_analyze_commands(self, commands) # Batch processing
```

#### **Integration Workflow**

```
User Command → Prompt Agent → Command Classification → Instruction Generation → Robot Execution

1. User Input: "Search for red ball"
2. Azure AI Analysis: Classifies as TRACK_FIND_OBJECT with target "red ball"
3. Instruction Generation: Creates detailed tracking algorithm
4. Agent Execution: AiBot agent receives specialized instructions
5. Robot Action: Executes tracking with obstacle avoidance and precision movement
```

#### **Azure AI Integration**

- **Model**: GPT-4o-mini deployment for command analysis
- **Semantic Kernel**: ChatCompletionAgent with specialized instructions
- **Context Awareness**: Maintains chat history for contextual understanding
- **Error Handling**: Graceful degradation and JSON parsing recovery

#### **Command Processing Pipeline**

```python
# Automatic integration in aibot_agent.py
async def process_message(self, user_input: str) -> str:
    if self.prompt_agent:
        command_analysis = await self.prompt_agent.get_command_analysis(user_input)
        
        if command_analysis.get("success", False):
            command_type = command_analysis.get("command_type")
            if command_type != CommandType.UNKNOWN.value:
                # Use AI-generated specialized instructions
                user_input = command_analysis["agent_prompt"]
        
    # Continue with standard Semantic Kernel processing
    return await self.semantic_kernel_agent.invoke(user_input)
```

#### **Instruction Generation Examples**

**TRACK_FIND_OBJECT Instructions:**
```
"Your task is to Track the red ball and Move towards the red ball with 25% speed 
and align your self to red ball before and after every movements. move towards 
red ball until red ball is approach at 25cm from bot. Keep you movements small 
to 20cm at any time and precise. And do not stop until the red ball is at 25 cm 
from you. Keep processing all the next steps until desired state is reached. 
There is no obstacle between you and red ball."
```

**DROP_OBJECT Instructions:**
```
"Your task is to drop the red ball. First, ensure you have a secure grip on the 
red ball. Check the drop zone is clear of obstacles within 50cm radius. Position 
yourself over the target drop location with precision. Move slowly at 10% speed 
when approaching the drop zone. Activate the release mechanism to drop the red ball 
safely. Confirm the red ball has been released successfully by checking gripper 
status. Move back 30cm after successful drop to avoid interference."
```

## 🎭 Mock Orchestrator - Reference Implementation

AiBot includes a simple Mock Orchestrator (`orchestrator/Mock_Orchestrator.py`) that serves as a reference implementation for participants who want to create their own orchestrator systems.

### **Mock Orchestrator Features:**
- **🌐 WebSocket Server**: Simple WebSocket server running on `localhost:8080`
- **🤖 Agent Registration**: Automatic registration of connecting AiBot agents
- **💬 Interactive Command Interface**: Terminal-based command interface for sending commands to connected agents
- **📊 Status Monitoring**: Real-time status updates and heartbeat monitoring
- **🔧 Debug Logging**: Comprehensive logging for debugging communication issues

### **Available Commands:**
```
help                              - Show help message
list                              - List connected agents  
<agent_id> <full_command>         - Send command directly to agent
status <agent_id>                 - Get agent status
ping <agent_id>                   - Ping agent
quit                              - Shutdown orchestrator
```

### **Usage Example:**
```bash
# Terminal 1: Start Mock Orchestrator
cd AiBot/orchestrator
python Mock_Orchestrator.py

# Terminal 2: Start AiBot in orchestrator mode
cd AiBot  
python main.py -m orchestrator

# In Mock Orchestrator terminal:
rpi_agent_01 move forward 2 seconds at speed 50
rpi_agent_01 turn right 90 degrees
rpi_agent_01 scan for red objects
```

### **Customization for Participants:**
Participants can use the Mock Orchestrator as a starting point to build more sophisticated orchestrator systems with features like:
- Task planning and queuing
- Multi-agent coordination
- Advanced routing algorithms
- Integration with external systems
- Custom message protocols
- Web-based dashboards

## Architecture Benefits

- **Modularity**: Each component has a single responsibility
- **Extensibility**: Easy to add new hardware controllers or plugins
- **Testability**: Components can be tested independently
- **Maintainability**: Clear separation of concerns
- **Scalability**: Can handle multiple robots and orchestrators
- **Intelligence**: AI-powered command understanding and instruction generation
