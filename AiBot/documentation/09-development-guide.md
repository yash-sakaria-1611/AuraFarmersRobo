# AiBot - Development Guide

## 🚀 Development Environment Setup

### Prerequisites

**System Requirements:**
- Raspberry Pi 5 (or compatible ARM64 system)
- Python 3.8+ 
- Git
- Virtual environment support

**Development Tools:**
```bash
# Essential development packages
sudo apt update
sudo apt install -y git python3-venv python3-pip
sudo apt install -y build-essential python3-dev
sudo apt install -y i2c-tools gpio-utils

# Optional but recommended
sudo apt install -y tree htop curl
```

### Development Setup

```bash
# Clone the repository
git clone https://github.com/Sk-Spark/RR2025.git
cd RR2025/AiBot

# Create development environment
python3 -m venv dev_env
source dev_env/bin/activate

# Install in development mode with test dependencies
pip install -e ".[dev]"

# Install pre-commit hooks for code quality
pip install pre-commit
pre-commit install

# Verify installation
python --version
```

## 🏗️ Project Architecture & Design Patterns

### Layered Architecture Overview

```
┌─────────────────────────────────────────┐
│           Presentation Layer            │  ← main.py, app.py
├─────────────────────────────────────────┤
│            Business Logic               │  ← aibot_agent.py
├─────────────────────────────────────────┤
│            Plugin Layer                 │  ← movement_plugin.py, camera_plugin.py,
│                                        │    orchestrator_plugin.py
├─────────────────────────────────────────┤
│          Hardware Abstraction           │  ← movement_controller.py, camera_controller.py
├─────────────────────────────────────────┤
│         Communication Layer             │  ← orchestrator_client.py, message_protocol.py
├─────────────────────────────────────────┤
│           Configuration                 │  ← config/aibot_config.py
└─────────────────────────────────────────┘
```

### Design Patterns Implementation

#### 1. Dependency Injection Pattern
```python
# Controllers receive dependencies, not hardcoded values
class MovementController:
    def __init__(self, motor_config: Dict, pca9685_address: int, pca9685_frequency: int):
        self.motor_config = motor_config
        self.pca9685_address = pca9685_address
        self.pca9685_frequency = pca9685_frequency

# Injected via configuration system
config = ConfigManager().get_config()
controller = MovementController(
    motor_config=config.motor_config,
    pca9685_address=config.pca9685_address,
    pca9685_frequency=config.pca9685_frequency
)
```

#### 2. Plugin Pattern with Semantic Kernel
```python
# Each plugin is self-contained and declarative
class CustomPlugin:
    def __init__(self, hardware_controller):
        self._controller = hardware_controller
    
    @kernel_function(
        description="Custom function that AI agents can call",
        name="custom_action"
    )
    async def custom_action(
        self, 
        parameter: Annotated[str, "Parameter description"]
    ) -> Annotated[str, "Return value description"]:
        """
        Custom functionality exposed to AI agents
        """
        try:
            result = self._controller.perform_action(parameter)
            return f"Action completed: {result}"
        except Exception as e:
            return f"Action failed: {str(e)}"
```

#### 3. Factory Pattern for Configuration
```python
class ConfigManager:
    @classmethod
    def from_environment(cls) -> 'ConfigManager':
        """Factory method to create config from environment variables"""
        config = AppConfig()
        
        # Override with environment variables
        if os.getenv('ORCHESTRATOR_URL'):
            config.orchestrator_url = os.getenv('ORCHESTRATOR_URL')
        if os.getenv('AGENT_ID'):
            config.agent_id = os.getenv('AGENT_ID')
            
        return cls(config)
```

#### 4. Observer Pattern for Events
```python
class EventManager:
    def __init__(self):
        self._observers = defaultdict(list)
    
    def subscribe(self, event_type: str, callback: Callable):
        self._observers[event_type].append(callback)
    
    def notify(self, event_type: str, data: Any):
        for callback in self._observers[event_type]:
            callback(data)

# Usage
event_manager.subscribe('movement_completed', log_movement)
event_manager.subscribe('movement_completed', update_status)
```

## 🎓 **Plugin Development for Participants**

### Overview

The AiBot system is designed as a learning platform where **participants implement the core plugin functionality**. Each plugin contains:

- ✅ **Complete initialization** - Fully working setup code
- ✅ **One complete function example** - Demonstrates proper implementation patterns
- 📝 **Function stubs with TODO comments** - Clear implementation targets
- 📋 **Full type annotations and documentation** - Complete function signatures

### Plugin Implementation Strategy

#### 1. **Understanding the Plugin Structure**

Each plugin follows this standardized structure:

```python
#!/usr/bin/env python3
"""
Plugin Module for AiBot
Semantic Kernel plugin for [functionality description]
"""

import logging
import asyncio  # For async functions
from typing import Annotated

from semantic_kernel.functions import kernel_function

logger = logging.getLogger(__name__)

class YourPlugin:
    """Semantic Kernel plugin for [functionality]."""
    
    def __init__(self, controller):
        """Initialize the plugin with hardware controller."""
        self.controller = controller
        # Plugin is now ready to use
    
    @kernel_function(
        description="Detailed description of what this function does for AI agents",
        name="function_name"
    )
    async def function_name(
        self, 
        param: Annotated[type, "Parameter description"] = default_value
    ) -> Annotated[str, "Return description"]:
        """Function docstring."""
        try:
            # 1. Validate and clamp inputs
            param = max(min_val, min(max_val, param))
            
            # 2. Call hardware controller
            success = await self.controller.method(param)
            
            # 3. Return formatted result
            if success:
                return f"✅ Success: {details}"
            else:
                return "❌ Failed: reason"
        except Exception as e:
            logger.error(f"Error in function_name: {e}")
            return f"❌ Error: {e}"
```

#### 2. **Implementation Checklist**

For each function you need to implement:

**✅ Input Validation**
```python
# Clamp numeric values to safe ranges
speed = max(0, min(100, int(speed)))
angle = max(0, min(180, int(angle)))
duration = max(0.1, min(10.0, float(duration)))

# Validate string parameters
if param not in ['slow', 'normal', 'fast']:
    param = 'normal'  # default fallback
```

**✅ Async Controller Calls**
```python
# For hardware operations that take time
success = await self.controller.hardware_method(parameters)

# For quick operations, sync calls are fine
status = self.controller.get_status()
```

**✅ Error Handling**
```python
try:
    # Your implementation here
    success = await self.controller.method()
    if success:
        return "✅ Operation completed successfully"
    else:
        return "❌ Operation failed - check hardware"
except Exception as e:
    logger.error(f"Error in {function_name}: {e}")
    return f"❌ Error: {e}"
```

**✅ Consistent Return Messages**
```python
# Success messages with details
return f"✅ Robot moved forward {distance}mm at {speed}% speed"

# Failure messages with reason
return "❌ Failed to move robot - motor controller not responding"

# Error messages with exception details
return f"❌ Error: {str(e)}"
```

#### 3. **Plugin-Specific Implementation Guides**

**Movement Plugin Functions (`movement_plugin.py`)**
- **Pattern**: Call `self.movement_controller.method()` with parameters
- **Key Points**: Always validate speed (0-100), duration (0.1-10.0), handle heading correction
- **Example**: `move_backward`, `turn_left`, `strafe_right`

**Camera Plugin Functions (`camera_pan_tilt_plugin.py`)**
- **Pattern**: Call `self.camera_controller.method()` with angle parameters
- **Key Points**: Angles should be clamped 0-180, use `asyncio.to_thread()` for sync calls
- **Example**: `tilt_to_angle`, `look_up`, `center_camera`

**Arm Gripper Plugin Functions (`arm_gripper_plugin.py`)**
- **Pattern**: Call `self.arm_gripper.method()` and get position feedback
- **Key Points**: Include current position in success messages, handle smooth movement
- **Example**: `move_arm_down`, `open_gripper`, `close_gripper`

**Ultrasonic Sensor Plugin Functions (`ultrasonic_sensor_plugin.py`)**
- **Pattern**: Call `self.ultrasonic_controller.method()` for measurements
- **Key Points**: Handle distance measurements, detection thresholds, multiple readings
- **Example**: `scan_area`, `detect_obstacle`, `get_closest_obstacle`

**Orchestrator Plugin Functions (`orchestrator_plugin.py`)**
- **Pattern**: Call `self.orchestrator_client.method()` for WebSocket communication
- **Key Points**: Handle connection status, message formatting, async communication
- **Example**: `send_command_result`, `request_task`, `update_agent_status`

#### 4. **Testing Your Implementations**

**Individual Function Testing**
```python
# Test your implemented functions directly
from src.aibot.plugins.movement_plugin import MovementControlPlugin

# Initialize with mock controller for testing
plugin = MovementControlPlugin(mock_controller)

# Test the function
result = await plugin.your_function(test_parameters)
print(result)  # Should return formatted success/error message
```

**Integration Testing**
```python
# Use the provided test scripts
python test_movement.py         # Test movement functions
python test_camera.py          # Test camera functions
python hardware_diagnostic.py  # Test hardware connectivity
```

#### 5. **Common Implementation Patterns**

**Distance-based Functions**
```python
async def move_distance_function(self, distance_mm: float, speed: int = 50):
    try:
        # Clamp inputs
        distance_mm = max(10, min(2000, float(distance_mm)))
        speed = max(10, min(100, int(speed)))
        
        # Execute movement
        success, actual_distance = await self.movement_controller.move_forward_distance(
            distance_mm=distance_mm, speed=speed
        )
        
        # Return detailed results
        if success:
            error = abs(distance_mm - actual_distance)
            return f"✅ Moved {actual_distance:.1f}mm (target: {distance_mm:.0f}mm, error: {error:.1f}mm)"
        else:
            return f"❌ Failed to move {distance_mm:.0f}mm"
    except Exception as e:
        return f"❌ Error: {e}"
```

**Status/Query Functions**
```python
def get_status_function(self):
    try:
        status = self.controller.get_detailed_status()
        # Format comprehensive status message
        return f"📊 Status: {status['state']} - Details: {status['details']}"
    except Exception as e:
        return f"❌ Error getting status: {e}"
```

**Multi-step Sequence Functions**
```python
async def complex_sequence(self, param1, param2):
    try:
        # Step 1
        success1 = await self.controller.step1(param1)
        if not success1:
            return "❌ Failed at step 1"
        
        # Step 2
        success2 = await self.controller.step2(param2)
        if not success2:
            return "❌ Failed at step 2"
            
        return "✅ Complex sequence completed successfully"
    except Exception as e:
        return f"❌ Error in sequence: {e}"
```

#### 6. **Learning Resources**

**Study the Working Examples**
- Each plugin has one complete function - study these patterns
- Look at parameter validation, error handling, and return formatting
- Notice the consistent use of async/await where appropriate

**Hardware Controller Documentation**
- Check the `hardware/` directory for controller method signatures
- Review existing test files for usage examples
- Run `hardware_diagnostic.py` to understand hardware interfaces

**Semantic Kernel Documentation**
- Understand `@kernel_function` decorator usage
- Learn about `Annotated[type, "description"]` type hints
- Practice with function descriptions for AI agents

#### 7. **Common Pitfalls to Avoid**

❌ **Don't**: Remove the `##TODO:` comments until you've implemented the function
❌ **Don't**: Change function signatures - keep the exact parameter names and types
❌ **Don't**: Skip input validation - always clamp numeric values
❌ **Don't**: Return raw boolean values - always return descriptive strings
❌ **Don't**: Ignore exceptions - always have proper error handling

✅ **Do**: Follow the established patterns from working examples
✅ **Do**: Add logging for debugging (`logger.info()`, `logger.error()`)
✅ **Do**: Test each function individually before integration
✅ **Do**: Use consistent emoji and formatting in return messages
✅ **Do**: Keep functions focused on single responsibilities

### Getting Help

- 📖 **Study working examples** in each plugin file
- 🔧 **Use hardware diagnostic tools** to understand interfaces  
- 🧪 **Run unit tests** to verify your implementations
- 📋 **Check controller documentation** in the `hardware/` directory

## 🔧 Adding New Features

### Adding New Hardware Components

#### Step 1: Create Hardware Controller
```python
# src/aibot/hardware/new_sensor_controller.py
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class NewSensorController:
    """
    Hardware controller for new sensor
    
    This controller provides low-level hardware abstraction
    for the new sensor device.
    """
    
    def __init__(self, i2c_address: int = 0x48, config: Optional[Dict] = None):
        """
        Initialize the sensor controller
        
        Args:
            i2c_address: I2C address of the sensor
            config: Optional configuration dictionary
        """
        self.i2c_address = i2c_address
        self.config = config or {}
        self._initialized = False
    
    def initialize(self) -> bool:
        """
        Initialize the sensor hardware
        
        Returns:
            bool: True if initialization successful
        """
        try:
            # Hardware initialization logic
            logger.info(f"Initializing sensor at address 0x{self.i2c_address:02x}")
            # ... hardware setup code ...
            self._initialized = True
            return True
        except Exception as e:
            logger.error(f"Failed to initialize sensor: {e}")
            return False
    
    def read_data(self) -> Optional[Dict[str, float]]:
        """
        Read data from the sensor
        
        Returns:
            Dictionary with sensor readings or None if failed
        """
        if not self._initialized:
            logger.warning("Sensor not initialized")
            return None
        
        try:
            # Read sensor data
            data = {
                'temperature': 25.0,  # Example reading
                'humidity': 60.0,     # Example reading
                'timestamp': time.time()
            }
            return data
        except Exception as e:
            logger.error(f"Failed to read sensor data: {e}")
            return None
    
    def cleanup(self):
        """Clean up sensor resources"""
        if self._initialized:
            logger.info("Cleaning up sensor controller")
            # ... cleanup code ...
            self._initialized = False
```

#### Step 2: Create Semantic Kernel Plugin
```python
# src/aibot/plugins/new_sensor_plugin.py
from semantic_kernel import kernel_function
from typing import Annotated
import json
import logging

logger = logging.getLogger(__name__)

class NewSensorPlugin:
    """
    Semantic Kernel plugin for new sensor
    
    This plugin exposes sensor functionality to AI agents
    through natural language commands.
    """
    
    def __init__(self, sensor_controller):
        """
        Initialize the sensor plugin
        
        Args:
            sensor_controller: Instance of NewSensorController
        """
        self.sensor_controller = sensor_controller
    
    @kernel_function(
        description="Read current sensor data including temperature and humidity",
        name="read_sensor_data"
    )
    async def read_sensor_data(self) -> Annotated[str, "Current sensor readings in JSON format"]:
        """
        Get current sensor readings
        
        Returns:
            JSON string with current sensor data
        """
        try:
            data = self.sensor_controller.read_data()
            if data:
                return json.dumps({
                    "success": True,
                    "data": data,
                    "message": f"Temperature: {data['temperature']}°C, Humidity: {data['humidity']}%"
                })
            else:
                return json.dumps({
                    "success": False,
                    "error": "Failed to read sensor data",
                    "message": "Sensor data unavailable"
                })
        except Exception as e:
            logger.error(f"Error reading sensor data: {e}")
            return json.dumps({
                "success": False,
                "error": str(e),
                "message": "Sensor read operation failed"
            })
    
    @kernel_function(
        description="Check if sensor readings are within normal ranges",
        name="check_sensor_status"
    )
    async def check_sensor_status(
        self,
        temp_min: Annotated[float, "Minimum acceptable temperature"] = 20.0,
        temp_max: Annotated[float, "Maximum acceptable temperature"] = 30.0,
        humidity_min: Annotated[float, "Minimum acceptable humidity"] = 40.0,
        humidity_max: Annotated[float, "Maximum acceptable humidity"] = 70.0
    ) -> Annotated[str, "Sensor status report"]:
        """
        Check if sensor readings are within acceptable ranges
        
        Args:
            temp_min: Minimum acceptable temperature
            temp_max: Maximum acceptable temperature  
            humidity_min: Minimum acceptable humidity
            humidity_max: Maximum acceptable humidity
            
        Returns:
            Status report with warnings if needed
        """
        try:
            data = self.sensor_controller.read_data()
            if not data:
                return "Unable to check sensor status - no data available"
            
            temp = data['temperature']
            humidity = data['humidity']
            
            warnings = []
            
            if temp < temp_min:
                warnings.append(f"Temperature too low: {temp}°C (min: {temp_min}°C)")
            elif temp > temp_max:
                warnings.append(f"Temperature too high: {temp}°C (max: {temp_max}°C)")
            
            if humidity < humidity_min:
                warnings.append(f"Humidity too low: {humidity}% (min: {humidity_min}%)")
            elif humidity > humidity_max:
                warnings.append(f"Humidity too high: {humidity}% (max: {humidity_max}%)")
            
            if warnings:
                return f"Sensor warnings detected: {'; '.join(warnings)}"
            else:
                return f"All sensor readings normal - Temperature: {temp}°C, Humidity: {humidity}%"
                
        except Exception as e:
            logger.error(f"Error checking sensor status: {e}")
            return f"Failed to check sensor status: {str(e)}"
```

#### Step 3: Update Configuration
```python
# In config/aibot_config.py, add new configuration section
# =============================================================================
# NEW SENSOR CONFIGURATION
# =============================================================================
NEW_SENSOR_CONFIG = {
    "i2c_address": 0x48,
    "update_interval": 5.0,
    "calibration_offset": {
        "temperature": 0.0,
        "humidity": 0.0
    }
}
```

#### Step 4: Integrate with Agent
```python
# In src/aibot/agents/aibot_agent.py, add initialization
async def initialize(self) -> bool:
    """Initialize agent with all plugins"""
    try:
        # ... existing initialization ...
        
        # Initialize new sensor
        from ..hardware.new_sensor_controller import NewSensorController
        from ..plugins.new_sensor_plugin import NewSensorPlugin
        
        sensor_config = self.config_manager.get_config().new_sensor_config
        self.sensor_controller = NewSensorController(
            i2c_address=sensor_config["i2c_address"],
            config=sensor_config
        )
        
        if not self.sensor_controller.initialize():
            logger.warning("New sensor initialization failed")
        
        # Register plugin with kernel
        self.sensor_plugin = NewSensorPlugin(self.sensor_controller)
        self.kernel.add_plugin(self.sensor_plugin, plugin_name="sensor")
        
        logger.info("New sensor plugin registered successfully")
        return True
        
    except Exception as e:
        logger.error(f"Failed to initialize agent: {e}")
        return False
```

### Adding New Command Types

#### Natural Language to Function Mapping
```python
# Update agent prompts to include new capabilities
ENHANCED_PROMPT = """
You are an intelligent robot assistant. You can control:

SENSOR OPERATIONS:
- read_sensor_data(): Get current temperature and humidity
- check_sensor_status(): Verify readings are within normal ranges

Examples:
"check the temperature" → CALL_FUNCTION:read_sensor_data
"is everything normal?" → CALL_FUNCTION:check_sensor_status
"check if humidity is ok" → CALL_FUNCTION:check_sensor_status;humidity_min=45;humidity_max=65
"""
```

## � AI Agent Development

### Prompt Agent Architecture

The **PromptAgent** provides intelligent command analysis and classification using Azure OpenAI, enabling sophisticated command understanding and automatic instruction generation.

#### Key Components

```python
from src.aibot.agents.prompt_agent import PromptAgent, CommandType

# Command classification types
CommandType.TRACK_FIND_OBJECT = "track_find_object"  # Object tracking & finding
CommandType.DROP_OBJECT = "drop_object"              # Object dropping & placement
CommandType.UNKNOWN = "unknown"                      # Unrecognized commands
```

#### Integration with Main Agent

The PromptAgent is automatically integrated into the AiBot agent workflow:

```python
# In aibot_agent.py initialization
async def initialize(self) -> bool:
    # ... existing initialization ...
    
    # Initialize Prompt Agent if Azure OpenAI is configured
    if azure_openai_endpoint and azure_openai_api_key:
        prompt_agent_config = {
            "azure_openai_endpoint": azure_openai_endpoint,
            "azure_openai_api_key": azure_openai_api_key,
            "azure_openai_deployment_name": azure_openai_deployment_name,
            "azure_openai_api_version": azure_openai_api_version
        }
        self.prompt_agent = PromptAgent(**prompt_agent_config)
        prompt_init_success = await self.prompt_agent.initialize()
        
        if not prompt_init_success:
            logger.warning("Prompt Agent initialization failed")
            self.prompt_agent = None
```

#### Command Processing Workflow

```python
# Automatic command analysis in process_message
async def process_message(self, user_input: str) -> str:
    command_analysis = None
    
    # Step 1: Analyze command using Prompt Agent
    if self.prompt_agent:
        try:
            command_analysis = await self.prompt_agent.get_command_analysis(user_input)
            
            if command_analysis.get("success", False):
                command_type = command_analysis.get("command_type", CommandType.UNKNOWN.value)
                target_object = command_analysis.get("target_object", "unknown")
                
                # Step 2: Use AI-generated instructions for known command types
                if command_type != CommandType.UNKNOWN.value and "agent_prompt" in command_analysis:
                    user_input = command_analysis["agent_prompt"]
    
    # Step 3: Process with Semantic Kernel as usual
    response = await self.semantic_kernel_agent.invoke(user_input)
    return response
```

### Developing Custom Command Analysis

#### Extending Command Types

To add new command types, modify the `CommandType` enum and update the AI instructions:

```python
# In prompt_agent.py - extend CommandType enum
class CommandType(Enum):
    TRACK_FIND_OBJECT = "track_find_object"
    DROP_OBJECT = "drop_object"
    NAVIGATE_TO = "navigate_to"          # New: Navigation commands
    INSPECT_OBJECT = "inspect_object"    # New: Object inspection
    UNKNOWN = "unknown"

# Update AI instructions in the ChatCompletionAgent
instructions = """
COMMAND TYPES TO IDENTIFY:
1. TRACK_FIND_OBJECT: Finding, searching, tracking objects
2. DROP_OBJECT: Dropping, releasing, placing objects  
3. NAVIGATE_TO: Navigation and movement to specific locations
4. INSPECT_OBJECT: Detailed object analysis and inspection
5. UNKNOWN: Unrecognized commands

NAVIGATE_TO Commands:
- Examples: "Go to kitchen", "Move to corner", "Navigate to charging station"
- Keywords: go, move, navigate, travel, head, proceed

INSPECT_OBJECT Commands:
- Examples: "Examine the box", "Analyze this item", "Inspect the surface"
- Keywords: examine, analyze, inspect, study, investigate, check details
"""
```

#### Custom Instruction Generation

Develop specialized instruction templates for different command types:

```python
# Add custom instruction generation logic
async def generate_custom_instructions(self, command_type: str, target_object: str) -> str:
    """Generate specialized instructions based on command type and target"""
    
    if command_type == CommandType.NAVIGATE_TO.value:
        return f"""Your task is to navigate to {target_object}. First, scan the environment 
        using the camera to identify the target location. Plan the optimal path avoiding 
        obstacles. Move in small increments of 30cm, checking for obstacles before each 
        movement. Use ultrasonic sensor for distance measurement. Stop when you reach 
        within 50cm of {target_object}. Confirm arrival by taking a photo."""
    
    elif command_type == CommandType.INSPECT_OBJECT.value:
        return f"""Your task is to inspect {target_object}. Position the camera for optimal 
        viewing angle. Capture high-resolution images from multiple angles. Use object 
        detection to identify features and characteristics. Measure distance using ultrasonic 
        sensor. Generate detailed analysis report including size, color, shape, and any 
        distinguishing features of {target_object}."""
    
    # ... additional custom instructions
```

#### Testing Prompt Agent Integration

```python
# test_prompt_agent_integration.py
import asyncio
from src.aibot.agents.prompt_agent import PromptAgent, CommandType

async def test_command_analysis():
    """Test prompt agent command analysis functionality"""
    
    # Initialize with test configuration
    config = {
        "azure_openai_endpoint": "test-endpoint",
        "azure_openai_api_key": "test-key",
        "azure_openai_deployment_name": "gpt-4o-mini"
    }
    
    agent = PromptAgent(**config)
    await agent.initialize()
    
    # Test different command types
    test_commands = [
        "Find the red ball",           # Should be TRACK_FIND_OBJECT
        "Drop the item carefully",     # Should be DROP_OBJECT  
        "Move forward slowly",         # Should be UNKNOWN
        "Search for the bottle"        # Should be TRACK_FIND_OBJECT
    ]
    
    for command in test_commands:
        result = await agent.get_command_analysis(command)
        print(f"Command: '{command}'")
        print(f"Type: {result.get('command_type')}")
        print(f"Object: {result.get('target_object')}")
        print(f"Confidence: {result.get('confidence')}")
        print(f"Instructions: {result.get('agent_prompt', 'N/A')[:100]}...")
        print("-" * 80)

# Run test
asyncio.run(test_command_analysis())
```

### Advanced Prompt Engineering

#### Optimizing AI Instructions

```python
# Fine-tune the AI prompt for better accuracy
OPTIMIZED_INSTRUCTIONS = """
You are a specialized command classifier for a Raspberry Pi 5 robot with:
- 4-wheel mecanum drive system
- Pan-tilt camera with object detection
- Ultrasonic sensors for distance measurement
- Object manipulation capabilities

CLASSIFICATION GUIDELINES:
- Prioritize safety in all generated instructions
- Include specific hardware constraints (speed limits, distance thresholds)
- Generate step-by-step executable instructions
- Include error handling and fallback procedures
- Consider robot capabilities and limitations

RESPONSE OPTIMIZATION:
- Use precise, technical language for robot instructions
- Include numerical parameters (speeds, distances, angles)
- Specify safety checks before each action
- Provide clear success/failure criteria
"""
```

#### Batch Analysis for Performance

```python
async def analyze_command_batch(self, commands: list) -> dict:
    """Optimize batch processing for multiple commands"""
    
    # Process commands in parallel with controlled concurrency
    semaphore = asyncio.Semaphore(3)  # Limit concurrent requests
    
    async def analyze_single(command):
        async with semaphore:
            return await self.get_command_analysis(command)
    
    tasks = [analyze_single(cmd) for cmd in commands]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    
    return dict(zip(commands, results))
```

## �🧪 Testing Framework

### Test Structure

# Available test files in root directory:
```
test_bot_movement.py         # Movement system testing
test_camera_controller.py    # Camera and servo testing  
test_ultrasonic_sensor.py    # Ultrasonic sensor testing
```

### Writing Effective Tests

#### Unit Test Example
```python
# test_movement_controller.py (example)
import pytest
from unittest.mock import Mock, patch, MagicMock
from src.aibot.hardware.movement_controller import MovementController

class TestMovementController:
    @pytest.fixture
    def motor_config(self):
        """Standard motor configuration for testing"""
        return {
            "front_right": {"channel": 15, "in1": 14, "in2": 13},
            "front_left":  {"channel": 4,  "in1": 5,  "in2": 6},
            "rear_right":  {"channel": 10, "in1": 12, "in2": 11},
            "rear_left":   {"channel": 9,  "in1": 7,  "in2": 8},
        }
    
    @pytest.fixture
    def mock_pca9685(self):
        """Mock PCA9685 controller"""
        with patch('src.aibot.hardware.movement_controller.PCA9685Controller') as mock:
            mock_instance = Mock()
            mock.return_value = mock_instance
            yield mock_instance
    
    @pytest.fixture
    def controller(self, motor_config, mock_pca9685):
        """Create movement controller with mocked hardware"""
        return MovementController(
            motor_config=motor_config,
            pca9685_address=0x40,
            pca9685_frequency=50
        )
    
    def test_initialization(self, controller, motor_config):
        """Test controller initialization"""
        assert controller.motor_config == motor_config
        assert controller.pca9685_address == 0x40
        assert controller.pca9685_frequency == 50
    
    def test_move_forward(self, controller, mock_pca9685):
        """Test forward movement"""
        controller.move_forward(speed=50, duration=1.0)
        
        # Verify PCA9685 calls were made
        assert mock_pca9685.set_pwm.called
        call_count = mock_pca9685.set_pwm.call_count
        assert call_count > 0  # Should have called set_pwm for motor control
    
    def test_emergency_stop(self, controller, mock_pca9685):
        """Test emergency stop functionality"""
        controller.emergency_stop()
        
        # Verify all motors were stopped
        assert mock_pca9685.set_pwm.called
        # Check that PWM was set to 0 for all motor channels
        calls = mock_pca9685.set_pwm.call_args_list
        for call in calls:
            args, kwargs = call
            if len(args) >= 3:  # channel, on, off
                assert args[2] == 0  # PWM off value should be 0
```

#### Integration Test Example
```python
# test_agent_plugin_integration.py (example)
import pytest
from src.aibot.agents.aibot_agent import AIBotAgent
from src.aibot.core.config import ConfigManager

@pytest.mark.integration
class TestAgentPluginIntegration:
    @pytest.fixture
    async def agent(self):
        """Create real agent instance for integration testing"""
        config_manager = ConfigManager()
        agent = AIBotAgent(config_manager.get_config())
        
        # Initialize with test configuration
        success = await agent.initialize()
        assert success, "Agent initialization failed"
        
        yield agent
        
        # Cleanup
        await agent.cleanup()
    
    @pytest.mark.asyncio
    async def test_movement_command_processing(self, agent):
        """Test complete command processing pipeline"""
        # Test command that should trigger movement plugin
        response = await agent.process_command("move forward slowly")
        
        # Verify response indicates successful processing
        assert "move" in response.lower() or "forward" in response.lower()
        # Add more specific assertions based on expected response format
    
    @pytest.mark.asyncio
    async def test_plugin_function_availability(self, agent):
        """Test that all expected plugins are available to the kernel"""
        # Get list of available functions from kernel
        plugins = agent.kernel.plugins
        
        # Verify expected plugins are registered
        expected_plugins = ["movement", "camera", "detection"]
        for plugin_name in expected_plugins:
            assert plugin_name in plugins, f"Plugin {plugin_name} not found"
```

#### Hardware Test Example
```python
# test_i2c_devices.py (example)
import pytest
from src.aibot.hardware.pca9685_controller import PCA9685Controller
from src.aibot.hardware.mpu6050_controller import MPU6050Controller

@pytest.mark.hardware
class TestI2CDevices:
    def test_pca9685_detection(self):
        """Test PCA9685 device detection on I2C bus"""
        try:
            controller = PCA9685Controller(i2c_address=0x40, frequency=50)
            assert controller.pca is not None, "PCA9685 not detected at 0x40"
        except Exception as e:
            pytest.skip(f"PCA9685 hardware not available: {e}")
    
    def test_mpu6050_detection(self):
        """Test MPU6050 device detection on I2C bus"""
        try:
            controller = MPU6050Controller()
            data = controller.read_gyroscope_data()
            assert data is not None, "Failed to read MPU6050 data"
            assert 'x' in data and 'y' in data and 'z' in data
        except Exception as e:
            pytest.skip(f"MPU6050 hardware not available: {e}")
```

### Running Tests

```bash
# Run all tests
python -m pytest

# Run specific test categories
# Run hardware tests
python test_bot_movement.py
python test_camera_controller.py  
python test_ultrasonic_sensor.py

# Run with verbose output for debugging
python test_bot_movement.py --verbose
```

## 🔍 Debugging & Troubleshooting

### Debugging Tools

#### Logger Configuration
```python
# Enhanced logging configuration for development
import logging
import sys

def setup_development_logging():
    """Configure detailed logging for development"""
    
    # Create formatter with more details
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    
    # Console handler with DEBUG level
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.DEBUG)
    console_handler.setFormatter(formatter)
    
    # File handler for persistent logs
    file_handler = logging.FileHandler('/tmp/aibot_debug.log')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    
    # Configure root logger
    logging.basicConfig(
        level=logging.DEBUG,
        handlers=[console_handler, file_handler]
    )
    
    # Set specific logger levels
    logging.getLogger('websockets').setLevel(logging.WARNING)
    logging.getLogger('asyncio').setLevel(logging.WARNING)

# Use in development
if __name__ == "__main__":
    setup_development_logging()
```

#### Hardware Debugging
```python
# Hardware diagnostic utility
class HardwareDebugger:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def check_i2c_devices(self):
        """Check all I2C devices on the bus"""
        try:
            import subprocess
            result = subprocess.run(['i2cdetect', '-y', '1'], 
                                  capture_output=True, text=True)
            self.logger.info(f"I2C scan result:\n{result.stdout}")
            return result.stdout
        except Exception as e:
            self.logger.error(f"I2C scan failed: {e}")
            return None
    
    def test_gpio_pins(self, pins: list):
        """Test GPIO pin accessibility"""
        results = {}
        for pin in pins:
            try:
                # Test pin access without affecting hardware
                with open(f'/sys/class/gpio/gpio{pin}/direction', 'r') as f:
                    direction = f.read().strip()
                results[pin] = f"accessible ({direction})"
            except Exception as e:
                results[pin] = f"error: {e}"
        
        self.logger.info(f"GPIO pin test results: {results}")
        return results
    
    def check_system_resources(self):
        """Check system resources and performance"""
        import psutil
        
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')
        
        info = {
            'cpu_percent': cpu_percent,
            'memory_percent': memory.percent,
            'memory_available_mb': memory.available // 1024 // 1024,
            'disk_free_gb': disk.free // 1024 // 1024 // 1024
        }
        
        self.logger.info(f"System resources: {info}")
        return info
```

### Common Debugging Scenarios

#### 1. Plugin Not Working
```python
# Debug plugin registration and function calling
def debug_plugin_system(kernel):
    """Debug Semantic Kernel plugin system"""
    
    # List all registered plugins
    print("Registered plugins:")
    for plugin_name, plugin in kernel.plugins.items():
        print(f"  {plugin_name}: {type(plugin)}")
        
        # List functions in each plugin
        for func_name, func in plugin.functions.items():
            print(f"    {func_name}: {func.description}")
    
    # Test function invocation
    try:
        result = kernel.invoke_function(
            plugin_name="movement", 
            function_name="get_movement_status"
        )
        print(f"Test function result: {result}")
    except Exception as e:
        print(f"Function invocation failed: {e}")
```

#### 2. Hardware Communication Issues
```python
# Debug I2C communication
def debug_i2c_communication(address: int):
    """Debug I2C device communication"""
    try:
        import smbus
        bus = smbus.SMBus(1)
        
        # Try to read from device
        try:
            data = bus.read_byte(address)
            print(f"Device at 0x{address:02x} responded with: 0x{data:02x}")
            return True
        except OSError as e:
            print(f"Device at 0x{address:02x} not responding: {e}")
            return False
            
    except ImportError:
        print("smbus library not available")
        return False
```

#### 3. Configuration Issues
```python
# Debug configuration loading
def debug_configuration():
    """Debug configuration system"""
    from src.aibot.core.config import ConfigManager
    
    try:
        config_manager = ConfigManager()
        config = config_manager.get_config()
        
        print("Configuration loaded successfully:")
        print(f"  Orchestrator URL: {config.orchestrator_url}")
        print(f"  Agent ID: {config.agent_id}")
        print(f"  Motor config: {config.motor_config}")
        print(f"  Servo config: {config.camera_servo_config}")
        
        # Validate configuration
        validation_result = config_manager.validate_config()
        print(f"Configuration validation: {validation_result}")
        
    except Exception as e:
        print(f"Configuration error: {e}")
        import traceback
        traceback.print_exc()
```

## 📊 Performance Optimization

### Profiling & Monitoring

#### Performance Profiler
```python
# Performance monitoring utility
import time
import functools
import logging
from typing import Dict, List

class PerformanceMonitor:
    def __init__(self):
        self.metrics: Dict[str, List[float]] = {}
        self.logger = logging.getLogger(__name__)
    
    def measure_time(self, func_name: str = None):
        """Decorator to measure function execution time"""
        def decorator(func):
            @functools.wraps(func)
            async def async_wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = await func(*args, **kwargs)
                    return result
                finally:
                    execution_time = time.time() - start_time
                    name = func_name or f"{func.__module__}.{func.__name__}"
                    self.record_metric(name, execution_time)
                    
            @functools.wraps(func)
            def sync_wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    return result
                finally:
                    execution_time = time.time() - start_time
                    name = func_name or f"{func.__module__}.{func.__name__}"
                    self.record_metric(name, execution_time)
            
            return async_wrapper if asyncio.iscoroutinefunction(func) else sync_wrapper
        return decorator
    
    def record_metric(self, name: str, value: float):
        """Record a performance metric"""
        if name not in self.metrics:
            self.metrics[name] = []
        self.metrics[name].append(value)
        
        # Log slow operations
        if value > 1.0:  # Operations taking more than 1 second
            self.logger.warning(f"Slow operation detected: {name} took {value:.2f}s")
    
    def get_statistics(self) -> Dict[str, Dict[str, float]]:
        """Get performance statistics"""
        stats = {}
        for name, values in self.metrics.items():
            if values:
                stats[name] = {
                    'count': len(values),
                    'total': sum(values),
                    'average': sum(values) / len(values),
                    'min': min(values),
                    'max': max(values)
                }
        return stats
    
    def reset_metrics(self):
        """Reset all metrics"""
        self.metrics.clear()

# Global performance monitor instance
perf_monitor = PerformanceMonitor()

# Usage examples
@perf_monitor.measure_time("llm_processing")
async def process_llm_command(self, command: str):
    # LLM processing code
    pass

@perf_monitor.measure_time("hardware_operation")
def control_hardware(self, action: str):
    # Hardware control code
    pass
```

### Optimization Strategies

#### 1. Async Hardware Operations
```python
# Optimize hardware operations with async patterns
import asyncio
from concurrent.futures import ThreadPoolExecutor

class OptimizedHardwareController:
    def __init__(self):
        self._executor = ThreadPoolExecutor(max_workers=4)
    
    async def async_hardware_operation(self, operation, *args, **kwargs):
        """Run hardware operation in thread pool"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(self._executor, operation, *args, **kwargs)
    
    async def parallel_motor_control(self, motor_commands: List[Dict]):
        """Control multiple motors in parallel"""
        tasks = []
        for command in motor_commands:
            task = self.async_hardware_operation(
                self._control_single_motor,
                command['motor'],
                command['speed'],
                command['direction']
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results
```

#### 2. Response Caching
```python
# Cache LLM responses for common commands
from functools import lru_cache
import hashlib

class ResponseCache:
    def __init__(self, max_size: int = 1000):
        self.cache = {}
        self.access_times = {}
        self.max_size = max_size
    
    def _hash_input(self, input_text: str) -> str:
        """Create hash of input for cache key"""
        return hashlib.md5(input_text.lower().encode()).hexdigest()
    
    def get(self, input_text: str) -> Optional[str]:
        """Get cached response"""
        key = self._hash_input(input_text)
        if key in self.cache:
            self.access_times[key] = time.time()
            return self.cache[key]
        return None
    
    def set(self, input_text: str, response: str):
        """Cache response"""
        if len(self.cache) >= self.max_size:
            # Remove least recently used
            oldest_key = min(self.access_times.keys(), 
                           key=lambda k: self.access_times[k])
            del self.cache[oldest_key]
            del self.access_times[oldest_key]
        
        key = self._hash_input(input_text)
        self.cache[key] = response
        self.access_times[key] = time.time()
    
    def clear(self):
        """Clear cache"""
        self.cache.clear()
        self.access_times.clear()
```

## 🚀 Advanced Development Topics

### Custom Hardware Drivers

#### I2C Device Driver Template
```python
# Template for creating custom I2C device drivers
import logging
import time
from typing import Optional, Dict, Any, Union

logger = logging.getLogger(__name__)

class CustomI2CDevice:
    """
    Template for custom I2C device drivers
    
    Follow this pattern when creating new hardware controllers
    """
    
    # Device constants
    DEFAULT_ADDRESS = 0x48
    DEVICE_ID_REGISTER = 0x00
    EXPECTED_DEVICE_ID = 0x12
    
    # Register addresses (customize for your device)
    REGISTERS = {
        'CONFIG': 0x01,
        'DATA_HIGH': 0x02,
        'DATA_LOW': 0x03,
        'STATUS': 0x04
    }
    
    def __init__(self, address: int = DEFAULT_ADDRESS, bus_number: int = 1):
        """
        Initialize I2C device
        
        Args:
            address: I2C device address
            bus_number: I2C bus number (usually 1 on Raspberry Pi)
        """
        self.address = address
        self.bus_number = bus_number
        self._bus = None
        self._initialized = False
    
    def _init_bus(self) -> bool:
        """Initialize I2C bus connection"""
        try:
            import smbus
            self._bus = smbus.SMBus(self.bus_number)
            return True
        except ImportError:
            logger.error("smbus library not available")
            return False
        except Exception as e:
            logger.error(f"Failed to initialize I2C bus: {e}")
            return False
    
    def initialize(self) -> bool:
        """
        Initialize device and verify communication
        
        Returns:
            bool: True if initialization successful
        """
        if not self._init_bus():
            return False
        
        try:
            # Verify device ID
            device_id = self._read_register(self.REGISTERS['DEVICE_ID'])
            if device_id != self.EXPECTED_DEVICE_ID:
                logger.error(f"Unexpected device ID: 0x{device_id:02x}")
                return False
            
            # Configure device
            self._write_register(self.REGISTERS['CONFIG'], 0x00)  # Default config
            
            self._initialized = True
            logger.info(f"Device initialized at address 0x{self.address:02x}")
            return True
            
        except Exception as e:
            logger.error(f"Device initialization failed: {e}")
            return False
    
    def _read_register(self, register: int) -> int:
        """Read single byte from register"""
        if not self._bus:
            raise RuntimeError("I2C bus not initialized")
        return self._bus.read_byte_data(self.address, register)
    
    def _write_register(self, register: int, value: int):
        """Write single byte to register"""
        if not self._bus:
            raise RuntimeError("I2C bus not initialized")
        self._bus.write_byte_data(self.address, register, value)
    
    def _read_word(self, register: int) -> int:
        """Read 16-bit word from register"""
        if not self._bus:
            raise RuntimeError("I2C bus not initialized")
        return self._bus.read_word_data(self.address, register)
    
    def read_data(self) -> Optional[Dict[str, Any]]:
        """
        Read data from device
        
        Returns:
            Dictionary with device data or None if failed
        """
        if not self._initialized:
            logger.warning("Device not initialized")
            return None
        
        try:
            # Read data registers
            high_byte = self._read_register(self.REGISTERS['DATA_HIGH'])
            low_byte = self._read_register(self.REGISTERS['DATA_LOW'])
            
            # Combine bytes (adjust based on device specification)
            raw_value = (high_byte << 8) | low_byte
            
            # Convert to meaningful units (customize for your device)
            converted_value = self._convert_raw_value(raw_value)
            
            return {
                'raw_value': raw_value,
                'converted_value': converted_value,
                'timestamp': time.time()
            }
            
        except Exception as e:
            logger.error(f"Failed to read device data: {e}")
            return None
    
    def _convert_raw_value(self, raw_value: int) -> float:
        """
        Convert raw device value to meaningful units
        
        Override this method for device-specific conversions
        """
        # Example: linear conversion
        return raw_value * 0.1  # Customize based on device specs
    
    def write_configuration(self, config: Dict[str, Any]) -> bool:
        """
        Write configuration to device
        
        Args:
            config: Configuration dictionary
            
        Returns:
            bool: True if successful
        """
        if not self._initialized:
            logger.warning("Device not initialized")
            return False
        
        try:
            # Example configuration writing
            if 'mode' in config:
                mode_value = config['mode']
                self._write_register(self.REGISTERS['CONFIG'], mode_value)
            
            logger.info("Device configuration updated")
            return True
            
        except Exception as e:
            logger.error(f"Failed to write configuration: {e}")
            return False
    
    def cleanup(self):
        """Clean up device resources"""
        if self._bus:
            try:
                # Reset device to default state
                self._write_register(self.REGISTERS['CONFIG'], 0x00)
            except Exception as e:
                logger.error(f"Error during cleanup: {e}")
            finally:
                self._bus = None
                self._initialized = False
                logger.info("Device cleanup completed")
```

This comprehensive development guide provides the foundation for extending AiBot with new features, maintaining code quality, and building robust robotics applications. The modular architecture and well-defined patterns make it easy to add new capabilities while maintaining system reliability and performance.
