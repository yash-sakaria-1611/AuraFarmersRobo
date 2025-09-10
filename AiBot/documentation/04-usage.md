# AiBot - Usage Guide

## 🎮 Operation Modes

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
🔹 You: move forward
🤖 Agent: Moving forward for 1 second.

🔹 You: help
🤖 Agent: [Shows available commands]

🔹 You: quit
👋 Goodbye!
```

## Supported Commands

### 🚗 Movement Commands (Enhanced with MPU6050)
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

### 🎯 Precise Distance Movement Commands

AiBot features precise distance-based movement that calculates time and distance based on wheel diameter and motor power:

**Distance-Based Movement Capabilities:**
- **Forward Distance Movement**: Move exactly specified distances (millimeters) forward with estimation feedback
- **Backward Distance Movement**: Move exactly specified distances (millimeters) backward with estimation feedback
- **Distance Calculation**: Real-time calculation of approximate distance traveled based on motor power and wheel configuration
- **Time Calculation**: Automatic determination of movement duration needed for target distances
- **Performance Monitoring**: Compare target vs. estimated actual distances for accuracy assessment
- **Calibration Support**: Built-in calibration functions to improve distance estimation accuracy over time

**Example Commands:**
- `"move forward 300 millimeters"` / `"move forward 30 cm"`
- `"move backward 150 millimeters"` / `"move backward 15 cm"`
- `"move forward exactly 200mm at 60% speed"`
- `"move backward 50mm slowly"`
- `"calibrate distance movement"` / `"test movement accuracy"`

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

### 📷 Camera Commands
- `"pan camera left"` / `"pan camera right"`
- `"tilt camera up"` / `"tilt camera down"`
- `"center camera"` / `"reset camera position"`
- `"set camera position to 90 degrees"`
- `"perform security scan"` / `"sweep the area"`
- `"track target smoothly"`

### 🦾 Robotic Arm & Gripper Commands

AiBot includes a servo-controlled robotic arm with vertical movement and precision gripper for object manipulation:

**Arm Control Commands:**
- `"move arm up"` / `"raise the arm"` - Move arm to up position (140°)
- `"move arm down"` / `"lower the arm"` - Move arm to down position (40°)
- `"move arm to middle"` / `"center the arm"` - Move arm to middle position (90°)
- `"set arm angle to 120"` - Move arm to specific angle (40-140° range)

**Gripper Control Commands:**
- `"open gripper"` / `"open the gripper"` - Open gripper to maximum position (160°)
- `"close gripper"` / `"close the gripper"` - Close gripper to minimum position (20°)
- `"set gripper to 50%"` - Set gripper to specific percentage (0-100%)

**Combined Manipulation Commands:**
- `"grab object"` / `"pick up object"` - Lower arm and close gripper sequence
- `"drop object"` / `"release object"` - Open gripper and raise arm sequence
- `"wave gesture"` / `"wave hello"` - Perform greeting wave motion
- `"arm and gripper status"` - Get current positions and states

**Arm & Gripper Features:**
- **Smooth Movement**: Configurable duration for smooth servo transitions
- **Safety Limits**: Hardware-enforced position limits (arm: 40-140°, gripper: 20-160°)
- **Position Feedback**: Real-time position and state reporting
- **Gesture Sequences**: Pre-programmed manipulation patterns
- **Precise Control**: Angle-based positioning with 1° precision

### 🔍 Object Detection Commands

Once object detection is initialized, you can use:
- `"initialize object detection"` - Set up the Hailo NPU
- `"what do you see?"` - Detect all objects in view
- `"look for a person"` - Search for specific objects
- `"start tracking person"` - Begin tracking an object
- `"what are you tracking?"` - Get tracking status
- `"stop tracking"` - Stop object tracking

### 🎯 MPU6050-Enhanced Movement

AiBot features precision movement control using MPU6050 gyroscope/accelerometer feedback with PID control:

**Enhanced Movement Capabilities:**
- **Straight-Line Precision**: Maintains exact heading during forward/backward movement
- **Precise Angle Rotation**: Turn exact degrees (e.g., "turn right 45 degrees")
- **Absolute Heading Control**: Rotate to specific compass orientation
- **Stabilized Strafing**: Prevents unwanted rotation during sideways movement
- **Diagonal Movement**: Efficient 45° diagonal patterns in all directions
- **Orientation Awareness**: Real-time data about robot's current orientation
- **PID-Controlled Motion**: Closed-loop control for consistent movement
- **Calibration Capability**: Sensor drift elimination for long-term accuracy

**Example Commands:**
- `"move forward with heading correction"` - Straight-line movement with gyro feedback
- `"turn right 45 degrees precisely"` - Exact angle-based rotation
- `"rotate to 90 degrees heading"` - Face a specific absolute direction
- `"rotate clockwise 90 degrees"` - Precise clockwise rotation by degrees
- `"rotate counter-clockwise 45 degrees"` - Precise counter-clockwise rotation by degrees
- `"move diagonal forward-right"` - 45° diagonal movement pattern
- `"move diagonal backward-left"` - Backward diagonal movement patterns
- `"strafe left with orientation lock"` - Lateral movement with heading maintenance
- `"calibrate gyroscope"` - Reset sensor calibration on level surface
- `"what's my current orientation?"` - Get complete orientation information

## Multi-Command Sequences

AiBot can execute multiple commands in sequence:
- `"make a square"` - Executes a sequence of forward and right turn movements
- `"move forward then turn right"` - Executes movement commands sequentially  
- `"patrol mode"` - Executes multiple movement patterns in sequence

**Features:**
- **Sequential Execution**: Commands are executed one after another with safety delays
- **Error Handling**: If one command fails, execution continues with the next
- **Auto-Stop Safety**: Movement commands still auto-stop after 1 second each

## Safety Features

- **Auto-Stop Mechanism**: All movements automatically stop after 1 second
- **Error Handling**: Graceful handling of hardware failures
- **Calibration**: Built-in sensor calibration routines
- **Status Monitoring**: Real-time status and orientation feedback
