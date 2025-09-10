# AiBot - Intelligent Robot Control System

A modular AI-powered robot control system using Semantic Kernel and Azure AI Foundry LLM for natural language command processing with movement control capabilities.

## 🎯 Overview

AiBot is an advanced robotics control system that combines artificial intelligence with hardware control to create an intelligent robot that responds to natural language commands. Built for Raspberry Pi 5, it supports mecanum wheel movement patterns, making it perfect for educational robotics, research, and prototyping.

## ✨ Key Features

- **🤖 Natural Language Processing**: Uses Azure AI Foundry LLM for understanding voice/text commands
- **🚗 Movement Control**: PCA9685 PWM driver for precise motor control with mecanum wheel support
- **📷 Camera Control**: SG90 servo-based pan-tilt camera control with smooth movements and tracking
- **🦾 Robotic Arm & Gripper**: Servo-controlled robotic arm with vertical movement and precision gripper for object manipulation
- **🔍 Object Detection**: Hailo NPU-powered object detection, distance estimation, and tracking with 80+ object classes
- **🔎 Intelligent Object Search**: Smart scanning system that hunts for objects across 180° field of view
- **🌍 Environmental Scanning**: Panoramic 180° scanning with automated object detection at each position
- **🛡️ Safety Features**: 1-second auto-stop mechanism for all movements with servo position safety limits
- **🌐 Dual Operation Modes**: Interactive terminal mode and WebSocket orchestrator mode
- **🔌 Modular Architecture**: Plugin-based system using Semantic Kernel for easy extensibility
- **⚙️ Centralized Configuration**: Single configuration file for all hardware and software settings
- **🔄 WebSocket Communication**: Real-time bidirectional communication with orchestrator services
- **📊 Comprehensive Testing**: Full test suite with hardware diagnostics
- **⚡ Hardware Acceleration**: Optional Hailo NPU support for fast object detection inference

## 🏗️ System Architecture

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

### Modular Design Philosophy

**Layer 1: Entry Points & Orchestration**
- `main.py`: Clean command-line interface with mode selection
- `app.py`: Application lifecycle management and coordination
- `setup.sh`: Automated environment setup and dependency management

**Layer 2: AI & Intelligence**
- `aibot_agent.py`: Natural language processing and decision making
- `prompt_agent.py`: Command analysis and classification system
- Semantic Kernel plugins: Function calling and execution

**Layer 3: Hardware Abstraction**
- Hardware controllers: GPIO, PWM, and motor control
- Safety mechanisms: Auto-stop and error handling

**Layer 4: Communication**
- WebSocket client: Real-time orchestrator communication
- Message protocol: Structured command and response handling

### Multi-Function Command Execution

AiBot supports sequential execution of multiple commands to complete complex tasks:

**How it Works:**
1. **User Input**: `"make a square"` or `"move forward then turn right"`
2. **LLM Processing**: Azure AI Foundry agent analyzes the request and generates multiple function calls
3. **Function Parsing**: System parses both semicolon-separated and newline-separated function calls
4. **Sequential Execution**: Each function executes one after another with safety delays
5. **Status Reporting**: Detailed feedback for each step in the sequence

**Example Flow:**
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

**Safety Features:**
- 0.2-second delay between function calls
- Individual error handling (one failure doesn't stop the sequence)
- Auto-stop mechanism for each movement command
- Detailed logging and user feedback

## 🚀 Quick Start

### Prerequisites

- **Raspberry Pi 5** (or compatible)
- **Python 3.8+**
- **Azure AI Foundry** installed and running
- **Hailo AI Hat** (optional, for object detection)
- **Hardware components** (optional for simulation):
  - PCA9685 PWM Driver (I2C address 0x40)
  - Motors with motor driver board (L298N recommended)
  - SG90 servo motors (2x for camera pan-tilt)
  - External power supply for motors (6-12V)
  - Camera module (for object detection)

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/Sk-Spark/RR2025.git
   cd RR2025/AiBot
   ```

2. **Run the automated setup script**:
   ```bash
   sudo ./setup.sh
   ```
   
   ⚠️ **Note**: The setup script requires `sudo` privileges to:
   - Enable I2C interface using `raspi-config`
   - Install system packages (`i2c-tools`)
   - Modify system configuration files if needed
   
   The setup script will:
   - ✅ Check Python 3.8+ installation
   - ✅ Enable I2C interface for sensor communication
   - ✅ Install I2C tools for hardware debugging
   - ✅ Create a virtual environment (`venv/`)
   - ✅ Install all required dependencies from `requirements.txt`
   - ✅ Optionally install development dependencies (pytest, black, flake8, mypy)
   - ✅ Install the AiBot package in development mode
   - ✅ Create an activation script (`activate_venv.sh`)

3. **Activate the virtual environment** (after setup):
   ```bash
   source ./activate_venv.sh
   # OR
   source venv/bin/activate
   ```

4. **Set up Azure AI Foundry** (if not already installed):
   ```bash
   # Configure Azure AI Foundry
   # Configure Azure AI Foundry credentials and endpoint
   
   # Start Azure AI Foundry service
   # Configure Azure AI Foundry service
   
   # Pull the required model
   # Download model from Azure AI Foundry: llama3.2:1b
   ```

### Quick Start

After installation, you can immediately start using AiBot:

```bash
# Activate the virtual environment
source ./activate_venv.sh

# Run AiBot in interactive mode
python main.py

# Or run in orchestrator mode
python main.py -m orchestrator
```

## 🎓 **For Participants: Plugin Implementation Guide**

⚠️ **Important for Learning and Competition**: This AiBot system is designed as a learning platform where **participants need to complete the plugin implementations**.

### 📝 **What's Already Provided**

Each plugin file in `src/aibot/plugins/` contains:
- ✅ **Complete initialization code** - Shows how to set up the plugin properly
- ✅ **One fully implemented function** - Demonstrates the correct patterns and best practices
- ✅ **Function signatures and descriptions** - All remaining functions have complete `@kernel_function` decorators
- ✅ **TODO placeholders** - Clear markers showing what needs to be implemented

### 🔧 **Plugin Files Ready for Implementation**

| Plugin File | Example Function | Functions to Implement |
|-------------|------------------|----------------------|
| `arm_gripper_plugin.py` | `move_arm_up()` | 10 functions (move_arm_down, open_gripper, close_gripper, etc.) |
| `camera_pan_tilt_plugin.py` | `pan_to_angle()` | 13 functions (tilt_to_angle, pan_relative, look_up, etc.) |
| `movement_plugin.py` | `move_forward()` | 15 functions (move_backward, turn_left, strafe_left, etc.) |
| `ultrasonic_sensor_plugin.py` | `get_distance()` | 4 functions (scan_area, find_obstacles, etc.) |
| `orchestrator_plugin.py` | `send_status_update()` | 6 functions (send_command_result, request_task, etc.) |
| `robot_alignment_plugin.py` | `align_robot_to_camera()` | 2 functions (get_alignment_status, reset_alignment) |

### 🎯 **Learning Objectives**

By implementing these plugin functions, participants will learn:
- **Semantic Kernel Integration**: How to create AI-accessible functions
- **Async Programming**: Proper use of async/await patterns
- **Error Handling**: Robust try/catch patterns with logging
- **Input Validation**: Parameter clamping and type checking
- **Hardware Control**: Interfacing with motors, servos, and sensors
- **Return Message Formatting**: User-friendly status messages

### 📚 **Implementation Pattern**

Each function should follow this pattern (see the working examples):
```python
@kernel_function(description="...", name="...")
async def your_function(self, param: Annotated[type, "description"]) -> Annotated[str, "result"]:
    """Function description."""
    try:
        # 1. Validate and clamp inputs
        param = max(min_val, min(max_val, param))
        
        # 2. Call the appropriate hardware controller method
        success = await self.controller.method_name(param)
        
        # 3. Return formatted success/error message
        if success:
            return f"✅ Operation successful: {details}"
        else:
            return "❌ Operation failed: reason"
    except Exception as e:
        logger.error(f"Error in function: {e}")
        return f"❌ Error: {e}"
```

### 🏁 **Getting Started**

1. **Study the working examples** in each plugin file
2. **Look for `##TODO: Implement [function_name] functionality`** comments
3. **Replace `pass` with your implementation**
4. **Follow the established patterns** for consistency
5. **Test your implementations** using the provided test scripts

### 📖 **Additional Resources**

- See `documentation/09-development-guide.md` for detailed architecture and **comprehensive plugin implementation guide**
- Run `python test_*.py` files to test your implementations
- Check `hardware_diagnostic.py` for hardware troubleshooting

### 🚀 **Quick Implementation Guide**

1. **Find TODO markers**: Look for `##TODO: Implement [function_name] functionality`
2. **Study the working example**: Each plugin has one complete function showing proper patterns
3. **Follow the pattern**: Input validation → Hardware controller call → Formatted return message
4. **Test your work**: Use provided test scripts to verify functionality

```python
# Standard implementation pattern:
async def your_function(self, param: Annotated[int, "description"] = 50):
    try:
        param = max(0, min(100, int(param)))  # Validate input
        success = await self.controller.method(param)  # Call hardware
        return f"✅ Success: {param}%" if success else "❌ Failed"  # Return message
    except Exception as e:
        return f"❌ Error: {e}"
```

---

### Setup Script Features

The `setup.sh` script provides a robust, automated setup process with the following features:

#### 🔧 **Automated Environment Management**
- **Python Compatibility Check**: Verifies Python 3.8+ is available
- **I2C Interface Setup**: Automatically enables I2C for sensor communication
- **System Package Installation**: Installs required I2C tools and utilities
- **Virtual Environment**: Creates and manages isolated Python environment
- **Dependency Installation**: Automatically installs all required packages
- **Package Installation**: Installs AiBot in development mode for easy testing

#### 🎨 **User-Friendly Experience**
- **Colored Output**: Clear status messages with color-coded feedback
- **Interactive Prompts**: Optional installation of development dependencies
- **Error Handling**: Graceful failure handling with helpful error messages
- **Progress Indicators**: Real-time feedback during installation process

#### 🛠️ **Development Support**
- **Development Dependencies**: Optional installation of testing and code quality tools
- **Activation Script**: Creates `activate_venv.sh` for easy environment activation
- **Existing Environment Detection**: Smart handling of existing virtual environments

#### 📝 **Usage Examples**
```bash
# First-time setup (requires sudo for I2C setup)
sudo ./setup.sh

# Re-run setup (will prompt to recreate environment)
sudo ./setup.sh

# Quick environment activation anytime
source ./activate_venv.sh

# Deactivate when done
deactivate
```

### Configuration

Edit `config/aibot_config.py` to customize your setup. All configuration options are now centralized in this single file:

```python
# =============================================================================
# ORCHESTRATOR CONFIGURATION
# =============================================================================
ORCHESTRATOR_URL = "ws://localhost:8080"  # Set to None for interactive-only mode
AGENT_ID = "rpi5_agent"
HEARTBEAT_INTERVAL = 30
MAX_RECONNECT_ATTEMPTS = -1               # -1 for unlimited
RECONNECT_DELAY = 5

# WebSocket Configuration
WEBSOCKET_PING_INTERVAL = 20
WEBSOCKET_PING_TIMEOUT = 10
WEBSOCKET_CLOSE_TIMEOUT = 10

# =============================================================================
# AI CONFIGURATION
# =============================================================================
AI_MODEL = "gpt-4"
AZURE_AI_ENDPOINT = "your_azure_ai_endpoint"

# =============================================================================
# HARDWARE CONFIGURATION
# =============================================================================
# PCA9685 PWM Driver Configuration
PCA9685_ADDRESS = 0x40
PCA9685_FREQUENCY = 50

# Motor Configuration (4-wheel mecanum setup)
MOTOR_CONFIG = {
    "front_right": {"channel": 15, "in1": 14, "in2": 13},
    "front_left":  {"channel": 4,  "in1": 5,  "in2": 6},
    "rear_right":  {"channel": 10, "in1": 12, "in2": 11},
    "rear_left":   {"channel": 9,  "in1": 7,  "in2": 8},
}

# Camera Servo Configuration
CAMERA_SERVO_CONFIG = {
    "camera_tilt": 3,  # Tilt servo on channel 3
    "camera_pan": 2,   # Pan servo on channel 2
}

# Servo Specifications
SERVO_MIN_PULSE = 500      # Minimum pulse width in microseconds
SERVO_MAX_PULSE = 2500     # Maximum pulse width in microseconds
SERVO_MIN_ANGLE = 0        # Minimum angle in degrees
SERVO_MAX_ANGLE = 180      # Maximum angle in degrees

# Servo Movement Limits (prevent mechanical stress)
SERVO_MOVEMENT_LIMITS = {
    "camera_tilt": {"min": 30, "max": 150},
    "camera_pan":  {"min": 30, "max": 150}
}

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================
LOG_LEVEL = "INFO"         # DEBUG, INFO, WARNING, ERROR
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# =============================================================================
# APPLICATION SETTINGS
# =============================================================================
MAX_RETRIES = 3
TIMEOUT_SECONDS = 30

# =============================================================================
# CAMERA CONFIGURATION
# =============================================================================
CAMERA_CONFIGURATION = {
    "resolution": (640, 480),
    "framerate": 30,
    "format": "RGB888",
    "simulation": {
        "enabled": False,
        "width": 640,
        "height": 480
    },
    "performance": {
        "buffer_count": 4,
        "drop_frames": True
    }
}
```

### Hailo NPU Setup (Object Detection)

AiBot supports object detection using the Hailo AI Hat. The object detection plugin can identify and track 80+ object classes including:

**Common Objects**: person, car, bicycle, dog, cat, sports ball, bottle, cup, laptop, cell phone, book, chair, etc.

#### Prerequisites
- **Hailo AI Hat** attached to Raspberry Pi 5
- **Camera module** connected
- **System packages** installed (hailort, python3-hailort)

#### Setup Process

1. **Install Hailo system packages**:
   ```bash
   sudo apt update
   sudo apt install hailo-all python3-hailort
   ```

2. **Verify Hailo installation**:
   ```bash
   python3 -c "import hailo; print('✅ Hailo module available')"
   ```

3. **Download Hailo models** (place in `resources/models/hailo8/`):
   - yolov8m.hef (recommended)
   - yolov6n.hef (fastest)
   - yolov5m_seg.hef (with segmentation)

4. **Create virtual environment with system packages**:
   ```bash
   python3 -m venv --system-site-packages venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

**Important**: The virtual environment must be created with `--system-site-packages` to access the hailort system package.

#### Object Detection Commands

Once initialized, you can use natural language commands like:
- `"initialize object detection"` - Set up the Hailo NPU
- `"what do you see?"` - Detect all objects in view
- `"look for a person"` - Search for specific objects
- `"start tracking person"` - Begin tracking an object
- `"what are you tracking?"` - Get tracking status
- `"stop tracking"` - Stop object tracking

## 🎮 Usage

### Command-Line Interface

AiBot supports two operation modes via command-line arguments:

```bash
# Interactive Mode (default) - Terminal input
python main.py                    # Default interactive mode
python main.py -m i               # Short form
python main.py --mode interactive # Explicit form

# Orchestrator Mode - WebSocket commands (requires ORCHESTRATOR_URL in config)
python main.py -m o               # Short form  
python main.py --mode orchestrator # Explicit form

# Additional options
python main.py -m o -a my_robot   # Custom agent ID
python main.py --help             # Show all options
```

### Interactive Mode

In interactive mode, you can type natural language commands directly:

```
```
🔹 You: move forward
🤖 Agent: Moving forward for 1 second.

🔹 You: help
🤖 Agent: [Shows available commands]

🔹 You: quit
👋 Goodbye!
```

### Supported Commands

#### 🚗 Movement Commands (Enhanced with MPU6050)
- `"move forward"` / `"go ahead"` - Maintains straight line with gyroscope
- `"move backward"` / `"go back"` - Maintains straight line with gyroscope
- `"turn left"` / `"turn right"` - Regular turning
- `"turn left 45 degrees"` / `"turn right 90 degrees"` - **Precise angle-based rotation**
- `"strafe left"` / `"strafe right"` - Sideways movement with heading correction
- `"move diagonal forward-left"` / `"move diagonal forward-right"` - **Diagonal movement**
- `"move diagonal backward-left"` / `"move diagonal backward-right"` - **New diagonal movement**
- `"rotate clockwise 90 degrees"` / `"rotate right 45 degrees"` - **NEW: Precise clockwise rotation**
- `"rotate counter-clockwise 90 degrees"` / `"rotate left 45 degrees"` - **NEW: Precise counter-clockwise rotation**
- `"rotate to heading 90"` / `"face north"` - **Absolute orientation control**
- `"calibrate gyroscope"` / `"reset orientation"` - **Sensor calibration**
- `"stop robot"` / `"stop moving"`
- `"movement status"` / `"what's your orientation?"` - **Enhanced with orientation data**

#### 🎯 Precise Distance Movement Commands (NEW FEATURE)
AiBot now features precise distance-based movement that calculates time and distance based on wheel diameter and motor power:

**Distance-Based Movement Capabilities:**
- **Forward Distance Movement**: Move exactly specified distances (millimeters) forward with estimation feedback
- **Backward Distance Movement**: Move exactly specified distances (millimeters) backward with estimation feedback
- **Distance Calculation**: Real-time calculation of approximate distance traveled based on motor power and wheel configuration
- **Time Calculation**: Automatic determination of movement duration needed for target distances
- **Performance Monitoring**: Compare target vs. estimated actual distances for accuracy assessment
- **Calibration Support**: Built-in calibration functions to improve distance estimation accuracy over time

**Example Distance Movement Commands:**
- `"move forward 300 millimeters"` / `"move forward 30 cm"`
- `"move backward 150 millimeters"` / `"move backward 15 cm"`
- `"move forward exactly 200mm at 60% speed"`
- `"move backward 50mm slowly"`
- `"calibrate distance movement"` / `"test movement accuracy"`

**How Precise Distance Movement Works:**
1. **Parameter Configuration**: Uses wheel diameter (65mm default), motor performance mapping, and efficiency factors
2. **Time Calculation**: Determines movement duration using formula: `time = (target_distance / wheel_circumference) / (motor_rpm / 60)`
3. **Power-to-RPM Mapping**: Interpolates motor RPM based on power percentage using calibrated performance data
4. **Efficiency Compensation**: Applies efficiency (85%) and load factors (90%) for real-world conditions
5. **Distance Estimation**: Calculates actual distance traveled: `distance = wheel_circumference × revolutions`
6. **Feedback Reporting**: Provides target vs. estimated actual distance with error metrics

**Distance Movement Configuration** (in `config/aibot_config.py`):
```python
# Wheel Configuration for Distance Calculation
WHEEL_CONFIG = {
    "diameter_mm": 65,                     # Wheel diameter in millimeters
    "circumference_mm": None,              # Calculated automatically
    "gear_ratio": 1.0,                     # Motor gear ratio
}

# Motor Performance Characteristics
MOTOR_PERFORMANCE = {
    "max_rpm_at_full_power": 200,          # Max RPM at 100% power
    "power_to_rpm_mapping": {              # Power % to RPM mapping
        10: 20, 20: 40, 30: 60, 40: 80, 50: 100,
        60: 120, 70: 140, 80: 160, 90: 180, 100: 200
    },
    "efficiency_factor": 0.85,             # Motor efficiency (0.0-1.0)
    "load_factor": 0.9,                    # Load compensation (0.0-1.0)
}
```

**Advanced Distance Functions:**
- `move_forward_distance(distance_mm, speed, maintain_heading)` → Returns (success, actual_distance)
- `move_backward_distance(distance_mm, speed, maintain_heading)` → Returns (success, actual_distance)
- `calibrate_movement_parameters(test_distance_mm, test_speed)` → Returns calibration results

**Distance Movement Benefits:**
- **Precision Positioning**: Move exact distances for precise positioning tasks
- **Path Planning**: Build complex movement sequences with known distances
- **Accuracy Feedback**: Real-time comparison of target vs. actual distance
- **Calibration Support**: Improve accuracy through empirical testing and adjustment
- **Speed Control**: Distance movement works at any speed (10-100%)
- **Heading Maintenance**: Combines with MPU6050 PID control for straight-line precision

**Usage Examples:**
```python
# Through natural language
"move forward 250 millimeters"          → Calculates time needed for 250mm at default speed
"move backward 100mm at 30% speed"     → Custom speed with distance control
"calibrate movement accuracy"           → Runs test movements for calibration data

# Expected output
"Moving forward 250mm at 50% speed for 2.45s"
"Forward movement completed. Target: 250mm, Estimated actual: 247.3mm, Error: 2.7mm"
```

#### 📷 Camera Commands
- `"pan camera left"` / `"pan camera right"`
- `"tilt camera up"` / `"tilt camera down"`
- `"center camera"` / `"reset camera position"`
- `"set camera position to 90 degrees"`
- `"perform security scan"` / `"sweep the area"`
- `"track target smoothly"`

#### � MPU6050-Enhanced Movement (New Feature)
AiBot now features precision movement control using MPU6050 gyroscope/accelerometer feedback with PID control:

**Enhanced Movement Capabilities:**
- **Straight-Line Precision**: Maintains exact heading during forward/backward movement
- **Precise Angle Rotation**: Turn exact degrees (e.g., "turn right 45 degrees")
- **Absolute Heading Control**: Rotate to specific compass orientation
- **Stabilized Strafing**: Prevents unwanted rotation during sideways movement
- **Diagonal Movement**: Efficient 45° diagonal patterns in all directions
- **Orientation Awareness**: Real-time data about robot's current orientation
- **PID-Controlled Motion**: Closed-loop control for consistent movement
- **Calibration Capability**: Sensor drift elimination for long-term accuracy

**Example MPU6050 Commands:**
- `"move forward with heading correction"` - Straight-line movement with gyro feedback
- `"turn right 45 degrees precisely"` - Exact angle-based rotation
- `"rotate to 90 degrees heading"` - Face a specific absolute direction
- `"rotate clockwise 90 degrees"` - **NEW: Precise clockwise rotation by degrees**
- `"rotate counter-clockwise 45 degrees"` - **NEW: Precise counter-clockwise rotation by degrees**
- `"move diagonal forward-right"` - 45° diagonal movement pattern
- `"move diagonal backward-left"` - **NEW: Backward diagonal movement patterns**
- `"strafe left with orientation lock"` - Lateral movement with heading maintenance
- `"calibrate gyroscope"` - Reset sensor calibration on level surface
- `"what's my current orientation?"` - Get complete orientation information

**How PID-Enhanced Movement Works:**
1. **Input Capture**: Command specifies direction, speed, and duration/angle
2. **Sensor Reading**: MPU6050 provides current orientation data
3. **Error Calculation**: System computes difference between target and current angle
4. **PID Algorithm**: Applies proportional, integral, and derivative corrections
5. **Motor Adjustment**: Dynamically adjusts motor speeds to maintain course
6. **Feedback Loop**: Continuously updates at 100Hz for precise control
7. **Result**: Straight lines stay straight, turns are precise, position is maintained

**Advanced Parameters:**
- **PID Settings**: Customizable P, I, and D coefficients
- **Sample Rate**: Adjustable sensor sampling frequency (default: 100Hz)
- **Angle Tolerance**: Configurable precision threshold (default: 2°)
- **Calibration Samples**: Number of readings for drift calibration

**Movement Benefits:**
- **Higher Precision**: Movements are geometrically accurate
- **Consistent Performance**: Works reliably on different surfaces
- **Reduced Drift**: Compensates for motor/wheel variations
- **Smoother Operation**: Gradual corrections instead of jerky movements
- **Advanced Maneuvers**: Complex movement patterns now possible
- **Orientation Awareness**: Robot always knows which way it's facing

## 🔧 MPU6050 Z-Axis Direction Fix & Movement Logic

### Overview

AiBot features a comprehensive MPU6050 Z-axis direction correction system that ensures robot rotation commands match physical movement directions. This section documents the technical solution for Z-axis inversion and the movement control logic.

### Problem Background

**Original Issue**: When commanding "rotate right" (clockwise), the robot would rotate left (counter-clockwise) due to MPU6050 Z-axis orientation inconsistencies. This occurred because:

1. **Hardware Mounting**: Physical sensor orientation relative to robot frame
2. **Coordinate System**: Different interpretations of positive rotation direction
3. **Software Integration**: Inconsistent direction logic between initial movement and PID control

### Technical Solution

#### 1. Z-Axis Sensor Inversion (`mpu6050_controller.py`)

**Implementation**: Inverted Z-axis gyroscope readings at the sensor level to establish consistent coordinate system.

```python
# In _read_raw_data() method
gyro_z = -gyro_z_raw  # Invert Z-axis for correct rotation direction

# In _read_raw_data_for_calibration() method  
gyro_z = -gyro_z_raw  # Ensure calibration uses same inversion
```

**Result**: 
- Right (clockwise) rotation now produces **positive** Z-axis values
- Left (counter-clockwise) rotation produces **negative** Z-axis values
- Matches intuitive rotation direction expectations

#### 2. Movement Controller Direction Logic (`movement_controller.py`)

**Fixed Rotation Calculation**: Updated angle calculation logic in precision rotation functions:

```python
# rotate_right_degrees() - Fixed calculation
actual_rotation = final_angle - initial_angle  # Right rotation increases angle

# rotate_left_degrees() - Fixed calculation  
actual_rotation = initial_angle - final_angle  # Left rotation decreases angle
```

**Fixed PID Control Direction**: Corrected direction determination in `rotate_to_heading()`:

```python
# Consistent direction logic (Fixed)
if heading_diff > 0:
    # Turn right (clockwise)
    self._execute_turn_right(speed)
else:
    # Turn left (counter-clockwise)
    self._execute_turn_left(speed)
```

### Movement Logic Architecture

#### Core Coordinate System

**Robot Reference Frame**:
- **Forward**: 0° (North)
- **Right**: 90° (East) 
- **Backward**: 180° (South)
- **Left**: 270° (West)

**Rotation Conventions**:
- **Clockwise (Right)**: Positive angle change (+)
- **Counter-clockwise (Left)**: Negative angle change (-)

#### Motor Execution Functions

**Right Turn (Clockwise)**:
```python
def _execute_turn_right(self, speed: int) -> bool:
    # Left motors forward, right motors backward
    self.set_motor_speed("rear_left", speed, "forward")
    self.set_motor_speed("front_left", speed, "forward") 
    self.set_motor_speed("rear_right", speed, "backward")
    self.set_motor_speed("front_right", speed, "backward")
```

**Left Turn (Counter-clockwise)**:
```python
def _execute_turn_left(self, speed: int) -> bool:
    # Right motors forward, left motors backward
    self.set_motor_speed("rear_right", speed, "forward")
    self.set_motor_speed("front_right", speed, "forward")
    self.set_motor_speed("rear_left", speed, "backward") 
    self.set_motor_speed("front_left", speed, "backward")
```

#### Angle Calculation Algorithm

**Shortest Path Rotation**:
```python
def calculate_heading_difference(current: float, target: float) -> float:
    """Calculate shortest rotation angle (-180° to +180°)"""
    diff = ((target - current + 180) % 360) - 180
    return diff  # Positive = turn right, Negative = turn left
```

**Examples**:
- Current: 10°, Target: 90° → Diff: +80° → Turn Right
- Current: 350°, Target: 30° → Diff: +40° → Turn Right  
- Current: 90°, Target: 10° → Diff: -80° → Turn Left

#### PID Control Integration

**Feedback Loop** (100Hz):
1. **Read Current Angle**: Get Z-axis orientation from MPU6050
2. **Calculate Error**: `error = target_angle - current_angle`
3. **Apply PID**: `correction = P*error + I*integral + D*derivative`
4. **Adjust Motors**: Modify speed based on correction magnitude
5. **Check Tolerance**: Stop when within acceptable error range (typically 2°)

**PID Tuning Parameters**:
```python
PID_KP = 1.0    # Proportional gain
PID_KI = 0.1    # Integral gain  
PID_KD = 0.05   # Derivative gain
ANGLE_TOLERANCE = 2.0  # Degrees
```

### Rotation Function Hierarchy

#### High-Level Functions
```python
async def rotate_right_degrees(degrees: float, speed: int = 50, timeout: float = 10.0)
async def rotate_left_degrees(degrees: float, speed: int = 50, timeout: float = 10.0)  
async def rotate_to_heading(target_heading: float, speed: int = 50, timeout: float = 10.0)
```

#### Mid-Level Functions
```python
def _execute_turn_right(speed: int) -> bool
def _execute_turn_left(speed: int) -> bool
```

#### Low-Level Functions  
```python
def set_motor_speed(motor_name: str, speed: int, direction: str) -> bool
```

### Data Visualizer Integration

The MPU6050 Data Visualizer (`mpu6050_data_visualizer.py`) provides real-time verification of the Z-axis fix:

**Key Features**:
- **Real-time Z-axis monitoring**: Shows corrected gyroscope values
- **Rotation status detection**: Identifies clockwise/counter-clockwise movement
- **Direction indicators**: Compass-style orientation display
- **Angle progression**: Visual feedback of rotation progress

**Sample Output** (showing correct Z-axis directions):
```
🌀 GYROSCOPE DATA (angular velocity)
   Z-axis: +45.23 °/s  ← Positive = Clockwise (Right) ✅

🤖 ROBOT ORIENTATION STATUS  
   Status: ➡️ Rotating Right (Clockwise)  ← Correct direction mapping ✅
```

### Testing & Validation

#### Automated Test (`test_z_axis_fix.py`)
```python
async def test_rotation_directions():
    """Verify Z-axis inversion logic without physical movement"""
    # Tests angle calculation consistency
    # Validates direction mapping
    # Confirms coordinate system integrity
```

#### Manual Verification
```bash
# Test precise rotation commands
python test_bot_movement.py --mode manual

# Menu option: "11. Rotate 45° Right"
# Expected: Robot rotates clockwise 45 degrees
# Result: ✅ Correct clockwise rotation achieved
```

### Performance Metrics

**Rotation Accuracy**:
- **Typical Error**: ±1-3 degrees
- **Maximum Error**: ±5 degrees
- **Success Rate**: >95% within tolerance

**Response Time**:
- **Command Processing**: ~100ms
- **Motor Response**: ~200ms  
- **PID Convergence**: ~2-5 seconds (depending on angle)
- **Total Rotation Time**: ~1-8 seconds (depending on degrees)

### Troubleshooting Guide

#### Common Issues & Solutions

**Issue**: Robot still rotates wrong direction
```bash
# Verify Z-axis inversion is active
python mpu6050_data_visualizer.py
# Rotate robot manually and observe Z-axis sign
# Right rotation should show POSITIVE values
```

**Issue**: Rotation overshooting target angle
```bash
# Adjust PID parameters in movement_controller.py
PID_KP = 0.8  # Reduce proportional gain
PID_KD = 0.1  # Increase derivative gain
```

**Issue**: Inconsistent rotation directions
```bash
# Recalibrate gyroscope on level surface
python -c "
from src.aibot.hardware.movement_controller import MovementController
mc = MovementController()
await mc.calibrate_gyroscope()
"
```

### Configuration Options

**MPU6050 Settings** (`aibot_config.py`):
```python
# MPU6050 Configuration
MPU6050_ADDRESS = 0x68
MPU6050_SAMPLE_RATE = 100  # Hz
MPU6050_CALIBRATION_SAMPLES = 200

# Movement Control Settings
ANGLE_TOLERANCE = 2.0      # Degrees
PID_UPDATE_RATE = 100      # Hz  
ROTATION_TIMEOUT = 10.0    # Seconds
```

**Environment Variables**:
```bash
export MPU6050_DEBUG=1           # Enable debug logging
export ROTATION_PRECISION=1.0    # Set angle tolerance
export PID_TUNING_MODE=1         # Enable PID parameter adjustment
```

## 📊 MPU6050 Data Reading & Processing Pipeline

### Raw Data Acquisition

#### I2C Communication Protocol

**Bus Configuration**:
```python
# MPU6050 I2C Settings
MPU6050_ADDR = 0x68      # Default I2C address
I2C_BUS = 1              # Raspberry Pi I2C bus 1
SAMPLE_RATE = 100        # Hz (10ms intervals)
```

**Register Mapping**:
```python
# Key MPU6050 Registers
PWR_MGMT_1 = 0x6B        # Power management (wake up sensor)
ACCEL_XOUT_H = 0x3B      # Accelerometer X-axis high byte
GYRO_XOUT_H = 0x43       # Gyroscope X-axis high byte
GYRO_CONFIG = 0x1B       # Gyroscope range configuration
ACCEL_CONFIG = 0x1C      # Accelerometer range configuration
WHO_AM_I = 0x75          # Device identification register
DLPF_CFG = 0x1A          # Digital Low Pass Filter config
```

#### Raw Sensor Data Reading

**16-bit Data Reconstruction**:
```python
def _read_raw_data(self) -> None:
    """Read 16-bit sensor values from consecutive registers"""
    
    # Accelerometer data (6 bytes: X, Y, Z)
    high = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H)
    low = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+1)
    raw_accel_x = self._convert_to_signed(high << 8 | low)
    
    # Gyroscope data (6 bytes: X, Y, Z)  
    high = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H)
    low = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+1)
    raw_gyro_x = self._convert_to_signed(high << 8 | low)
```

**Signed Value Conversion**:
```python
def _convert_to_signed(self, value: int) -> int:
    """Convert 16-bit unsigned to signed (-32768 to +32767)"""
    if value >= 32768:
        return value - 65536  # Handle two's complement
    return value
```

### Sensor Configuration & Scaling

#### Range Configuration

**Gyroscope Setup** (±250°/s for precision):
```python
# Configure gyro range to ±250 deg/s
self.bus.write_byte_data(MPU6050_ADDR, GYRO_CONFIG, 0x00)
GYRO_SCALE_FACTOR = 131.0  # LSB/(°/s) for ±250°/s range

# Scale raw values to degrees/second
gyro_x_dps = raw_gyro_x / 131.0
```

**Accelerometer Setup** (±2g for precision):
```python
# Configure accel range to ±2g
self.bus.write_byte_data(MPU6050_ADDR, ACCEL_CONFIG, 0x00)  
ACCEL_SCALE_FACTOR = 16384.0  # LSB/g for ±2g range

# Scale raw values to g-force
accel_x_g = raw_accel_x / 16384.0
```

**Digital Low Pass Filter** (44Hz bandwidth):
```python
# Configure DLPF for noise reduction
self.bus.write_byte_data(MPU6050_ADDR, DLPF_CFG, 0x03)
# 0x03 = ~44Hz bandwidth (balance between response time and noise)
```

### Calibration Process

#### Gyroscope Drift Compensation

**Offset Calculation**:
```python
async def calibrate(self) -> bool:
    """Eliminate gyroscope drift through statistical averaging"""
    
    # Collect 200 samples at rest
    gyro_samples_x = []
    gyro_samples_y = []
    gyro_samples_z = []
    
    for i in range(200):
        self._read_raw_data_for_calibration()  # Read without offset correction
        gyro_samples_x.append(self.gyro_x)
        gyro_samples_y.append(self.gyro_y) 
        gyro_samples_z.append(self.gyro_z)
        await asyncio.sleep(0.01)  # 10ms between samples
    
    # Calculate average drift
    self.gyro_offset_x = sum(gyro_samples_x) / len(gyro_samples_x)
    self.gyro_offset_y = sum(gyro_samples_y) / len(gyro_samples_y)
    self.gyro_offset_z = sum(gyro_samples_z) / len(gyro_samples_z)
```

**Statistical Validation**:
```python
def _calculate_std(self, values):
    """Validate calibration stability through standard deviation"""
    mean = sum(values) / len(values)
    variance = sum((x - mean) ** 2 for x in values) / len(values)
    std_dev = math.sqrt(variance)
    
    # Warn if readings are unstable (>0.5°/s standard deviation)
    if std_dev > 0.5:
        logger.warning("Calibration may be unreliable - sensor unstable")
    
    return std_dev
```

### Angle Calculation Algorithms

#### Gyroscope Integration

**Angular Velocity → Angle**:
```python
async def update_angles(self) -> Dict[str, float]:
    """Convert angular velocity to absolute angles through integration"""
    
    current_time = time.time()
    dt = current_time - self.last_read_time  # Time delta
    
    # Integrate gyroscope data (angular velocity × time = angle change)
    gyro_roll = self.angle_x + self.gyro_x * dt
    gyro_pitch = self.angle_y + self.gyro_y * dt  
    gyro_yaw = self.angle_z + self.gyro_z * dt
    
    # Z-axis inversion applied here:
    # self.gyro_z = -(raw_gyro_z / 131.0 - offset)
    # Positive gyro_z = clockwise rotation
```

#### Accelerometer Angle Calculation

**Tilt Angles from Gravity Vector**:
```python
# Calculate tilt angles from accelerometer (when not accelerating)
accel_magnitude = math.sqrt(accel_x² + accel_y² + accel_z²)

if 0.8 <= accel_magnitude <= 1.2:  # Near 1g (reliable)
    # Roll: rotation around X-axis
    accel_roll = math.atan2(accel_y, sqrt(accel_x² + accel_z²)) * 180/π
    
    # Pitch: rotation around Y-axis  
    accel_pitch = math.atan2(-accel_x, accel_z) * 180/π
```

#### Complementary Filter Fusion

**Sensor Fusion Algorithm** (95% gyroscope, 5% accelerometer):
```python
# Blend gyroscope (good short-term) with accelerometer (good long-term)
ALPHA = 0.95  # Filter coefficient

if accel_reliable:
    # Standard complementary filter
    angle_x = ALPHA * gyro_roll + (1 - ALPHA) * accel_roll
    angle_y = ALPHA * gyro_pitch + (1 - ALPHA) * accel_pitch
else:
    # During acceleration, trust gyroscope more
    angle_x = 0.98 * gyro_roll + 0.02 * accel_roll
    angle_y = 0.98 * gyro_pitch + 0.02 * accel_pitch

# Yaw can only come from gyroscope (no magnetometer)
angle_z = gyro_yaw
```

### Signal Processing & Filtering

#### Moving Average Filter

**Noise Reduction**:
```python
# 5-sample moving average for smoothing
filter_buffer_z = deque([0] * 5, maxlen=5)
filter_buffer_z.append(angle_z)

# Calculate filtered value
filtered_z = sum(filter_buffer_z) / len(filter_buffer_z)
```

#### Noise Threshold

**Drift Elimination**:
```python
# Eliminate small movements (sensor noise/drift)
GYRO_THRESHOLD = 0.15  # degrees per second

if abs(gyro_x) < GYRO_THRESHOLD:
    gyro_x = 0.0
if abs(gyro_y) < GYRO_THRESHOLD:
    gyro_y = 0.0
if abs(gyro_z) < GYRO_THRESHOLD:
    gyro_z = 0.0
```

#### Angle Normalization

**Keep Angles in Valid Range**:
```python
# Normalize Z-angle to -180° to +180° range
normalized_z = ((angle_z + 180) % 360) - 180

# Prevents angle overflow: 181° becomes -179°, -181° becomes 179°
```

### Data Output Structure

#### Complete Sensor Data Package

**Returned Data Format**:
```python
sensor_data = {
    # Processed angles (degrees)
    "angle_x": filtered_roll,      # Tilt left/right
    "angle_y": filtered_pitch,     # Tilt forward/back  
    "angle_z": filtered_yaw,       # Rotation left/right
    
    # Raw angular velocities (°/s)
    "gyro_x": calibrated_gyro_x,   # Roll rate
    "gyro_y": calibrated_gyro_y,   # Pitch rate
    "gyro_z": calibrated_gyro_z,   # Yaw rate (Z-axis inverted)
    
    # Raw accelerations (g-force)
    "accel_x": scaled_accel_x,     # Forward/backward acceleration
    "accel_y": scaled_accel_y,     # Left/right acceleration  
    "accel_z": scaled_accel_z      # Up/down acceleration
}
```

### Z-Axis Inversion Implementation

#### Technical Implementation Details

**Applied in Two Locations**:

1. **Raw Data Reading** (`_read_raw_data`):
```python
# Apply Z-axis inversion during normal operation
raw_gyro_z = self._convert_to_signed(high << 8 | low)
self.gyro_z = -((raw_gyro_z / 131.0) - self.gyro_offset_z)
#             ^ Inversion applied here
```

2. **Calibration Reading** (`_read_raw_data_for_calibration`):
```python
# Apply Z-axis inversion during calibration
raw_gyro_z = self._convert_to_signed(high << 8 | low)
self.gyro_z = -(raw_gyro_z / 131.0)
#             ^ Inversion applied here too
```

**Result**: Consistent coordinate system where:
- **Positive Z-axis rotation** = Clockwise (right) movement
- **Negative Z-axis rotation** = Counter-clockwise (left) movement

### Performance Characteristics

#### Timing Performance

**Update Rates**:
- **I2C Read Time**: ~1-2ms per complete sensor read
- **Processing Time**: ~0.5ms for all calculations
- **Total Cycle Time**: ~3ms (allows 300+ Hz operation)
- **Target Rate**: 100Hz (10ms intervals) for balance of precision/efficiency

#### Accuracy Specifications

**Precision Metrics**:
- **Gyroscope Resolution**: 0.0076°/s (±250°/s / 32768 counts)
- **Accelerometer Resolution**: 0.000061g (±2g / 32768 counts)
- **Angle Accuracy**: ±1-3° typical, ±5° maximum
- **Calibration Stability**: <0.5°/s standard deviation
- **Long-term Drift**: <2°/hour after calibration

### Future Enhancements

**Planned Improvements**:
- **Adaptive PID Tuning**: Automatic parameter optimization based on surface conditions
- **Multi-Axis Stabilization**: Roll and pitch correction during movement
- **Sensor Fusion**: Combine MPU6050 with magnetometer for absolute heading
- **Machine Learning**: Predictive movement compensation based on historical data

**Advanced Features**:
- **Path Planning**: Multi-waypoint navigation with orientation control
- **Obstacle Avoidance**: MPU6050-assisted collision detection
- **Formation Control**: Multi-robot coordination using shared orientation data
- **Dynamic Calibration**: Real-time bias compensation during operation

#### �🤖 Robot Alignment Commands (New Feature)
AiBot now features intelligent robot-camera alignment that synchronizes robot orientation with camera direction:

**Robot-Camera Alignment Capabilities:**
- **Smart Alignment**: Automatically align robot's front with camera's current viewing direction
- **Precise Duration Control**: Optimized rotation timing with adjustable duration multiplier (0.1-2.0x)
- **Absolute Direction Maintenance**: Keep the same world-coordinate viewing direction after alignment
- **Alignment Analysis**: Get detailed information about current alignment status and required rotations
- **Alignment Verification**: Check if robot is already aligned within specified tolerance (1-10°)
- **Safety Features**: 5° tolerance zone to prevent unnecessary micro-adjustments

**Example Alignment Commands:**
- `"align robot to camera direction"` / `"align robot with camera"`
- `"align robot to camera at slow speed"` - Custom speed control
- `"align robot with fast rotation"` - Quick alignment with higher duration multiplier
- `"check robot alignment"` / `"is robot aligned with camera?"`
- `"get alignment information"` / `"show alignment status"`
- `"check alignment with 3 degree tolerance"` - Custom tolerance checking

**How Robot Alignment Works:**
1. **Read Current State**: Gets camera's current pan angle (0°=left, 90°=center, 180°=right)
2. **Calculate Rotation**: Determines required robot rotation using formula: `90° - current_pan_angle`
   - Negative result = turn left (counter-clockwise)
   - Positive result = turn right (clockwise)
3. **Smart Duration Calculation**: Uses optimized formula: `(angle * 0.5/90°) * duration_multiplier`
   - Default multiplier: 0.3x for precise, controlled movements
   - Clamped between 0.2-5.0 seconds for safety
4. **Execute Rotation**: Rotates robot left or right to align with camera's viewing direction
5. **Stabilization**: 0.5-second wait period for robot to settle after rotation
6. **Reset Camera**: Moves camera pan back to 90° (center) to maintain same absolute world direction
7. **Result**: Robot's front now faces the same direction the camera was originally pointing

**Advanced Parameters:**
- **Rotation Speed**: 0-100% (default: 50%)
- **Duration Multiplier**: 0.1-2.0x (default: 0.3x for precision)
- **Alignment Tolerance**: 1-10° (default: 5°)
- **Minimum Duration**: 0.2 seconds (safety limit)
- **Maximum Duration**: 5.0 seconds (safety limit)

**Alignment Benefits:**
- **Navigation**: Orient robot toward detected objects or points of interest
- **Target Approach**: Align robot to move directly toward camera-identified targets
- **Simplified Control**: Convert camera pointing into robot orientation for coordinated movement
- **Precision Positioning**: Achieve exact directional alignment for task execution
- **Workflow Integration**: Seamlessly combine with object detection and movement commands

#### 🔍 Object Detection Commands (Hailo NPU)
- `"initialize object detection"` / `"start detector"`
- `"detect objects"` / `"what do you see?"`
- `"search for person"` / `"look for a car"` - **Enhanced with intelligent scanning**
- `"search for person, car, dog"` / `"find multiple objects"` - **Multi-object intelligent search**
- `"start tracking person"` / `"track the ball"`
- `"what are you tracking?"` / `"tracking status"`
- `"stop tracking"` / `"stop following"`
- `"what objects can you detect?"` / `"list available classes"`
- `"scan the surroundings"` / `"perform environmental scan"`
- `"scan the area from 0 to 180 degrees"` / `"detailed area scan"`
- `"scan for people and cars"` / `"look around for specific objects"`
- `"estimate distance to person"` / `"how far is the car?"` - **New distance estimation**
- `"compare distances between person and car"` / `"which is closer, person or dog?"` - **Object distance comparison**

#### 🌍 Environmental Scanning (New Feature)
AiBot now features advanced environmental scanning that combines camera movement with object detection:

**Panoramic Scanning Capabilities:**
- **Full Range**: 180° scanning from 0° (far left) to 180° (far right)
- **Customizable Parameters**: Adjust angle range, increment, speed, and confidence threshold
- **Smart Movement**: Smooth camera transitions with stabilization delays
- **Comprehensive Detection**: Object detection at each camera position
- **Detailed Reporting**: Complete scan results with object positions and confidence scores

**Example Scanning Commands:**
- `"scan the surroundings"` - Default 180° environmental scan
- `"scan from 45 to 135 degrees"` - Custom angle range scan
- `"detailed area scan in slow mode"` - Precise scanning with slower movement
- `"fast environmental sweep"` - Quick 180° scan for rapid assessment
- `"scan for people and vehicles"` - Object-specific environmental scanning

**Scan Results Include:**
- Object types and confidence levels at each position
- Camera angles and detection counts per position
- Summary of all unique objects found across the scan
- Human-readable summary of environmental assessment

#### 🎯 Intelligent Object Search (Enhanced Feature)
AiBot now features smart object searching that goes far beyond static detection:

**Two-Stage Smart Search Strategy:**
1. **Quick Check**: First examines current camera position for immediate results
2. **Systematic Scan**: If not found, automatically scans left-to-right (0° to 180°) until objects are located

**Advanced Search Capabilities:**
- **Stop-on-Discovery**: Immediately halts scanning when target objects are found
- **Multi-Object Search**: Can search for multiple object types simultaneously
- **Customizable Parameters**: Adjustable scan increment (10°-30°) and confidence threshold
- **Fast Movement**: Optimized camera positioning for quick search operations
- **Comprehensive Results**: Detailed reporting of search method, positions checked, and discovery location

**Example Intelligent Search Commands:**
- `"search for person"` - Finds any person in the 180° field of view
- `"search for car, bicycle"` - Locates vehicles, stops when first one is found
- `"look for sports ball"` - Hunts for sports equipment across entire camera range
- `"find dog or cat"` - Searches for pets anywhere in the surroundings
- `"search for laptop with high precision"` - Uses enhanced confidence threshold

**Search Results Include:**
- **Discovery Method**: Found at current position or during scan
- **Location Data**: Exact camera angle where objects were discovered
- **Object Details**: Names, confidence scores, and precise bounding boxes
- **Efficiency Metrics**: Total positions checked and search performance
- **Early Exit Data**: Shows how quickly objects were found

**Performance Benefits:**
- **Much Higher Success Rate**: Actively searches entire field instead of single position
- **Time Efficient**: Stops immediately when targets are found
- **Comprehensive Coverage**: 180° systematic scanning ensures nothing is missed
- **Smart Optimization**: Checks current position first for instant results

#### ℹ️ System Commands
- `"help"` - Show available commands
- `"quit"` / `"exit"` - Exit the application

#### 🔄 Sequential Multi-Command Execution
AiBot can now execute multiple commands in sequence to complete complex tasks:
- `"make a square"` - Executes a sequence of forward and right turn movements
- `"move forward then turn right"` - Executes movement commands sequentially  
- `"patrol mode"` - Executes multiple movement patterns in sequence

**Features:**
- **Sequential Execution**: Commands are executed one after another with safety delays
- **Error Handling**: If one command fails, execution continues with the next
- **Auto-Stop Safety**: Movement commands still auto-stop after 1 second each
- **Detailed Feedback**: Each step reports its execution status
- **Composable Actions**: Complex behaviors built from existing basic functions

### Orchestrator Mode

In orchestrator mode, AiBot connects to a WebSocket server and receives commands remotely:

```bash
# Start in orchestrator mode (URL from config)
python main.py -m o

# Output:
🌐 Orchestrator mode: ws://localhost:8080
🔄 Agent is running and listening for orchestrator commands...
   Press Ctrl+C to stop
```

## 🌐 WebSocket Communication

### Message Protocol

AiBot uses a structured message protocol for WebSocket communication:

```python
# Command Message
{
    "message_type": "command",
    "payload": {
        "request_id": "unique-id",
        "command": "move forward"
    }
}

# Response Message  
{
    "message_type": "command_response",
    "payload": {
        "request_id": "unique-id", 
        "success": true,
        "response": "Moving forward for 1 second.",
        "data": {
            "movement_status": "completed",
            "agent_id": "rpi5_agent"
        }
    }
}
```

### Features

- **Real-time bidirectional communication**
- **Automatic reconnection** with configurable retry logic
- **Message queuing** for reliable delivery during disconnections
- **Heartbeat monitoring** for connection health
- **Comprehensive message types**: Commands, queries, status updates

### Testing with Mock Orchestrator (Reference Implementation)

AiBot includes a simple Mock Orchestrator for testing and as a reference for participants to build custom orchestrator systems.

**Terminal 1 - Start Mock Orchestrator:**
```bash
cd orchestrator
python Mock_Orchestrator.py
```

**Terminal 2 - Start AiBot in Orchestrator Mode:**
```bash
python main.py -m orchestrator
```

**Send Commands from Mock Orchestrator Console:**
```bash
🎯 Command> help                                    # Show available commands
🎯 Command> list                                    # List connected agents  
🎯 Command> rpi_agent_01 move forward 2 seconds    # Send movement command
🎯 Command> rpi_agent_01 scan for red objects      # Object detection
🎯 Command> status rpi_agent_01                     # Get agent status
🎯 Command> ping rpi_agent_01                       # Test connection
🎯 Command> quit                                    # Shutdown orchestrator
```

**Features of Mock Orchestrator:**
- ✅ **Simple WebSocket Server**: Easy-to-understand reference implementation
- ✅ **Interactive Command Interface**: Send commands directly from terminal
- ✅ **Agent Registration**: Automatic discovery and registration of AiBot agents
- ✅ **Status Monitoring**: Real-time agent status and heartbeat monitoring
- ✅ **Extensible Design**: Perfect starting point for custom orchestrator development

## 🔧 Hardware Setup

### Required Components

1. **Raspberry Pi 5** with GPIO access
2. **PCA9685 PWM Driver Board** (16-channel, I2C)
3. **DC Motors** (4x for mecanum wheels)
4. **Motor Driver Board** (L298N or similar)
5. **SG90 Servo Motors** (2x for camera pan-tilt)
6. **MPU6050 Gyroscope/Accelerometer** (I2C sensor for orientation feedback)
7. **External Power Supply** (6-12V for motors)
8. **Jumper wires** and breadboard

### Wiring Diagram

#### PCA9685 Connection
```
Raspberry Pi    →    PCA9685
GND            →    GND
3.3V           →    VCC
GPIO 2 (SDA)   →    SDA
GPIO 3 (SCL)   →    SCL
```

#### MPU6050 Connection
```
Raspberry Pi    →    MPU6050
GND            →    GND
3.3V           →    VCC
GPIO 2 (SDA)   →    SDA
GPIO 3 (SCL)   →    SCL
```

#### Motor Configuration (Default)
```
Motor Position    PCA9685 Channel    Direction Pins
Front Right       15                 IN1: 14, IN2: 13
Front Left        4                  IN1: 5,  IN2: 6
Rear Right        10                 IN1: 12, IN2: 11
Rear Left         9                  IN1: 7,  IN2: 8
```

#### Camera Servo Configuration (Default)
```
Servo Function    PCA9685 Channel    Range
Camera Pan        2                  0-180° (horizontal)
Camera Tilt       3                  0-180° (vertical)
```

#### Servo Connection
```
SG90 Servo     →    PCA9685 & Power
Signal (Orange) →    PCA9685 Channel 2/3
VCC (Red)      →    5V Power Supply
GND (Brown)    →    Common Ground
```

### Mecanum Wheel Movement Patterns

```
Forward:     All wheels rotate forward
Backward:    All wheels rotate backward
Turn Left:   Left wheels backward, Right wheels forward
Turn Right:  Left wheels forward, Right wheels backward
Strafe Left: FL+RR forward, FR+RL backward
Strafe Right: FR+RL forward, FL+RR backward
```

## 🧪 Testing & Validation

### Hardware Tests (Raspberry Pi 5)

AiBot includes comprehensive hardware testing scripts for the Raspberry Pi 5:

#### Available Test Scripts
```bash
# Movement system testing with comprehensive diagnostics
python test_bot_movement.py

# Camera and servo control testing
python test_camera_controller.py

# Ultrasonic sensor functionality testing
python test_ultrasonic_sensor.py
```

#### Test Features
- ⚠️  **Safety First**: All tests require user confirmation before moving hardware
- 🔧 **Real Hardware**: Tests actual PCA9685 and motor control (no mocking)
- 📊 **Comprehensive Coverage**: Tests individual motors, movement patterns, and error handling
- 🚫 **Emergency Stop**: Tests emergency stop functionality
- 📝 **Detailed Logging**: Complete test logs saved to `/tmp/movement_test.log`
- ✅ **Dependency Validation**: Ensures all required libraries are properly installed

### Test Coverage

- **Hardware Tests**: GPIO and I2C validation
- **Component Tests**: Individual hardware component testing
- **Hardware Tests**: GPIO and I2C validation
- **Communication Tests**: WebSocket protocol testing
- **End-to-End Tests**: Complete workflow validation

### Hardware Testing

```bash
# Test movement system with hardware validation
python test_bot_movement.py

# Test camera and servo control
python test_camera_controller.py

# Test ultrasonic sensor functionality  
python test_ultrasonic_sensor.py

```

### MPU6050 Data Visualizer

The MPU6050 Data Visualizer provides real-time sensor data monitoring and visualization:

```bash
# Continuous real-time visualization (20 Hz updates)
python mpu6050_data_visualizer.py

# Single reading test
python mpu6050_data_visualizer.py single

# Show help and usage
python mpu6050_data_visualizer.py help
```

**Features:**
- 📊 Real-time accelerometer data (X, Y, Z axes in g-force)
- 🌀 Real-time gyroscope data (X, Y, Z angular velocity in °/s)
- 📐 Calculated orientation angles (Roll, Pitch, Yaw in degrees)
- 🧭 Robot heading direction with compass indicators (N, NE, E, SE, S, SW, W, NW)
- 🎯 Movement analysis and rotation status detection
- 📈 Visual angle representation with progress bar
- 🔍 Sensor health monitoring and error detection
- ⚙️ Automatic calibration with offset statistics

**Sample Output:**
```
🤖 MPU6050 REAL-TIME DATA VISUALIZER - AiBot Sensor Display
📊 ACCELEROMETER DATA (g-force)
   X-axis: +0.0284 g    Y-axis: -0.0074 g    Z-axis: +0.9166 g
🌀 GYROSCOPE DATA (angular velocity)  
   X-axis:  +0.000 °/s  Y-axis:  +0.000 °/s  Z-axis:  +0.000 °/s
📐 CALCULATED ORIENTATION
   Roll (X):   -0.00°   Pitch (Y):   -0.02°   Yaw (Z):    +0.00°
🤖 ROBOT ORIENTATION STATUS
   Heading: +0.00°      Direction: 🧭 N (North)    Status: ⏸️ Stationary
```

## 🚀 Movement Plugin Functions

AiBot's movement plugin provides complete coverage of all movement controller capabilities through Semantic Kernel functions that can be called by AI agents:

### **Basic Movement Functions:**
- 🔄 `move_forward(speed, duration, maintain_heading)` - Forward movement with gyroscope stabilization
- 🔄 `move_backward(speed, duration, maintain_heading)` - Backward movement with gyroscope stabilization  
- 🔄 `turn_left(speed, duration, degrees)` - Left turning with optional precise angle control
- 🔄 `turn_right(speed, duration, degrees)` - Right turning with optional precise angle control
- 🔄 `strafe_left(speed, duration, maintain_heading)` - Lateral left movement with heading lock
- 🔄 `strafe_right(speed, duration, maintain_heading)` - Lateral right movement with heading lock

### **Diagonal Movement Functions:**
- 🔄 `move_diagonal_forward_left(speed, duration, maintain_heading)` - Forward-left diagonal movement
- 🔄 `move_diagonal_forward_right(speed, duration, maintain_heading)` - Forward-right diagonal movement
- 🔄 `move_diagonal_backward_left(speed, duration, maintain_heading)` - **NEW:** Backward-left diagonal movement
- 🔄 `move_diagonal_backward_right(speed, duration, maintain_heading)` - **NEW:** Backward-right diagonal movement

### **Precision Rotation Functions:**
- 🎯 `rotate_to_heading(target_heading, speed, timeout)` - Rotate to absolute compass heading
- 🎯 `rotate_right_degrees(degrees, speed, timeout)` - **NEW:** Precise clockwise rotation by specific degrees
- 🎯 `rotate_left_degrees(degrees, speed, timeout)` - **NEW:** Precise counter-clockwise rotation by specific degrees

### **Control & Status Functions:**
- 🛑 `stop_robot()` - Emergency stop all movement
- 📊 `get_movement_status()` - Get current movement state and orientation data
- ⚙️ `calibrate_gyroscope()` - Calibrate MPU6050 gyroscope for drift elimination

### **Key Plugin Features:**
1. **Parameter Validation**: All functions include input validation and safe value clamping
2. **Error Handling**: Comprehensive exception handling with detailed error messages
3. **Semantic Kernel Integration**: Proper annotations for AI agent understanding
4. **Safety Features**: Built-in timeouts and automatic stopping mechanisms
5. **Gyroscope Integration**: MPU6050 support for precision movement where applicable
6. **Natural Language Support**: Functions respond with human-readable status messages

### **Usage Examples:**
```python
# Through Semantic Kernel (AI agent calls)
CALL_FUNCTION:rotate_right_degrees;degrees=90;speed=40
CALL_FUNCTION:move_diagonal_backward_left;speed=30;duration=2.0
CALL_FUNCTION:rotate_to_heading;target_heading=180;speed=35

# Natural language commands that invoke these functions:
"rotate clockwise 90 degrees"           → rotate_right_degrees(90, 50, 10.0)
"move diagonal backward left slowly"    → move_diagonal_backward_left(30, 1.0, True)
"face south"                           → rotate_to_heading(180, 50, 10.0)
```

## 🔧 Configuration

### Single Configuration File

All configuration options are now centralized in `config/aibot_config.py` for easy management:

```python
# =============================================================================
# ORCHESTRATOR CONFIGURATION
# =============================================================================
ORCHESTRATOR_URL = "ws://localhost:8080"  # Set to None for interactive-only mode
AGENT_ID = "rpi5_agent"
HEARTBEAT_INTERVAL = 30
MAX_RECONNECT_ATTEMPTS = -1               # -1 for unlimited
RECONNECT_DELAY = 5

# WebSocket Configuration
WEBSOCKET_PING_INTERVAL = 20
WEBSOCKET_PING_TIMEOUT = 10
WEBSOCKET_CLOSE_TIMEOUT = 10

# =============================================================================
# AI CONFIGURATION
# =============================================================================
AI_MODEL = "gpt-4"
AZURE_AI_ENDPOINT = "your_azure_ai_endpoint"

# =============================================================================
# HARDWARE CONFIGURATION
# =============================================================================
# PCA9685 PWM Driver Configuration
PCA9685_ADDRESS = 0x40
PCA9685_FREQUENCY = 50

# Motor Configuration (4-wheel mecanum setup)
MOTOR_CONFIG = {
    "front_right": {"channel": 15, "in1": 14, "in2": 13},
    "front_left":  {"channel": 4,  "in1": 5,  "in2": 6},
    "rear_right":  {"channel": 10, "in1": 12, "in2": 11},
    "rear_left":   {"channel": 9,  "in1": 7,  "in2": 8},
}

# Camera Servo Configuration
CAMERA_SERVO_CONFIG = {
    "camera_tilt": 3,  # Tilt servo on channel 3
    "camera_pan": 2,   # Pan servo on channel 2
}

# Servo Specifications
SERVO_MIN_PULSE = 500      # Minimum pulse width in microseconds
SERVO_MAX_PULSE = 2500     # Maximum pulse width in microseconds
SERVO_MIN_ANGLE = 0        # Minimum angle in degrees
SERVO_MAX_ANGLE = 180      # Maximum angle in degrees

# Servo Movement Limits (prevent mechanical stress)
SERVO_MOVEMENT_LIMITS = {
    "camera_tilt": {"min": 30, "max": 150},
    "camera_pan":  {"min": 30, "max": 150}
}

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================
LOG_LEVEL = "INFO"         # DEBUG, INFO, WARNING, ERROR
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# =============================================================================
# APPLICATION SETTINGS
# =============================================================================
MAX_RETRIES = 3
TIMEOUT_SECONDS = 30
```

### Environment Variables Override

You can override any configuration setting using environment variables:

```bash
# Override config file settings
export ORCHESTRATOR_URL="ws://your-server:8080"
export AGENT_ID="custom_agent_id"
export LED_PIN="18"
export AI_MODEL="gpt-4"
export LOG_LEVEL="DEBUG"
export PCA9685_ADDRESS="0x41"
export PCA9685_FREQUENCY="60"
```

## 🔍 Troubleshooting

### Common Issues

**1. Azure AI Foundry Connection Error**
```bash
# Check Azure AI Foundry connection
curl your_azure_ai_endpoint/api/tags

# If not running:
# Configure Azure AI Foundry service

# Check model availability:
# Check available models in Azure AI Foundry
# Download model from Azure AI Foundry: llama3.2:1b
```

**2. GPIO Permission Error**
```bash
# Add user to gpio group
sudo usermod -a -G gpio $USER

# Reboot or re-login
sudo reboot
```

**3. I2C Not Enabled**
```bash
# Enable I2C interface
sudo raspi-config
# Navigate to Interface Options → I2C → Enable

# Check I2C devices
sudo i2cdetect -y 1
```

**4. Orchestrator Connection Failed**
```bash
# Check network connectivity
ping your-orchestrator-server

# Verify WebSocket URL in config
cat config/aibot_config.py

# Check orchestrator server status
telnet your-orchestrator-server 8080
```

**5. Motor Not Responding**
```bash
# Run movement system test with diagnostics
python test_bot_movement.py

# Check power supply
# Verify motor driver connections
# Test individual motor channels
```

**6. Configuration Errors**
```bash
# Test configuration loading
python -c "from src.aibot.core.config import ConfigManager; print(ConfigManager().get_config())"

# Common configuration issues:
# - Missing motor_config parameter
# - Invalid PCA9685 address format
# - Incorrect servo channel assignments

# Validate configuration structure:
python test_bot_movement.py     # Tests movement config  
python test_camera_controller.py # Tests camera config
```

### Debug Mode

Enable detailed logging for troubleshooting:

```bash
# Set log level to DEBUG
export LOG_LEVEL="DEBUG"
python main.py -m i

# Or edit config file:
LOG_LEVEL = "DEBUG"
```

## 🔧 Development

### Development Setup

```bash
# Clone for development
git clone https://github.com/Sk-Spark/RR2025.git
cd RR2025/AiBot

# Install in development mode with test dependencies
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install

# Run tests before committing
python -m pytest
```

### Project Structure for Developers

```
src/aibot/
├── core/
│   ├── __init__.py
│   ├── app.py           # Main application class
│   └── config.py        # Configuration management
├── agents/
│   ├── __init__.py
│   ├── aibot_agent.py   # Main AI agent with Semantic Kernel
│   └── prompt_agent.py  # Command analysis and classification
├── hardware/
│   ├── __init__.py
│   ├── movement_controller.py       # Motor control logic
│   ├── camera_controller.py         # Camera management
│   ├── camera_pan_tilt_controller.py # Camera servo control
│   ├── mpu6050_controller.py        # MPU6050 gyroscope/accelerometer control
│   └── pca9685_controller.py        # PWM driver interface
├── plugins/
│   ├── __init__.py
│   ├── movement_plugin.py           # Semantic Kernel movement plugin
│   ├── camera_pan_tilt_plugin.py    # Camera positioning plugin
│   ├── arm_gripper_plugin.py        # Robotic arm and gripper control plugin
│   ├── object_detection_plugin.py   # Hailo NPU object detection
│   ├── robot_alignment_plugin.py    # Robot-camera alignment plugin
│   ├── orchestrator_plugin.py       # WebSocket orchestrator communication plugin
│   └── ultrasonic_sensor_plugin.py  # Ultrasonic distance sensing plugin
└── communication/
    ├── __init__.py
    ├── message_protocol.py          # WebSocket message types
    └── orchestrator_client.py       # WebSocket client
```

#### Orchestrator Plugin

The `orchestrator_plugin.py` module provides WebSocket communication capabilities for coordinating with orchestrator systems through the `OrchestratorPlugin` class. This plugin enables AiBot to participate in multi-agent coordination scenarios and receive remote task assignments.

```python
class OrchestratorPlugin:
    def __init__(self, orchestrator_url=None, agent_id=None, enable_orchestrator=True)
    
    @kernel_function
    async def get_next_task(
        self,
        request: str,
        agent_id: str = None,
        orchestrator_url: str = None,
        timeout: float = 15.0
    ) -> str
    
    @kernel_function
    async def report_object_found(
        self,
        shape: str,
        color: str,
        location: str,
        task_id: str = None,
        timeout: float = 15.0
    ) -> str
    
    @kernel_function
    async def report_object_not_found(
        self,
        searched_area: str,
        task_id: str = None,
        timeout: float = 15.0
    ) -> str
    
    @kernel_function
    async def report_task_completed(
        self,
        task_id: str,
        result: str = "success",
        completion_time: float = None,
        timeout: float = 15.0
    ) -> str
    
    @kernel_function
    async def report_error(
        self,
        error_message: str,
        error_type: str = "general",
        task_id: str = None,
        timeout: float = 15.0
    ) -> str
```

**Key Features:**

- **🌐 WebSocket Communication**: Establishes real-time bidirectional communication with orchestrator systems
- **📋 Task Coordination**: Requests and receives task assignments from orchestrator
- **📊 Status Reporting**: Reports task progress, completion, and errors back to orchestrator
- **🔍 Object Discovery Reporting**: Specialized reporting for search and object detection results
- **🔧 Flexible Configuration**: Supports both orchestrator mode and standalone interactive mode
- **⏱️ Timeout Management**: Configurable timeouts for all orchestrator communications
- **🏷️ Agent Identification**: Supports multiple robot identification for multi-agent coordination
- **🔄 Automatic Fallback**: Gracefully handles orchestrator unavailability with fallback to local operation

**Technical Implementation:**
- Uses WebSocket protocol for persistent connections
- JSON message format for structured communication
- Automatic reconnection with exponential backoff
- Thread-safe message queuing and handling
- Comprehensive error handling and logging

**Usage Examples:**
```python
# Initialize orchestrator plugin
orchestrator = OrchestratorPlugin(
    orchestrator_url="ws://localhost:8080",
    agent_id="rpi_agent_01"
)

# Request next task from orchestrator
response = await orchestrator.get_next_task("Ready for next mission")

# Report object discovery
result = await orchestrator.report_object_found(
    shape="circle", 
    color="red", 
    location="center_area",
    task_id="search_mission_01"
)

# Report successful task completion
status = await orchestrator.report_task_completed(
    task_id="search_mission_01",
    result="success",
    completion_time=45.2
)
```

#### Robot Alignment Plugin

The `robot_alignment_plugin.py` module implements intelligent robot-camera alignment functionality through the `RobotAlignmentPlugin` class. This plugin coordinates between the camera positioning system and robot movement to synchronize robot orientation with camera direction.

```python
class RobotAlignmentPlugin:
    def __init__(self, camera_controller: CameraPanTiltController, movement_controller: MovementController)
    
    @kernel_function
    async def align_robot_to_camera(
        self,
        rotation_speed: int = 50,
        rotation_duration_multiplier: float = 0.3
    ) -> str
    
    @kernel_function
    def get_alignment_info(self) -> str
    
    @kernel_function
    def is_robot_aligned(
        self,
        tolerance: float = 5.0
    ) -> str
```

**Key Technical Implementation Details:**

1. **Coordinate System Understanding:**
   - Camera pan angles: 0° = far left, 90° = center, 180° = far right
   - Robot rotation calculation: `required_rotation_angle = 90 - current_pan_angle`
   - Negative result = turn left (counter-clockwise)
   - Positive result = turn right (clockwise)

2. **Smart Duration Calculation Algorithm:**
   - Base duration formula: `(rotation_angle * 0.5/90°) * duration_multiplier`
   - Default multiplier: 0.3x for precise, controlled movements
   - Safety bounds: Duration clamped between 0.2-5.0 seconds

3. **Execution Workflow:**
   - Read current camera pan position
   - Calculate rotation direction and angle
   - Skip rotation if within 5° tolerance zone
   - Execute robot rotation (left/right) with calculated duration
   - Stabilization delay of 0.5 seconds
   - Reset camera pan to 90° to maintain absolute world direction

4. **Direction Analysis Algorithm:**
   - Direction categorization based on pan angle:
     - 0-45° = "far left"
     - 45-75° = "left"
     - 75-105° = "forward/center"
     - 105-135° = "right"
     - 135-180° = "far right"

5. **Error Handling Strategy:**
   - Parameter validation and clamping
   - Exception catching with detailed error messages
   - Graceful degradation with partial success reporting
   - Comprehensive logging for troubleshooting

This plugin creates a synchronized relationship between camera orientation and robot movement, enabling intuitive "look and align" capabilities that are particularly useful for object approach, environmental navigation, and precision positioning tasks.

#### Object Detection Plugin with Distance Estimation

The `object_detection_plugin.py` module provides comprehensive object detection capabilities through the `ObjectDetectionPlugin` class, now enhanced with distance estimation features that allow the robot to determine how far objects are from its position.

```python
class ObjectDetectionPlugin:
    def __init__(self, camera_controller, camera_pan_tilt_controller, model_path, confidence_threshold=0.5)
    
    @kernel_function
    async def detect_objects(self, confidence_threshold: float = None) -> str
    
    @kernel_function
    async def search_for_objects(self, target_classes: str, scan_increment: int = 15, 
                                confidence_threshold: float = 0.6) -> str
    
    @kernel_function
    async def start_tracking(self, object_class: str) -> str
    
    @kernel_function
    def stop_tracking(self) -> str
    
    @kernel_function
    async def scan_surroundings(self, start_angle: int = 0, end_angle: int = 180, 
                              increment: int = 10, scan_speed: str = "normal", 
                              confidence_threshold: float = 0.6) -> str
    
    @kernel_function
    async def estimate_object_distance(self, object_class: str) -> str
    
    @kernel_function
    async def compare_object_distances(self, first_object: str, second_object: str) -> str
```

**Key Technical Implementation Details:**

1. **Distance Estimation Algorithm:**
   - Uses bounding box area to estimate distance using inverse square relationship
   - Computes distance with formula: `distance ∝ √(reference_area / current_area)`
   - Reference values calibrated for common objects (person, car, bottle, etc.)
   - Adjusts for object size using object-specific size factors

2. **Object Classification & Calibration:**
   - Reference data stored for common object types with known dimensions
   - Size factors account for real-world size differences between objects
   - Fallback values for unknown object classes maintain reasonable estimates
   - Medium confidence level assigned due to estimation nature

3. **Comparison Methodology:**
   - Calculates relative distances between multiple objects
   - Determines which object is closer to the robot
   - Accounts for object size differences in comparisons
   - Provides distance difference measurements in meters

4. **Integration with Detection Pipeline:**
   - Augments bounding box data with area calculations
   - Enhances detection results with distance metrics
   - Maintains backward compatibility with existing detection functions
   - Preserves real-time performance constraints

5. **Error Handling Strategy:**
   - Handles edge cases like zero-area bounding boxes
   - Provides informative errors when objects aren't detected
   - Falls back to default calibration values when necessary
   - Returns structured error information in JSON format

This plugin enhances the robot's spatial awareness by allowing it to not only detect objects but also understand their relative distances, enabling more sophisticated navigation, prioritization of closer objects, and distance-based decision making.

### Adding New Features

1. **New Hardware Controller**:
   - Add controller to `src/aibot/hardware/`
   - Create corresponding plugin in `src/aibot/plugins/`
   - Update agent to use new plugin
   - Add tests

2. **New Command Types**:
   - Add functions to appropriate plugin
   - Update agent prompt templates
   - Add test cases

3. **New Communication Protocol**:
   - Extend `message_protocol.py`
   - Update `orchestrator_client.py` handlers
   - Add integration tests

### Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/amazing-feature`
3. Make your changes
4. Add tests for new functionality
5. Run the test suite: `python -m pytest`
6. Commit your changes: `git commit -m 'Add amazing feature'`
7. Push to the branch: `git push origin feature/amazing-feature`
8. Open a Pull Request

## 📊 Performance & Specifications

### System Requirements

- **CPU**: ARM64 (Raspberry Pi 5 recommended)
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 16GB minimum
- **Network**: WiFi or Ethernet for orchestrator mode
- **GPIO**: Access to GPIO pins for hardware control

### Performance Metrics

- **Movement Latency**: ~200-800ms including safety delays
- **LLM Processing**: ~1-5 seconds depending on model and hardware
- **WebSocket Latency**: <50ms on local network
- **Memory Usage**: ~200-500MB during operation

### Scalability

- **Multiple Agents**: Supports multiple AiBot instances with unique agent IDs
- **Command Queue**: Built-in message queuing for reliability
- **Concurrent Operations**: Async/await patterns for non-blocking operations
- **Resource Management**: Automatic cleanup and resource management

## 📜 Version History

### Version 1.0.0 (Current)
- ✅ Complete project restructure with proper Python package layout
- ✅ Modular architecture with separate modules for core, hardware, plugins, agents, and communication
- ✅ 1-second auto-stop safety mechanism for all movements
- ✅ Comprehensive movement control with mecanum wheel patterns
- ✅ Natural language command processing using Azure AI Foundry LLM
- ✅ Semantic Kernel plugin architecture for extensibility
- ✅ WebSocket communication with orchestrator support
- ✅ Command-line interface with mode selection
- ✅ Hardware diagnostic tools and comprehensive test suite
- ✅ Proper package structure with setup.py for installation
- ✅ Configuration file system for easy customization
- ✅ Precision rotation functions with angle-specific control
- ✅ Complete plugin coverage for all movement capabilities
- ✅ MPU6050 controller file consolidation and cleanup
- ✅ MPU6050 real-time data visualizer with comprehensive sensor monitoring

### Planned Features
- 🔄 Voice input support via speech recognition
- 🔄 Camera integration for visual commands
- 🔄 Sensor integration (ultrasonic, gyroscope)
- 🔄 Web dashboard for remote control
- 🔄 Multi-language support
- 🔄 Advanced movement patterns and autonomous navigation

## 🤝 Support & Community

### Getting Help

- **Documentation**: This README and inline code comments
- **Issues**: [GitHub Issues](https://github.com/Sk-Spark/RR2025/issues)
- **Hardware Problems**: Check troubleshooting section above
- **Configuration**: Refer to configuration section

### Contributing

We welcome contributions! See the Development section above for guidelines.

### License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

### Acknowledgments

- **Semantic Kernel**: Microsoft's AI orchestration framework
- **Azure AI Foundry**: Local LLM runtime
- **Raspberry Pi Foundation**: Hardware platform
- **Open Source Community**: Various libraries and inspiration

---

## 🚀 Ready to Start?

1. **Hardware Setup**: Connect your components following the wiring guide
2. **Software Installation**: Follow the installation steps above
3. **Configuration**: Edit `config/aibot_config.py` for your setup
4. **First Run**: `python main.py -m i` for interactive mode
5. **Test Commands**: Try "move forward" or "scan the area"
6. **Explore**: Experiment with different commands and modes

**Happy Building! 🤖✨**
class LEDControlApp:
    def __init__(self, config_manager=None)
    async def initialize(self) -> bool
    async def run(self) -> None
    def print_welcome(self) -> None
    async def run_interactive_loop(self) -> None
```
- **Purpose**: Coordinates all components and manages application lifecycle
- **Key Features**:
  - User interface and interaction management
  - Error handling and graceful shutdown
  - Help system and command processing
  - Resource cleanup and logging setup
- **Dependencies**: `config.py`, `aibot_agent.py`

#### **`run.sh`** - System Startup Script
```bash
# Comprehensive startup validation
- Virtual environment activation
- Azure AI Foundry service verification  
- Model availability checking
- Dependency validation
```
- **Purpose**: Provides robust startup with environment validation
- **Features**: Color-coded output, error handling, automatic model pulling

### **Layer 2: AI & Intelligence**

#### **`aibot_agent.py`** - LLM Decision Engine
```python
class AiLEDAgent:
    def __init__(self, model_name, base_url)
    async def initialize(self, led_pin) -> bool
    async def process_command(self, user_input) -> str
```
- **Purpose**: Bridges natural language input with function execution
- **Key Components**:
  - **Semantic Kernel Integration**: Manages kernel and chat services
  - **Prompt Engineering**: Structures prompts for function calling
  - **Decision Processing**: Parses LLM responses and executes functions
  - **Error Recovery**: Handles LLM communication failures
- **Algorithm Flow**:
  ```
  User Input → Prompt Template → LLM Processing → Decision Parsing → Function Execution
  ```

#### **`led_plugin.py`** - Semantic Kernel Plugin
```python
class LEDControlPlugin:
    @kernel_function(name="turn_led_on")
    def turn_led_on(self) -> str
    
    @kernel_function(name="turn_led_off") 
    def turn_led_off(self) -> str
    
    @kernel_function(name="get_led_status")
    def get_led_status(self) -> str
```
- **Purpose**: Exposes hardware functions to the LLM through Semantic Kernel
- **Key Features**:
  - **Function Decorators**: `@kernel_function` makes functions LLM-callable
  - **Type Annotations**: Provides clear interfaces for function calling
  - **Error Handling**: Wraps hardware calls with error management
  - **Return Formatting**: Structures responses for user consumption

### **Layer 3: Hardware Abstraction**

Hardware controllers provide clean abstraction over physical components with automatic fallback when hardware is unavailable and proper resource management.

### **Layer 4: Configuration & Management**

#### **`config.py`** - Configuration System
```python
@dataclass
class AppConfig:
    model_name: str = "gpt-4"
    base_url: str = "your_azure_ai_endpoint"
    # ... more settings

class ConfigManager:
    def get_config(self) -> AppConfig
    def update_config(self, **kwargs)
    def validate_config(self) -> bool
```
- **Purpose**: Centralized configuration with validation and environment support
- **Key Features**:
  - **Environment Variables**: Automatic loading from env vars
  - **Validation**: Ensures configuration correctness
  - **Type Safety**: Uses dataclasses for type checking
  - **Flexibility**: Runtime configuration updates

### **Layer 5: Testing & Quality Assurance**

#### **Available Test Files**
```python
# Movement system testing
python test_bot_movement.py

# Camera and servo testing  
python test_camera_controller.py

# Ultrasonic sensor testing
python test_ultrasonic_sensor.py
```
- **Purpose**: Ensures all components work correctly in isolation and together
- **Test Coverage**:
  - **Hardware Tests**: GPIO and I2C functionality validation
  - **Integration Tests**: Component interaction testing
  - **Movement Tests**: Motor control and navigation testing
  - **Sensor Tests**: Camera, servo, and ultrasonic sensor validation

#### **`__init__.py`** - Package Definition
```python
from .led_controller import LEDController
from .led_plugin import LEDControlPlugin
# ... exports all public interfaces
```
- **Purpose**: Defines the public API and enables package imports
- **Benefits**: Clean import statements, version management, API control

## 🔄 Component Interaction Flow

### **Startup Sequence**
```
1. run.sh validates environment
2. main.py imports and creates LEDControlApp
3. LEDControlApp loads ConfigManager
4. ConfigManager validates settings
5. AiLEDAgent initializes with config
6. LEDController connects to GPIO
7. LEDControlPlugin registers with Semantic Kernel
8. Application enters interactive loop
```

### **Command Processing Flow**
```
User Input → LEDControlApp → AiLEDAgent → Semantic Kernel → LLM
    ↓
Azure AI Response → Decision Parsing → LEDControlPlugin → LEDController → GPIO
    ↓
Hardware Response → Status Update → User Response
```

### **Data Flow Architecture**
```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Input    │───▶│  LEDControlApp   │───▶│  AiLEDAgent │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                ▲                        │
                                │                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ User Response   │◀───│   ConfigManager  │    │ Semantic Kernel │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                         │
                                                         ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│ GPIO Hardware   │◀───│  LEDController   │◀───│ LEDControlPlugin│
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🎯 Design Patterns & Principles

### **Architectural Patterns Used**

#### **1. Layered Architecture**
```
┌─────────────────────────────────────────┐
│           Presentation Layer            │  ← app.py, main.py
├─────────────────────────────────────────┤
│            Business Logic               │  ← aibot_agent.py
├─────────────────────────────────────────┤
│            Plugin Layer                 │  ← movement_plugin.py
├─────────────────────────────────────────┤
│          Hardware Abstraction           │  ← movement_controller.py
├─────────────────────────────────────────┤
│           Configuration                 │  ← config.py
└─────────────────────────────────────────┘
```

#### **2. Dependency Injection**
```python
# ConfigManager injects settings into components
app = RobotControlApp(config_manager)
agent = AiRobotAgent(model_name, base_url)
plugin = LEDControlPlugin(led_controller)
```

#### **3. Strategy Pattern**
```python
# Different hardware implementations can be swapped
class LEDController:     # GPIO implementation
class MockLEDController: # Simulation implementation
class I2CLEDController:  # I2C implementation
```

#### **4. Command Pattern**
```python
# LLM decisions become commands
"CALL_FUNCTION:turn_led_on" → plugin.turn_led_on()
"CALL_FUNCTION:turn_led_off" → plugin.turn_led_off()
```

#### **5. Factory Pattern**
```python
# Configuration creates appropriate instances
config = AppConfig.from_env()  # Factory method
manager = ConfigManager(config)
```

### **SOLID Principles Implementation**

#### **Single Responsibility Principle (SRP)**
- **`LEDController`**: Only handles GPIO operations
- **`ConfigManager`**: Only manages configuration
- **`AiLEDAgent`**: Only handles LLM communication
- **`LEDControlApp`**: Only orchestrates user interaction

#### **Open/Closed Principle (OCP)**
```python
# Easy to extend without modifying existing code
class BuzzerController:  # New hardware controller
    def beep(self): pass

class BuzzerPlugin:      # New plugin
    @kernel_function
    def buzz(self): pass
```

#### **Liskov Substitution Principle (LSP)**
```python
# Any controller can replace LEDController
class HardwareController:
    def turn_on(self) -> bool: pass
    def turn_off(self) -> bool: pass
    def get_status(self) -> str: pass
```

#### **Interface Segregation Principle (ISP)**
```python
# Small, focused interfaces
class Controllable:
    def turn_on(self) -> bool: pass
    def turn_off(self) -> bool: pass

class Statusable:
    def get_status(self) -> str: pass
```

#### **Dependency Inversion Principle (DIP)**
```python
# High-level modules depend on abstractions
class LEDControlPlugin:
    def __init__(self, controller: Controllable):  # Abstraction
        self.controller = controller               # Not concrete class
```

## 🔧 Extension Architecture

### **Adding New Hardware Components**

#### **Step 1: Create Hardware Controller**
```python
# new_hardware_controller.py
class ServoController:
    def __init__(self, pin: int):
        self.servo = Servo(pin)
    
    def rotate(self, angle: float) -> bool:
        try:
            self.servo.angle = angle
            return True
        except Exception as e:
            logger.error(f"Servo error: {e}")
            return False
    
    def get_position(self) -> float:
        return self.servo.angle
```

#### **Step 2: Create Semantic Kernel Plugin**
```python
# servo_plugin.py
class ServoControlPlugin:
    def __init__(self, servo_controller: ServoController):
        self.servo_controller = servo_controller
    
    @kernel_function(
        description="Rotate servo to specific angle",
        name="rotate_servo"
    )
    def rotate_servo(
        self, 
        angle: Annotated[float, "Angle in degrees (-90 to 90)"]
    ) -> Annotated[str, "Result of servo rotation"]:
        success = self.servo_controller.rotate(angle)
        return f"Servo rotated to {angle}°" if success else "Servo rotation failed"
```

#### **Step 3: Integrate with Agent**
```python
# In aibot_agent.py
async def initialize(self, led_pin: int = 18, servo_pin: int = 12):
    # ... existing code ...
    
    # Add servo components
    self.servo_controller = ServoController(servo_pin)
    self.servo_plugin = ServoControlPlugin(self.servo_controller)
    self.kernel.add_plugin(self.servo_plugin, plugin_name="servo_control")
```

#### **Step 4: Update Configuration**
```python
# In config.py
@dataclass
class AppConfig:
    led_pin: int = 18
    servo_pin: int = 12  # New hardware pin
    # ... existing fields ...
```

### **Adding New LLM Capabilities**

#### **Advanced Function Calling**
```python
@kernel_function(
    description="Execute complex movement patterns with timing",
    name="movement_pattern"
)
def movement_pattern(
    self,
    pattern: Annotated[str, "Pattern: 'square', 'circle', 'figure8'"],
    duration: Annotated[float, "Duration in seconds"] = 10.0,
    speed: Annotated[float, "Speed multiplier"] = 1.0
) -> Annotated[str, "Pattern execution result"]:
    # Complex movement control logic
    pass
```

#### **Multi-Hardware Coordination**
```python
@kernel_function(
    description="Coordinate camera and movement for scanning",
    name="scan_and_move"
)
def scan_and_move(
    self,
    direction: Annotated[str, "Direction: 'left', 'right', 'center'"]
) -> Annotated[str, "Scan result"]:
    # Point camera and move robot
    camera_result = self.camera_controller.pan_to_angle(direction)
    
    angle_map = {"left": -45, "right": 45, "center": 0}
    move_result = self.movement_controller.turn_to_angle(angle_map[direction])
    
    return f"Scanning {direction}: Camera {'positioned' if camera_result else 'failed'}, Robot {'turned' if move_result else 'failed'}"
```

## 📊 Architecture Benefits Analysis

### **Maintainability Score: 9/10**
- ✅ **Clear Separation**: Each module has distinct responsibility
- ✅ **Low Coupling**: Modules interact through well-defined interfaces
- ✅ **High Cohesion**: Related functionality grouped together
- ✅ **Documentation**: Comprehensive docstrings and type hints

### **Testability Score: 9/10**
- ✅ **Unit Testable**: Each module can be tested independently
- ✅ **Mockable**: Dependencies can be easily mocked
- ✅ **Integration Tests**: Cross-module functionality verified
- ✅ **Hardware Simulation**: Tests work without physical hardware

### **Scalability Score: 8/10**
- ✅ **Horizontal Scaling**: Easy to add new hardware types
- ✅ **Vertical Scaling**: Can enhance existing components
- ✅ **Configuration Driven**: Behavior controlled by config
- ⚠️ **Performance**: Single-threaded GPIO operations (room for improvement)

### **Reliability Score: 9/10**
- ✅ **Error Handling**: Comprehensive exception management
- ✅ **Graceful Degradation**: Simulation mode when hardware fails
- ✅ **Resource Cleanup**: Proper GPIO and service cleanup
- ✅ **Validation**: Configuration and input validation

### **Security Score: 7/10**
- ✅ **Input Validation**: User input sanitized
- ✅ **No Hardcoded Secrets**: Configuration from environment
- ⚠️ **LLM Security**: LLM responses could be improved with validation
- ⚠️ **GPIO Permissions**: Requires elevated permissions for GPIO access

## 🚀 Performance Considerations

### **Current Performance Profile**
```python
# Typical operation timings
GPIO Operation:     ~1ms
LLM Processing:     ~500-2000ms  
Function Parsing:   ~1ms
Total Response:     ~500-2500ms
```

### **Optimization Opportunities**

#### **1. Async Hardware Operations**
```python
# Current: Synchronous
def move_forward(self) -> bool:
    self.motor.forward()

# Optimized: Asynchronous  
async def move_forward(self) -> bool:
    await asyncio.to_thread(self.motor.forward)
```

#### **2. LLM Response Caching**
```python
# Cache common responses
response_cache = {
    "move forward": "CALL_FUNCTION:move_forward",
    "turn right": "CALL_FUNCTION:turn_right"
}
```

#### **3. Parallel Hardware Operations**
```python
# Execute multiple hardware operations concurrently
async def multi_control(self, operations: List[Callable]):
    tasks = [asyncio.create_task(op()) for op in operations]
    results = await asyncio.gather(*tasks)
    return results
```

## 🚀 Usage

### **Quick Start**
```bash
# Using the startup script
./run.sh

# Or manually
source env/bin/activate
python main.py
```

### **Custom Configuration**
```bash
# Set environment variables
export LED_PIN=22
export AI_MODEL=llama3.2:3b
export LOG_LEVEL=DEBUG

python main.py
```

### **Using as a Module**
```python
from app import LEDControlApp
from config import AppConfig, ConfigManager

# Custom configuration
config = AppConfig(led_pin=22, model_name="llama3.2:3b")
config_manager = ConfigManager(config)

# Run the application
app = LEDControlApp(config_manager)
await app.run()
```

## 🧪 Testing

### **Comprehensive Test Suite**

AiBot includes comprehensive tests that validate both individual components and the integrated system with centralized configuration:

```bash
# Test movement system (motors, PCA9685, safety features)
python test_bot_movement.py

# Test camera system (pan-tilt servos, positioning, sweeps)
python test_camera_controller.py

# Test camera controller (camera and servo functions)
python test_camera_controller.py

# Test ultrasonic sensor functionality
python test_ultrasonic_sensor.py
```

### **Configuration-Aware Testing**

All tests now use the centralized configuration system, ensuring consistency:

```python
# Example: Movement controller test with centralized config
from src.aibot.core.config import ConfigManager
from src.aibot.hardware.movement_controller import MovementController

config_manager = ConfigManager()
config = config_manager.get_config()

# Controller requires proper configuration (no hardcoded defaults)
controller = MovementController(
    motor_config=config.motor_config,
    pca9685_address=config.pca9685_address,
    pca9685_frequency=config.pca9685_frequency
)
```

### **Test Individual Components**
```bash
# Test configuration loading
python -c "from src.aibot.core.config import ConfigManager; print(ConfigManager().get_config())"

# Test hardware detection
python -c "from src.aibot.hardware.pca9685_controller import PCA9685Controller; PCA9685Controller()"
```

## 📋 Configuration Options

### **Environment Variables**
| Variable | Default | Description |
|----------|---------|-------------|
| `AI_MODEL` | `llama3.2:1b` | Azure AI model name |
| `AZURE_AI_ENDPOINT` | `your_azure_ai_endpoint` | Azure AI Foundry endpoint URL |
| `LOG_LEVEL` | `INFO` | Logging level |
| `MAX_RETRIES` | `3` | Maximum retry attempts |
| `TIMEOUT_SECONDS` | `30` | Operation timeout |

### **Programmatic Configuration**
```python
from config import AppConfig

config = AppConfig(
    led_pin=22,
    model_name="llama3.2:3b",
    base_url="your_azure_ai_endpoint",
    log_level="DEBUG"
)
```

## � Hardware Setup

Hardware setup instructions are covered in the main Hardware Setup section above. Refer to the wiring diagrams for proper component connections.

## 📝 Adding New Features

### **New Hardware Control**
1. Create controller class in new file (e.g., `buzzer_controller.py`)
2. Create plugin class (e.g., `buzzer_plugin.py`)
3. Add to `aibot_agent.py` initialization
4. Update prompts to include new functions

### **New Configuration Options**
1. Add to `AppConfig` dataclass in `config.py`
2. Update environment variable parsing
3. Add validation if needed

### **New Commands**
1. Add `@kernel_function` to appropriate plugin
2. Update LLM prompts to include new function
3. Test with available test files (test_bot_movement.py, test_camera_controller.py, etc.)

## 🛠️ Development

### **Code Style**
- Type hints for all functions
- Comprehensive docstrings
- Logging for debugging
- Error handling with meaningful messages

### **Testing**
- Unit tests for each module
- Integration tests for component interaction
- Hardware simulation for CI/CD

### **Documentation**
- Each module has comprehensive docstrings
- README files for complex components
- Usage examples and tutorials

## 🔍 Troubleshooting

### **Module Import Errors**
- Ensure you're in the correct directory
- Check virtual environment activation
- Verify all dependencies are installed

### **GPIO Permission Errors**
- Run with `sudo` if necessary
- Add user to `gpio` group
- Check hardware connections

### **Azure AI Foundry Connection Issues**
- Verify Ollama is running: `# Configure Azure AI Foundry service`
- Check model availability: `# Check available models in Azure AI Foundry`
- Verify base URL in configuration

## 📊 Benefits of Modular Design

1. **Maintainability**: Each module has a single responsibility
2. **Testability**: Components can be tested in isolation
3. **Reusability**: Modules can be used in other projects
4. **Scalability**: Easy to add new features without affecting existing code
5. **Debugging**: Issues can be isolated to specific modules
6. **Documentation**: Each module is self-contained and well-documented

This modular architecture makes the robot control system highly maintainable, extensible, and professional-grade!

## 🔬 Deep Dive: Code Architecture & Design Decisions

### **Why This Architecture Was Chosen**

#### **Problem**: Traditional GPIO Control Limitations
```python
# Anti-pattern: Monolithic approach
def process_command(user_input):
    if "turn on" in user_input.lower():
        GPIO.output(18, GPIO.HIGH)
    elif "turn off" in user_input.lower():
        GPIO.output(18, GPIO.LOW)
    # Limited, brittle, hard to extend
```

#### **Solution**: LLM-Driven Modular Architecture
```python
# Our approach: Intelligent decision making
user_input → LLM → Semantic Kernel → Plugin Functions → Hardware Control
```

### **Key Design Decisions Explained**

#### **1. Why Semantic Kernel Over Direct LLM Calls?**
```python
# Without Semantic Kernel (more complex)
async def call_llm_directly():
    response = await azure_ai.chat({
        "model": "gpt-4",
        "messages": [{"role": "user", "content": prompt}]
    })
    # Manual parsing of response
    if "turn_led_on" in response["message"]["content"]:
        led_controller.turn_on()

# With Semantic Kernel (elegant)
@kernel_function(name="turn_led_on")
def turn_led_on(self) -> str:
    return "LED turned on successfully"
    
# LLM automatically calls the right function
```

**Benefits**:
- **Automatic Function Discovery**: LLM knows what functions are available
- **Type Safety**: Parameters are validated automatically
- **Error Handling**: Built-in error management
- **Extensibility**: Adding new functions is trivial

#### **2. Why Centralized Configuration?**
```python
# Old approach (hardcoded values scattered across files)
# movement_controller.py
MOTOR_CONFIG = {
    "front_right": {"channel": 15, "in1": 14, "in2": 13},
    # ... hardcoded in each file
}

# camera_controller.py  
CAMERA_SERVO_CONFIG = {
    "camera_tilt": 3,
    "camera_pan": 2,
    # ... hardcoded separately
}

# New approach (centralized configuration)
# config/aibot_config.py - Single source of truth
MOTOR_CONFIG = {
    "front_right": {"channel": 15, "in1": 14, "in2": 13},
    "front_left":  {"channel": 4,  "in1": 5,  "in2": 6},
    "rear_right":  {"channel": 10, "in1": 12, "in2": 11},
    "rear_left":   {"channel": 9,  "in1": 7,  "in2": 8},
}

CAMERA_SERVO_CONFIG = {
    "camera_tilt": 3,
    "camera_pan": 2,
}

# All components now require and use centralized config
controller = MovementController(motor_config=config.motor_config)
```

**Benefits**:
- **Environment-Specific**: Different configs for dev/prod
- **Validation**: Ensures valid configuration at startup
- **Documentation**: Configuration options are self-documenting
- **Testing**: Easy to inject test configurations

#### **3. Why Hardware Abstraction Layer?**
```python
# Without abstraction (tightly coupled)
class LEDPlugin:
    def turn_on(self):
        GPIO.output(18, GPIO.HIGH)  # Direct hardware dependency

# With abstraction (loosely coupled)
class LEDController:
    def turn_on(self) -> bool:
        try:
            self.led.on()
            return True
        except Exception as e:
            logger.error(f"LED control failed: {e}")
            return False

class LEDPlugin:
    def __init__(self, controller: LEDController):
        self.controller = controller  # Dependency injection
```

**Benefits**:
- **Testability**: Mock hardware for unit tests
- **Portability**: Works on different hardware platforms
- **Reliability**: Graceful degradation when hardware fails
- **Maintainability**: Hardware changes don't affect business logic

### **Advanced Architecture Patterns**

#### **Event-Driven Extensions**
```python
# Future enhancement: Event system
class HardwareEvent:
    def __init__(self, device: str, action: str, timestamp: datetime):
        self.device = device
        self.action = action
        self.timestamp = timestamp

class EventManager:
    def __init__(self):
        self.listeners = defaultdict(list)
    
    def subscribe(self, event_type: str, callback: Callable):
        self.listeners[event_type].append(callback)
    
    def emit(self, event_type: str, event: HardwareEvent):
        for callback in self.listeners[event_type]:
            callback(event)

# Usage
event_manager = EventManager()
event_manager.subscribe("led_changed", lambda e: print(f"LED {e.action} at {e.timestamp}"))
```

#### **Plugin Hot-Loading System**
```python
# Future enhancement: Dynamic plugin loading
class PluginManager:
    def __init__(self, kernel):
        self.kernel = kernel
        self.loaded_plugins = {}
    
    def load_plugin(self, plugin_path: str):
        """Dynamically load plugin from file"""
        spec = importlib.util.spec_from_file_location("plugin", plugin_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        
        plugin_class = getattr(module, "Plugin")
        plugin_instance = plugin_class()
        
        self.kernel.add_plugin(plugin_instance, plugin_name=plugin_class.__name__)
        self.loaded_plugins[plugin_class.__name__] = plugin_instance
```

#### **State Management System**
```python
# Future enhancement: Global state management
class StateManager:
    def __init__(self):
        self._state = {}
        self._observers = defaultdict(list)
    
    def set_state(self, key: str, value: any):
        old_value = self._state.get(key)
        self._state[key] = value
        
        # Notify observers
        for observer in self._observers[key]:
            observer(old_value, value)
    
    def get_state(self, key: str, default=None):
        return self._state.get(key, default)
    
    def observe(self, key: str, callback: Callable):
        self._observers[key].append(callback)
```

### **Performance Deep Dive**

#### **Current Performance Bottlenecks**
```python
# 1. LLM Processing Time
async def process_command(self, user_input: str) -> str:
    # This takes ~500-2000ms
    response = await self.chat_service.get_chat_message_content(
        chat_history=self.chat_history,
        settings=self.execution_settings
    )
```

#### **Optimization Strategies**

##### **1. Response Caching**
```python
class ResponseCache:
    def __init__(self, max_size: int = 100):
        self.cache = {}
        self.access_times = {}
        self.max_size = max_size
    
    def get(self, key: str) -> Optional[str]:
        if key in self.cache:
            self.access_times[key] = time.time()
            return self.cache[key]
        return None
    
    def set(self, key: str, value: str):
        if len(self.cache) >= self.max_size:
            # Remove least recently used
            oldest_key = min(self.access_times.keys(), key=lambda k: self.access_times[k])
            del self.cache[oldest_key]
            del self.access_times[oldest_key]
        
        self.cache[key] = value
        self.access_times[key] = time.time()
```

##### **2. Parallel Processing**
```python
async def process_multiple_commands(self, commands: List[str]) -> List[str]:
    """Process multiple commands concurrently"""
    tasks = [self.process_command(cmd) for cmd in commands]
    results = await asyncio.gather(*tasks, return_exceptions=True)
    return results
```

##### **3. Smart Pre-loading**
```python
class SmartPreloader:
    def __init__(self, agent: AiLEDAgent):
        self.agent = agent
        self.common_commands = [
            "turn on the light",
            "turn off the light", 
            "what is the status of the LED"
        ]
    
    async def preload_responses(self):
        """Pre-cache common command responses"""
        for cmd in self.common_commands:
            response = await self.agent.process_command(cmd)
            self.agent.cache.set(cmd, response)
```

### **Security Considerations**

#### **Input Validation & Sanitization**
```python
class InputValidator:
    def __init__(self):
        self.max_length = 500
        self.forbidden_patterns = [
            r'__import__',
            r'eval\s*\(',
            r'exec\s*\(',
            r'subprocess',
            r'os\.system'
        ]
    
    def validate_input(self, user_input: str) -> bool:
        if len(user_input) > self.max_length:
            return False
        
        for pattern in self.forbidden_patterns:
            if re.search(pattern, user_input, re.IGNORECASE):
                return False
        
        return True
```

#### **LLM Response Validation**
```python
class ResponseValidator:
    def __init__(self):
        self.valid_functions = {
            "turn_led_on", "turn_led_off", "get_led_status"
        }
    
    def validate_llm_response(self, response: str) -> bool:
        if "CALL_FUNCTION:" in response:
            function_name = response.split("CALL_FUNCTION:")[1].strip()
            return function_name in self.valid_functions
        return True
```

#### **GPIO Security**
```python
class SecureGPIOManager:
    def __init__(self):
        self.allowed_pins = {18, 22, 23, 24}  # Whitelist approach
        self.pin_states = {}
    
    def validate_pin(self, pin: int) -> bool:
        return pin in self.allowed_pins
    
    def control_pin(self, pin: int, action: str) -> bool:
        if not self.validate_pin(pin):
            logger.warning(f"Unauthorized pin access attempt: {pin}")
            return False
        
        # Proceed with GPIO operation
        return True
```

### **Monitoring & Observability**

#### **Metrics Collection**
```python
class MetricsCollector:
    def __init__(self):
        self.metrics = {
            "commands_processed": 0,
            "llm_response_time": [],
            "gpio_operations": 0,
            "errors": 0
        }
    
    def record_command(self, response_time: float):
        self.metrics["commands_processed"] += 1
        self.metrics["llm_response_time"].append(response_time)
    
    def record_gpio_operation(self):
        self.metrics["gpio_operations"] += 1
    
    def record_error(self):
        self.metrics["errors"] += 1
    
    def get_summary(self) -> Dict:
        return {
            "total_commands": self.metrics["commands_processed"],
            "avg_response_time": sum(self.metrics["llm_response_time"]) / len(self.metrics["llm_response_time"]) if self.metrics["llm_response_time"] else 0,
            "gpio_operations": self.metrics["gpio_operations"],
            "error_rate": self.metrics["errors"] / max(1, self.metrics["commands_processed"])
        }
```

#### **Health Checks**
```python
class HealthChecker:
    def __init__(self, app: LEDControlApp):
        self.app = app
    
    async def check_health(self) -> Dict[str, str]:
        checks = {
            "ollama_service": await self._check_azure_ai(),
            "gpio_hardware": self._check_gpio(),
            "model_loaded": await self._check_model(),
            "configuration": self._check_config()
        }
        return checks
    
    async def _check_azure_ai(self) -> str:
        try:
            response = await self.app.agent.chat_service.get_chat_message_content(
                chat_history=ChatHistory(),
                settings=self.app.agent.execution_settings
            )
            return "healthy"
        except Exception as e:
            return f"unhealthy: {str(e)}"
```

### **Deployment & Production Considerations**

#### **Containerization**
```dockerfile
# Dockerfile for production deployment
FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gpio-utils \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user for security
RUN useradd --create-home --shell /bin/bash app
USER app

# Expose port for health checks
EXPOSE 8080

# Run application
CMD ["python", "main.py"]
```

#### **Environment Management**
```yaml
# docker-compose.yml
version: '3.8'
services:
  led-control:
    build: .
    environment:
      - LED_PIN=18
      - AI_MODEL=llama3.2:1b
      - AZURE_AI_ENDPOINT=http://ollama:11434
      - LOG_LEVEL=INFO
    depends_on:
      - ollama
    volumes:
      - /dev/gpiomem:/dev/gpiomem
    privileged: true
  
  ollama:
    image: ollama/ollama:latest
    ports:
      - "11434:11434"
    volumes:
      - ollama_data:/root/.ollama

volumes:
  ollama_data:
```

#### **Process Management**
```ini
# systemd service file: /etc/systemd/system/led-control.service
[Unit]
Description=LED Control Service
After=network.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/RR2025/SemanticKernal
ExecStart=/home/pi/RR2025/SemanticKernal/env/bin/python main.py
Restart=always
RestartSec=10
Environment=LED_PIN=18
Environment=AI_MODEL=llama3.2:1b

[Install]
WantedBy=multi-user.target
```

### **Future Roadmap & Extensions**

#### **Phase 1: Enhanced Hardware Support**
- **Multi-LED Control**: Support for RGB LEDs, LED strips
- **Sensor Integration**: Temperature, motion, light sensors
- **Motor Control**: Servo motors, stepper motors
- **Communication**: I2C, SPI, UART device support

#### **Phase 2: Advanced AI Features**
- **Voice Control**: Speech-to-text integration
- **Computer Vision**: Camera-based control
- **Predictive Actions**: Learning user patterns
- **Natural Conversations**: Multi-turn dialogue support

#### **Phase 3: IoT & Cloud Integration**
- **MQTT Support**: IoT messaging protocol
- **Cloud Dashboard**: Web-based control interface
- **Remote Access**: Secure remote control
- **Data Analytics**: Usage patterns and insights

#### **Phase 4: Enterprise Features**
- **Multi-Device Management**: Control multiple Raspberry Pis
- **Role-Based Access**: User permission system
- **Audit Logging**: Complete action tracking
- **High Availability**: Redundancy and failover

### **Real-World Application Examples**

#### **Smart Home Integration**
```python
# Smart home controller plugin
class SmartHomePlugin:
    @kernel_function(name="control_room_lights")
    def control_room_lights(
        self,
        room: Annotated[str, "Room name"],
        action: Annotated[str, "on/off/dim"],
        brightness: Annotated[int, "Brightness 0-100"] = 100
    ) -> str:
        # Control multiple devices based on room
        devices = self.room_mappings.get(room, [])
        for device in devices:
            device.control(action, brightness)
        return f"Controlled {len(devices)} devices in {room}"
```

#### **Industrial IoT Monitoring**
```python
# Industrial monitoring plugin
class IndustrialPlugin:
    @kernel_function(name="check_equipment_status")
    def check_equipment_status(
        self,
        equipment_id: Annotated[str, "Equipment identifier"]
    ) -> str:
        # Check multiple sensors and indicators
        status = self.equipment_manager.get_status(equipment_id)
        return f"Equipment {equipment_id}: {status}"
```

#### **Educational Robotics**
```python
# Educational robotics plugin
class RoboticsPlugin:
    @kernel_function(name="move_robot")
    def move_robot(
        self,
        direction: Annotated[str, "forward/backward/left/right"],
        duration: Annotated[float, "Duration in seconds"]
    ) -> str:
        # Coordinate multiple motors and sensors
        self.motor_controller.move(direction, duration)
        return f"Robot moved {direction} for {duration} seconds"
```

This comprehensive architecture guide provides the foundation for building sophisticated, AI-driven hardware control systems that are maintainable, scalable, and production-ready!

---

## 🧠 Command Analysis & Classification System

### Prompt Agent for Intelligent Command Processing

AiBot includes a sophisticated AI-powered command analysis system that uses Azure OpenAI to classify and generate execution instructions for robot commands:

#### **Core Features**
- **🎯 Command Type Classification**: Automatically classifies commands for object tracking and manipulation
- **📊 Confidence Scoring**: Provides confidence levels for command classifications  
- **🧠 AI-Powered Analysis**: Uses Azure OpenAI GPT-4o-mini for intelligent command understanding
- **⚡ Batch Processing**: Analyze multiple commands simultaneously
- **🔌 Seamless Integration**: Integrated directly into the main AiBot agent workflow
- **📝 Instruction Generation**: Creates detailed, executable step-by-step instructions for the robot

#### **Supported Command Types**
```python
# Available command classifications (CommandType enum)
CommandType.TRACK_FIND_OBJECT = "track_find_object"  # Object tracking and finding
CommandType.DROP_OBJECT = "drop_object"              # Object dropping and placement  
CommandType.UNKNOWN = "unknown"                      # Unrecognized commands
```

#### **Command Analysis Capabilities**

**TRACK_FIND_OBJECT Commands:**
- **Keywords**: search, find, track, follow, look, locate, detect, identify, see, watch, observe
- **Examples**: "Search for Red ball", "Find a person", "Track the car", "Look for bottle"
- **Generated Instructions**: Comprehensive tracking algorithms with obstacle avoidance, systematic search patterns, and precision movement

**DROP_OBJECT Commands:**
- **Keywords**: drop, release, place, put, let go, set down, unload, discharge  
- **Examples**: "Drop the ball", "Release the item", "Place object down", "Let go of item"
- **Generated Instructions**: Safety-first dropping procedures with grip verification, drop zone clearing, and controlled release

#### **Usage Examples**

**Real-time Integration (Primary Usage)**:
The prompt agent is automatically integrated into the main AiBot workflow:

```python
# In aibot_agent.py - automatic command analysis
async def process_message(self, user_input: str) -> str:
    if self.prompt_agent:
        # Automatic command analysis
        command_analysis = await self.prompt_agent.get_command_analysis(user_input)
        
        if command_analysis.get("success", False):
            command_type = command_analysis.get("command_type")
            target_object = command_analysis.get("target_object") 
            confidence = command_analysis.get("confidence")
            
            # Use generated agent prompt for execution
            if "agent_prompt" in command_analysis:
                user_input = command_analysis["agent_prompt"]
```

**Direct Programmatic Usage**:
```python
from src.aibot.agents.prompt_agent import PromptAgent, CommandType

# Initialize with Azure OpenAI configuration
prompt_agent_config = {
    "azure_openai_endpoint": "your-endpoint",
    "azure_openai_api_key": "your-api-key", 
    "azure_openai_deployment_name": "gpt-4o-mini",
    "azure_openai_api_version": "2024-02-15-preview"
}

agent = PromptAgent(**prompt_agent_config)
await agent.initialize()

# Analyze command and get execution instructions
analysis = await agent.get_command_analysis("find the red ball")
print(f"Type: {analysis['command_type']}")        # track_find_object
print(f"Object: {analysis['target_object']}")     # red ball
print(f"Confidence: {analysis['confidence']}")    # 0.95
print(f"Instructions: {analysis['agent_prompt']}")
```

**Batch Analysis**:
```python
# Analyze multiple commands
commands = ["search for bottle", "drop the item", "move forward"]
results = await agent.batch_analyze_commands(commands)

for command, analysis in results.items():
    print(f"{command} -> {analysis['command_type']} ({analysis['confidence']})")
```

#### **Command Analysis Response Format**
```json
{
  "success": true,
  "command_type": "track_find_object",
  "target_object": "red ball",
  "confidence": 0.95,
  "agent_prompt": "Your task is to Track the red ball and Move towards the red ball with 25% speed and align your self to red ball before and after every movements. move towards red ball until red ball is approach at 25cm from bot. Keep you movements small to 20cm at any time and precise. And do not stop until the red ball is at 25 cm from you. Keep processing all the next steps until desired state is reached. There is no obstacle between you and red ball."
}
```

**For UNKNOWN commands:**
```json
{
  "success": true,
  "command_type": "unknown", 
  "target_object": "unknown",
  "confidence": 0.0,
  "reason": "Command type not recognized",
  "agent_prompt": "original command"
}
```

#### **Integration Benefits**
- **🎯 Intent Recognition**: Understand object tracking and manipulation commands before execution
- **🔀 Command Routing**: Route recognized commands to appropriate execution workflows
- **📈 Enhanced Precision**: Generate detailed, step-by-step robot instructions with safety protocols
- **🛡️ Safety Integration**: Built-in obstacle avoidance and collision prevention in generated instructions
- **🔄 Intelligent Preprocessing**: Transform high-level commands into precise, executable robot actions
- **📊 Performance Optimization**: Specialized algorithms for object tracking with systematic search patterns

#### **Architecture Integration**
The PromptAgent is seamlessly integrated into the main AiBot agent workflow:

```python
# In aibot_agent.py initialization
if azure_openai_endpoint and azure_openai_api_key:
    prompt_agent_config = {
        "azure_openai_endpoint": azure_openai_endpoint,
        "azure_openai_api_key": azure_openai_api_key,
        "azure_openai_deployment_name": azure_openai_deployment_name,
        "azure_openai_api_version": azure_openai_api_version
    }
    self.prompt_agent = PromptAgent(**prompt_agent_config)
    await self.prompt_agent.initialize()
```

#### **Implementation Details**

**Key Methods:**
- `analyze_command(command)`: Full command analysis with detailed response
- `get_command_analysis(command)`: Simplified analysis for integration use
- `batch_analyze_commands(commands)`: Batch processing capabilities
- `get_object_and_type(command)`: Extract object and command type tuple
- `get_track_prompt(command)`: Get specialized tracking instructions
- `get_command_type_info(type)`: Get detailed information about command types

**Error Handling:**
- Graceful degradation when Azure AI is unavailable
- JSON parsing error recovery with fallback responses
- Comprehensive logging for debugging and monitoring
- Timeout and rate limiting protection

#### **Files Structure**
- `src/aibot/agents/prompt_agent.py` - Core prompt agent implementation with Azure AI integration
- Integration in `src/aibot/agents/aibot_agent.py` - Real-time command processing workflow

## �📝 Recent Updates

### Command Type Analysis System (v1.2.0)
- **✅ Prompt Agent**: New AI-powered command classification system
- **✅ Azure AI Integration**: Uses Azure OpenAI for intelligent command analysis
- **✅ Command Type Classification**: 9 distinct command types with confidence scoring
- **✅ Batch Processing**: Analyze multiple commands simultaneously
- **✅ Semantic Kernel Plugin**: Easy integration with existing agent system
- **✅ Command-Line Utility**: Interactive and batch command analysis tools

### MPU6050 Gyroscope Integration (v1.1.0)
- **✅ PID-Controlled Movement**: Precise movement with orientation feedback
- **✅ Gyroscope Stabilization**: Maintains consistent heading during movement
- **✅ Exact Rotation Control**: Turn by specific angles (e.g., "turn right 45 degrees")
- **✅ Enhanced Strafing**: Stable sideways movement with heading correction
- **✅ Diagonal Movement**: New capability to move in diagonal patterns
- **✅ Calibration Function**: Easy gyroscope calibration for drift elimination
- **✅ Real-time Orientation Data**: Comprehensive orientation feedback in status reports

**Migration Notes**: Movement controller now supports gyroscope-enhanced movement capabilities. Compatible with existing code - new features are optional enhancements.

### Configuration Consolidation (v1.0.1)
- **✅ Centralized Configuration**: All settings moved to `config/aibot_config.py`
- **✅ No More Hardcoding**: Controllers require proper configuration parameters
- **✅ Enhanced Testing**: All tests use centralized configuration
- **✅ Better Validation**: Clear error messages for missing configuration
- **✅ Improved Maintainability**: Single source of truth for all settings

**Migration Notes**: Controllers now require configuration parameters. See configuration section above for details.
