# AiBot - Configuration Guide

## 🔧 Configuration Overview

Edit `config/aibot_config.py` to customize your setup. All configuration options are centralized in this single file.

## Configuration Sections

### Orchestrator Configuration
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
```

### AI Configuration
```python
# =============================================================================
# AI CONFIGURATION
# =============================================================================
AZURE_AI_ENDPOINT = "your_azure_ai_endpoint"
AZURE_AI_API_KEY = "your_api_key"
AI_MODEL = "gpt-4"
```

### Hardware Configuration
```python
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

# Arm & Gripper Servo Configuration
ARM_GRIPPER_SERVO_CONFIG = {
    "arm_vertical": 1,  # Arm vertical movement on channel 1
    "gripper": 0,       # Gripper control on channel 0
}

# Servo Specifications
SERVO_MIN_PULSE = 500      # Minimum pulse width in microseconds
SERVO_MAX_PULSE = 2500     # Maximum pulse width in microseconds
SERVO_MIN_ANGLE = 0        # Minimum angle in degrees
SERVO_MAX_ANGLE = 180      # Maximum angle in degrees

# Servo Movement Limits (prevent mechanical stress)
SERVO_MOVEMENT_LIMITS = {
    "camera_tilt": {"min": 30, "max": 150},
    "camera_pan":  {"min": 30, "max": 150},
    "arm_vertical": {"min": 40, "max": 140},
    "gripper": {"min": 20, "max": 160}
}
```

### Distance Movement Configuration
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

### Logging Configuration
```python
# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================
LOG_LEVEL = "INFO"         # DEBUG, INFO, WARNING, ERROR
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
```

### Application Settings
```python
# =============================================================================
# APPLICATION SETTINGS
# =============================================================================
MAX_RETRIES = 3
TIMEOUT_SECONDS = 30
```

### Camera Configuration
```python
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

## Configuration Parameters

### Connection Settings
- **ORCHESTRATOR_URL**: WebSocket URL for orchestrator communication
- **AGENT_ID**: Unique identifier for this robot instance
- **HEARTBEAT_INTERVAL**: How often to send heartbeat messages (seconds)
- **MAX_RECONNECT_ATTEMPTS**: Number of reconnection attempts (-1 = unlimited)

### Hardware Settings
- **PCA9685_ADDRESS**: I2C address of the PWM driver (default: 0x40)
- **PCA9685_FREQUENCY**: PWM frequency in Hz (default: 50)
- **MOTOR_CONFIG**: Channel assignments for each motor
- **CAMERA_SERVO_CONFIG**: Channel assignments for camera servos
- **ARM_GRIPPER_SERVO_CONFIG**: Channel assignments for arm and gripper servos

### Movement Settings
- **WHEEL_CONFIG**: Physical wheel specifications for distance calculations
- **MOTOR_PERFORMANCE**: RPM mapping and efficiency factors
- **SERVO_MOVEMENT_LIMITS**: Safe operating ranges for servos

### AI Settings
#### AI Configuration Section

- **AZURE_AI_ENDPOINT**: Azure AI Foundry endpoint URL
- **AZURE_AI_API_KEY**: Your Azure AI Foundry API key
- **AI_MODEL**: LLM model to use (recommend gpt-4 or gpt-3.5-turbo)

### System Settings
- **LOG_LEVEL**: Logging verbosity (DEBUG, INFO, WARNING, ERROR)
- **MAX_RETRIES**: Number of retry attempts for operations
- **TIMEOUT_SECONDS**: Default timeout for operations

## Environment Variables

You can also configure some settings via environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `AZURE_AI_ENDPOINT` | `your_azure_ai_endpoint` | Azure AI Foundry endpoint URL |
| `AZURE_AI_API_KEY` | `your_api_key` | Azure AI Foundry API key |
| `AI_MODEL` | `gpt-4` | AI model name |
| `LOG_LEVEL` | `INFO` | Logging level |
| `MAX_RETRIES` | `3` | Maximum retry attempts |
| `TIMEOUT_SECONDS` | `30` | Operation timeout |

## Customization Tips

### For Different Hardware
- Adjust `MOTOR_CONFIG` for different motor driver wiring
- Modify `CAMERA_SERVO_CONFIG` for different camera setups
- Update `ARM_GRIPPER_SERVO_CONFIG` for different arm/gripper hardware
- Change `WHEEL_CONFIG` for different wheel sizes

### For Performance Tuning
- Increase `PCA9685_FREQUENCY` for smoother servo movement
- Adjust `MOTOR_PERFORMANCE` mapping based on your motors
- Tune `SERVO_MOVEMENT_LIMITS` to prevent mechanical stress

### For Development
- Set `LOG_LEVEL` to `DEBUG` for detailed logging
- Increase `TIMEOUT_SECONDS` for slower hardware
- Enable camera simulation for testing without hardware
