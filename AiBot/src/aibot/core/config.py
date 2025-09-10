#!/usr/bin/env python3
"""
Configuration Module
Contains configuration settings for the LED control application.
"""

import os
import sys
from dataclasses import dataclass
from typing import Optional

# Local debug control - change this to True/False to control debug logging
show_debug_logs = False


@dataclass
class AppConfig:
    """Application configuration settings."""
    
    # GPIO Configuration
    led_pin: int = 18
    
    # Movement Configuration
    pca9685_address: int = 0x40
    pca9685_frequency: int = 50
    motor_config: dict = None  # Will be set in __post_init__
    wheel_config: dict = None  # Will be set in __post_init__
    motor_performance: dict = None  # Will be set in __post_init__
    
    # Camera Configuration
    camera_servo_config: dict = None  # Will be set in __post_init__
    servo_min_pulse: int = 500
    servo_max_pulse: int = 2500
    servo_min_angle: int = 0
    servo_max_angle: int = 180
    servo_movement_limits: dict = None  # Will be set in __post_init__
    
    # Arm and Gripper Configuration
    arm_gripper_servo_config: dict = None  # Will be set in __post_init__
    
    # AI Configuration - Azure OpenAI only
    azure_openai_api_key: Optional[str] = None
    azure_openai_endpoint: Optional[str] = None
    azure_openai_api_version: str = "2024-02-15-preview"
    azure_openai_deployment_name: str = "gpt-4"
    
    # Orchestrator Configuration
    orchestrator_url: Optional[str] = None  # Set in config or by command-line mode
    agent_id: Optional[str] = "rpi5_agent"
    heartbeat_interval: int = 30
    max_reconnect_attempts: int = -1  # -1 for unlimited
    reconnect_delay: int = 5
    
    # WebSocket Configuration
    websocket_ping_interval: int = 20
    websocket_ping_timeout: int = 10
    websocket_close_timeout: int = 10
    
    # Logging Configuration
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Application Settings
    max_retries: int = 3
    timeout_seconds: int = 30
    
    def __post_init__(self):
        """Set configurations only from loaded config file values"""
        # Only use values from config file, no defaults
        pass
    
    @classmethod
    def from_env(cls) -> "AppConfig":
        """Create configuration from environment variables and config file."""
        
        # Try to load from config file first
        config_values = cls._load_config_file()
        
        return cls(
            # GPIO Configuration
            led_pin=int(os.getenv("LED_PIN", config_values.get("LED_PIN"))),
            
            # PCA9685 Configuration
            pca9685_address=int(os.getenv("PCA9685_ADDRESS", config_values.get("PCA9685_ADDRESS"))),
            pca9685_frequency=int(os.getenv("PCA9685_FREQUENCY", config_values.get("PCA9685_FREQUENCY"))),
            
            # Motor Configuration
            motor_config=config_values.get("MOTOR_CONFIG"),
            
            # Wheel and Motor Performance Configuration
            wheel_config=config_values.get("WHEEL_CONFIG"),
            motor_performance=config_values.get("MOTOR_PERFORMANCE"),
            
            # Servo Configuration
            camera_servo_config=config_values.get("CAMERA_SERVO_CONFIG"),
            servo_min_pulse=int(os.getenv("SERVO_MIN_PULSE", config_values.get("SERVO_MIN_PULSE"))),
            servo_max_pulse=int(os.getenv("SERVO_MAX_PULSE", config_values.get("SERVO_MAX_PULSE"))),
            servo_min_angle=int(os.getenv("SERVO_MIN_ANGLE", config_values.get("SERVO_MIN_ANGLE"))),
            servo_max_angle=int(os.getenv("SERVO_MAX_ANGLE", config_values.get("SERVO_MAX_ANGLE"))),
            servo_movement_limits=config_values.get("SERVO_MOVEMENT_LIMITS"),
            
            # Arm and Gripper Configuration
            arm_gripper_servo_config=config_values.get("ARM_GRIPPER_SERVO_CONFIG"),
            
            # AI Configuration - Azure OpenAI
            azure_openai_api_key=os.getenv("AZURE_OPENAI_API_KEY", config_values.get("AZURE_OPENAI_API_KEY")),
            azure_openai_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT", config_values.get("AZURE_OPENAI_ENDPOINT")),
            azure_openai_api_version=os.getenv("AZURE_OPENAI_API_VERSION", config_values.get("AZURE_OPENAI_API_VERSION")),
            azure_openai_deployment_name=os.getenv("AZURE_OPENAI_DEPLOYMENT_NAME", config_values.get("AZURE_OPENAI_DEPLOYMENT_NAME")),
            
            # Orchestrator Configuration
            orchestrator_url=os.getenv("ORCHESTRATOR_URL", config_values.get("ORCHESTRATOR_URL")),
            agent_id=os.getenv("AGENT_ID", config_values.get("AGENT_ID")),
            heartbeat_interval=int(os.getenv("HEARTBEAT_INTERVAL", config_values.get("HEARTBEAT_INTERVAL"))),
            max_reconnect_attempts=int(os.getenv("MAX_RECONNECT_ATTEMPTS", config_values.get("MAX_RECONNECT_ATTEMPTS"))),
            reconnect_delay=int(os.getenv("RECONNECT_DELAY", config_values.get("RECONNECT_DELAY"))),
            
            # WebSocket Configuration
            websocket_ping_interval=int(os.getenv("WEBSOCKET_PING_INTERVAL", config_values.get("WEBSOCKET_PING_INTERVAL"))),
            websocket_ping_timeout=int(os.getenv("WEBSOCKET_PING_TIMEOUT", config_values.get("WEBSOCKET_PING_TIMEOUT"))),
            websocket_close_timeout=int(os.getenv("WEBSOCKET_CLOSE_TIMEOUT", config_values.get("WEBSOCKET_CLOSE_TIMEOUT"))),
            
            # Logging Configuration
            log_level=os.getenv("LOG_LEVEL", config_values.get("LOG_LEVEL")),
            log_format=os.getenv("LOG_FORMAT", config_values.get("LOG_FORMAT")),
            
            # Application Settings
            max_retries=int(os.getenv("MAX_RETRIES", config_values.get("MAX_RETRIES"))),
            timeout_seconds=int(os.getenv("TIMEOUT_SECONDS", config_values.get("TIMEOUT_SECONDS"))),
        )
    
    @staticmethod
    def _load_config_file() -> dict:
        """Load configuration from config file."""
        config_values = {}
        
        # Try to find config file
        config_paths = [
            "config/aibot_config.py",
            "../config/aibot_config.py", 
            "../../config/aibot_config.py"
        ]
        
        for config_path in config_paths:
            if show_debug_logs:
                print(f"DEBUG: Checking config path: {config_path}")
            if os.path.exists(config_path):
                if show_debug_logs:
                    print(f"DEBUG: Found config file at: {config_path}")
                try:
                    # Add config directory to path
                    config_dir = os.path.dirname(os.path.abspath(config_path))
                    if config_dir not in sys.path:
                        sys.path.insert(0, config_dir)
                    
                    # Import config module
                    import aibot_config
                    if show_debug_logs:
                        print(f"DEBUG: Successfully imported aibot_config")
                    
                    # Extract configuration values
                    for attr in dir(aibot_config):
                        if not attr.startswith('_'):
                            value = getattr(aibot_config, attr)
                            config_values[attr] = value
                            if show_debug_logs:
                                print(f"DEBUG: Loaded config {attr} = {value}")
                    
                    if show_debug_logs:
                        print(f"DEBUG: Loaded {len(config_values)} config values")
                    break
                except Exception as e:
                    print(f"ERROR: Failed to load config from {config_path}: {e}")
                    import traceback
                    traceback.print_exc()
                    continue
        
        if not config_values:
            if show_debug_logs:
                print("DEBUG: No config values loaded!")
        else:
            if show_debug_logs:
                print(f"DEBUG: Final config_values: {list(config_values.keys())}")
                print(f"DEBUG: ORCHESTRATOR_URL = {config_values.get('ORCHESTRATOR_URL', 'NOT FOUND')}")
        
        return config_values


class ConfigManager:
    """Manages application configuration."""
    
    def __init__(self, config: Optional[AppConfig] = None):
        """Initialize configuration manager."""
        self.config = config or AppConfig.from_env()
    
    def get_config(self) -> AppConfig:
        """Get the current configuration."""
        return self.config
    
    def update_config(self, **kwargs) -> None:
        """Update configuration parameters."""
        for key, value in kwargs.items():
            if hasattr(self.config, key):
                setattr(self.config, key, value)
            else:
                raise ValueError(f"Unknown configuration parameter: {key}")
    
    def validate_config(self) -> bool:
        """Validate the current configuration."""
        try:
            # Validate GPIO pin
            if not (1 <= self.config.led_pin <= 40):
                raise ValueError(f"Invalid GPIO pin: {self.config.led_pin}")
            
            # Validate timeout
            if self.config.timeout_seconds <= 0:
                raise ValueError(f"Invalid timeout: {self.config.timeout_seconds}")
            
            # Validate retries
            if self.config.max_retries < 0:
                raise ValueError(f"Invalid max retries: {self.config.max_retries}")
            
            # Validate Azure OpenAI configuration
            if not self.config.azure_openai_api_key:
                raise ValueError("Azure OpenAI API key is required")
            if not self.config.azure_openai_endpoint:
                raise ValueError("Azure OpenAI endpoint is required")
            if not self.config.azure_openai_deployment_name:
                raise ValueError("Azure OpenAI deployment name is required")
            
            return True
            
        except Exception as e:
            print(f"Configuration validation failed: {e}")
            return False
