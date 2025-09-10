#!/usr/bin/env python3
"""
AiBot Configuration File
Edit this file to customize your AiBot settings.
All configuration options are centralized here for easy management.
"""

# =============================================================================
# ORCHESTRATOR CONFIGURATION
# =============================================================================
# Set to None for interactive mode only, or provide WebSocket URL for orchestrator mode
ORCHESTRATOR_URL = "ws://bot1.local:8765"  # Change this to your orchestrator URL
AGENT_ID = "bot2"                    # Change this to your desired agent ID
HEARTBEAT_INTERVAL = 30                    # Heartbeat interval in seconds
MAX_RECONNECT_ATTEMPTS = -1                # -1 for unlimited reconnection attempts
RECONNECT_DELAY = 5                        # Delay between reconnection attempts in seconds

# WebSocket Configuration
WEBSOCKET_PING_INTERVAL = 20               # WebSocket ping interval in seconds
WEBSOCKET_PING_TIMEOUT = 10                # WebSocket ping timeout in seconds
WEBSOCKET_CLOSE_TIMEOUT = 10               # WebSocket close timeout in seconds

# =============================================================================
# AI CONFIGURATION
# =============================================================================
# Azure OpenAI Configuration
AZURE_OPENAI_API_KEY = ""                  # Set your Azure OpenAI API key
AZURE_OPENAI_ENDPOINT = ""                 # Set your Azure OpenAI endpoint (base URL only)
AZURE_OPENAI_API_VERSION = "2024-02-15-preview"  # Azure API version
AZURE_OPENAI_DEPLOYMENT_NAME = "gpt-5-mini"     # Your deployment name in Azure

# =============================================================================
# HARDWARE CONFIGURATION
# =============================================================================

# GPIO Configuration
LED_PIN = 18                               # GPIO pin for LED control

# PCA9685 PWM Driver Configuration
PCA9685_ADDRESS = 0x40                     # I2C address for PCA9685 (default: 0x40)
PCA9685_FREQUENCY = 50                     # PWM frequency in Hz (default: 50Hz for servos)

# Motor Configuration (4-wheel mecanum setup)
MOTOR_CONFIG = {
    "front_right":  {"channel": 10, "in1": 12, "in2": 11},
    "front_left":   {"channel": 9,  "in1": 7,  "in2": 8},
    "rear_right": {"channel": 15, "in1": 14, "in2": 13},
    "rear_left":  {"channel": 4,  "in1": 5,  "in2": 6},
}

# Camera Servo Configuration
CAMERA_SERVO_CONFIG = {
    "camera_tilt": 3,  # Tilt servo on channel 3
    "camera_pan": 2,   # Pan servo on channel 2
}

# Arm and Gripper Servo Configuration
ARM_GRIPPER_SERVO_CONFIG = {
    "arm_vertical": 1,  # Arm up/down movement on channel 1
    "gripper": 0,       # Gripper open/close on channel 0
}

# Wheel Configuration for Distance Calculation
WHEEL_CONFIG = {
    "diameter_mm": 60,                     # Wheel diameter in millimeters (adjust for your wheels)
    "circumference_mm": None,              # Will be calculated automatically
    "encoder_counts_per_revolution": None, # Set if using encoders (not implemented yet)
    "gear_ratio": 1.0,                     # Motor gear ratio (1.0 = direct drive)
}

# Motor Performance Configuration
# Based on 110 RPM Half Metal Gear BO Motors from Robu
# Operating Voltage: 3-6V DC, Rated Speed: 110 RPM, Rated Torque: 1 Kgcm
MOTOR_PERFORMANCE = {
    "power_to_rpm_mapping": {
        0: 0, # interpolated
        10: 47, # interpolated
        20: 93, # interpolated
        30: 140, # measured
        40: 181, # measured
        50: 197, # measured
        60: 207, # measured
        70: 210, # measured
        80: 223, # measured
        90: 229, # measured
        100: 239, # measured
    },
    "efficiency_factor": 1.09,  # Account for mechanical losses, load, friction
    "load_factor": 0.90,        # Factor for robot weight and surface friction
    "acceleration_time": 0.1,   # Time to reach target speed (seconds)
    "deceleration_time": 0.05   # Time to stop from target speed (seconds)
}

# Servo Specifications (SG90 servo parameters)
SERVO_MIN_PULSE = 500      # Minimum pulse width in microseconds
SERVO_MAX_PULSE = 2500     # Maximum pulse width in microseconds
SERVO_MIN_ANGLE = 0        # Minimum angle in degrees
SERVO_MAX_ANGLE = 180      # Maximum angle in degrees

# Servo Movement Limits (prevent mechanical stress)
SERVO_MOVEMENT_LIMITS = {
    "camera_tilt": {"min": 30, "max": 150},  # Prevent over-rotation
    "camera_pan":  {"min": 45, "max": 150},   # Full range for environmental scanning
    "arm_vertical": {"min": 0, "max": 160}, # Arm up/down movement limits
    "gripper": {"min": 15, "max": 150}       # Gripper open/close limits
}

GRIPPER_OPEN_ANGLE = 90   # Angle to open gripper
GRIPPER_CLOSED_ANGLE = 15  # Angle to close gripper
ARM_DOWN_ANGLE = 10    # Angle to lower arm
ARM_UP_ANGLE = 140    # Angle to raise arm
ARM_MIDDLE_ANGLE = 90  # Angle for arm middle/neutral position

# Safe position angles for initialization
ARM_SAFE_ANGLE = 140    # Safe starting position for arm (slightly raised)
GRIPPER_SAFE_ANGLE = 15  # Safe starting position for gripper (closed)

# Default angle values for operations
DEFAULT_SERVO_ANGLE = 90  # Default angle when servo position is unknown
GRAB_APPROACH_HEIGHT = 40  # Default height for grab sequence approach
DROP_HEIGHT = 50  # Default height for drop sequence

# State detection thresholds
GRIPPER_CLOSED_THRESHOLD = 45  # Angle below which gripper is considered closed
GRIPPER_OPEN_THRESHOLD = 135   # Angle above which gripper is considered open
ARM_DOWN_THRESHOLD = 60        # Angle below which arm is considered down
ARM_UP_THRESHOLD = 120         # Angle above which arm is considered up

# =============================================================================
# CAMERA CONFIGURATION
# =============================================================================
# Camera Resolution and Performance Settings
CAMERA_RESOLUTION = (1280, 1280)            # Camera resolution (width, height)
CAMERA_FRAMERATE = 30                      # Camera framerate in FPS
CAMERA_FORMAT = "RGB888"                   # Camera format (RGB888, BGR888, etc.)
CAMERA_ROTATION = 0                        # Camera rotation in degrees

# Camera Capture Settings
CAMERA_DEVICE_ID = 0                       # OpenCV camera device ID (usually 0)
CAMERA_STABILIZATION_DELAY = 1.0           # Time to wait for camera stabilization in seconds

# Simulation Mode Settings
SIMULATION_TEXT = "SIMULATION MODE"        # Text displayed in simulation frames
SIMULATION_FONT = "HERSHEY_SIMPLEX"        # Font for simulation text
SIMULATION_FONT_SCALE = 1                  # Font scale for simulation text
SIMULATION_FONT_COLOR = (255, 255, 255)   # Font color (white) for simulation text
SIMULATION_FONT_THICKNESS = 2             # Font thickness for simulation text

# Performance and Threading Settings
CAPTURE_TIMEOUT = 2.0                      # Timeout for capture thread join in seconds
FPS_UPDATE_INTERVAL = 1.0                  # FPS calculation update interval in seconds

# =============================================================================
# LOGGING CONFIGURATION
# =============================================================================
LOG_LEVEL = "INFO"                         # DEBUG, INFO, WARNING, ERROR
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# =============================================================================
# APPLICATION SETTINGS
# =============================================================================
MAX_RETRIES = 3                            # Maximum retry attempts for operations
TIMEOUT_SECONDS = 30                       # General timeout for operations
