#!/usr/bin/env python3
"""
Arm and Gripper Controller Module for AiBot
Provides servo control for robotic arm vertical movement and gripper operations using PCA9685 PWM driver
"""

import time
import logging
import threading
from typing import Optional, Dict, Any, Tuple
from .pca9685_controller import PCA9685Controller

logger = logging.getLogger(__name__)


class ArmGripperController:
    """
    Advanced arm and gripper controller for AiBot using SG90 servos
    Provides smooth movements, positioning, and manipulation capabilities
    """
    
    def __init__(self, pca_controller: Optional[PCA9685Controller] = None, 
                 servo_config: Dict[str, int] = None,
                 servo_min_pulse: int = None,
                 servo_max_pulse: int = None,
                 servo_min_angle: int = None,
                 servo_max_angle: int = None,
                 servo_movement_limits: Dict[str, Dict[str, int]] = None,
                 pca9685_address: int = None,
                 pca9685_frequency: int = None):
        """
        Initialize arm and gripper controller
        
        Args:
            pca_controller: Instance of PCA9685Controller (will create if None)
            servo_config: Servo configuration dictionary with channel mappings (required - from centralized config)
            servo_min_pulse: Minimum pulse width in microseconds (required - from centralized config)
            servo_max_pulse: Maximum pulse width in microseconds (required - from centralized config)
            servo_min_angle: Minimum angle in degrees (required - from centralized config)
            servo_max_angle: Maximum angle in degrees (required - from centralized config)
            servo_movement_limits: Movement limits for safety (required - from centralized config)
            pca9685_address: I2C address for PCA9685 (required - from centralized config)
            pca9685_frequency: PWM frequency for PCA9685 (required - from centralized config)
            
        Raises:
            ValueError: If any required configuration is not provided
        """
        # Validate required configuration parameters
        required_params = {
            'servo_config': servo_config,
            'servo_min_pulse': servo_min_pulse,
            'servo_max_pulse': servo_max_pulse,
            'servo_min_angle': servo_min_angle,
            'servo_max_angle': servo_max_angle,
            'servo_movement_limits': servo_movement_limits,
            'pca9685_address': pca9685_address,
            'pca9685_frequency': pca9685_frequency
        }
        
        missing_params = [name for name, value in required_params.items() if value is None]
        if missing_params:
            raise ValueError(f"Arm gripper controller configuration is required. Missing parameters: {', '.join(missing_params)}. Please provide configuration from centralized config.")
        
        # Initialize PCA9685 controller if not provided
        if pca_controller is None:
            self.pca = PCA9685Controller(i2c_address=pca9685_address, frequency=pca9685_frequency)
        else:
            self.pca = pca_controller
        
        # Servo configuration from centralized config (no fallbacks)
        self.servos = servo_config
        
        # SG90 servo specifications from centralized config (no fallbacks)
        self.servo_min_pulse = servo_min_pulse
        self.servo_max_pulse = servo_max_pulse
        self.servo_min_angle = servo_min_angle
        self.servo_max_angle = servo_max_angle
        
        # Current positions tracking
        self.current_positions = {}
        
        # Movement limits for safety from centralized config (no fallbacks)
        self.movement_limits = servo_movement_limits
        
        # Gripper state tracking
        self.gripper_state = "unknown"  # "open", "closed", "partial", "unknown"
        self.arm_state = "unknown"      # "up", "down", "middle", "unknown"
        
        # Initialize to safe positions
        self.initialize_to_safe_position()
        
        logger.info(f"Arm and gripper controller initialized with {len(self.servos)} servos")
    
    def angle_to_pulse_width(self, angle: float) -> int:
        """
        Convert angle to pulse width for SG90 servo
        
        Args:
            angle: Angle in degrees (0-180)
            
        Returns:
            Pulse width in microseconds
        """
        # Clamp angle between servo limits
        angle = max(self.servo_min_angle, min(self.servo_max_angle, angle))
        
        # Linear interpolation between min and max pulse widths
        pulse_width = self.servo_min_pulse + (angle / self.servo_max_angle) * (self.servo_max_pulse - self.servo_min_pulse)
        
        return int(pulse_width)
    
    def pulse_width_to_duty_cycle(self, pulse_width: int) -> int:
        """
        Convert pulse width to PWM duty cycle
        
        Args:
            pulse_width: Pulse width in microseconds
            
        Returns:
            PWM duty cycle value (0-65535)
        """
        # Calculate duty cycle for 50Hz PWM (20ms period)
        period_us = 20000  # 20ms in microseconds
        duty_cycle = int((pulse_width / period_us) * 65535)
        
        return duty_cycle
    
    def set_servo_angle(self, servo_name: str, angle: float) -> bool:
        """
        Set servo to specific angle with safety limits
        
        Args:
            servo_name: Name of the servo from config
            angle: Angle in degrees (0-180)
            
        Returns:
            Success status
        """
        if servo_name not in self.servos:
            logger.error(f"Servo {servo_name} not found in configuration")
            return False
        
        try:
            # Apply movement limits for safety
            if servo_name in self.movement_limits:
                limits = self.movement_limits[servo_name]
                angle = max(limits["min"], min(limits["max"], angle))
            else:
                # Use global servo limits
                angle = max(self.servo_min_angle, min(self.servo_max_angle, angle))
            
            # Convert angle to pulse width and then to duty cycle
            pulse_width = self.angle_to_pulse_width(angle)
            duty_cycle = self.pulse_width_to_duty_cycle(pulse_width)
            
            # Set PWM
            channel = self.servos[servo_name]
            self.pca.set_pwm(channel, duty_cycle)
            
            # Store current position
            self.current_positions[servo_name] = angle
            
            # Update state tracking
            self._update_servo_state(servo_name, angle)
            
            logger.debug(f"Servo {servo_name}: Angle={angle}°, Pulse={pulse_width}μs, Duty={duty_cycle}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set servo angle for {servo_name}: {e}")
            return False
    
    def _update_servo_state(self, servo_name: str, angle: float):
        """Update internal state tracking based on servo position"""
        # Read threshold values from config
        from config.aibot_config import GRIPPER_CLOSED_THRESHOLD, GRIPPER_OPEN_THRESHOLD, ARM_DOWN_THRESHOLD, ARM_UP_THRESHOLD
        
        if servo_name == "gripper":
            if angle < GRIPPER_CLOSED_THRESHOLD:
                self.gripper_state = "closed"
            elif angle > GRIPPER_OPEN_THRESHOLD:
                self.gripper_state = "open"
            else:
                self.gripper_state = "partial"
        elif servo_name == "arm_vertical":
            if angle < ARM_DOWN_THRESHOLD:
                self.arm_state = "down"
            elif angle > ARM_UP_THRESHOLD:
                self.arm_state = "up"
            else:
                self.arm_state = "middle"
    
    def get_servo_angle(self, servo_name: str) -> float:
        """
        Get current servo angle
        
        Args:
            servo_name: Name of the servo from config
            
        Returns:
            Current angle in degrees (default safe position if not set)
        """
        if servo_name not in self.servos:
            logger.error(f"Servo {servo_name} not found in configuration")
            # Read default angle from config
            from config.aibot_config import DEFAULT_SERVO_ANGLE
            return DEFAULT_SERVO_ANGLE
        
        # Read default angle from config for fallback
        from config.aibot_config import DEFAULT_SERVO_ANGLE
        return self.current_positions.get(servo_name, DEFAULT_SERVO_ANGLE)
    
    def smooth_move_servo(self, servo_name: str, target_angle: float, duration: float = 1.0, easing: str = "ease_in_out") -> bool:
        """
        Smoothly move servo to target angle with easing
        
        Args:
            servo_name: Name of the servo from config
            target_angle: Target angle in degrees
            duration: Duration of movement in seconds
            easing: Easing function ("linear", "ease_in", "ease_out", "ease_in_out")
            
        Returns:
            Success status
        """
        if servo_name not in self.servos:
            logger.error(f"Servo {servo_name} not found in configuration")
            return False
        
        try:
            # Get current position
            start_angle = self.get_servo_angle(servo_name)
            
            # Apply movement limits
            if servo_name in self.movement_limits:
                limits = self.movement_limits[servo_name]
                target_angle = max(limits["min"], min(limits["max"], target_angle))
            
            # Calculate movement parameters
            angle_diff = target_angle - start_angle
            
            if abs(angle_diff) < 1:  # Already close enough
                return True
            
            # Movement parameters
            steps = max(20, int(abs(angle_diff) * 2))  # More steps for larger movements
            step_delay = duration / steps
            
            logger.info(f"Smooth moving {servo_name} from {start_angle}° to {target_angle}° over {duration}s")
            
            for i in range(steps + 1):
                # Calculate progress (0.0 to 1.0)
                progress = i / steps
                
                # Apply easing function
                eased_progress = self._apply_easing(progress, easing)
                
                # Calculate current angle
                current_angle = start_angle + (angle_diff * eased_progress)
                
                # Set servo position
                if not self.set_servo_angle(servo_name, current_angle):
                    return False
                
                if i < steps:  # Don't delay after the last step
                    time.sleep(step_delay)
            
            logger.info(f"Servo {servo_name} smooth movement complete: {target_angle}°")
            return True
            
        except Exception as e:
            logger.error(f"Failed to smoothly move servo {servo_name}: {e}")
            return False
    
    def _apply_easing(self, t: float, easing: str) -> float:
        """Apply easing function to progress value"""
        if easing == "linear":
            return t
        elif easing == "ease_in":
            return t * t
        elif easing == "ease_out":
            return 1 - (1 - t) * (1 - t)
        elif easing == "ease_in_out":
            if t < 0.5:
                return 2 * t * t
            else:
                return 1 - 2 * (1 - t) * (1 - t)
        else:
            return t  # Default to linear
    
    # =============================================================================
    # ARM CONTROL METHODS
    # =============================================================================
    
    def move_arm_up(self, smooth: bool = True, duration: float = 1.5) -> bool:
        """
        Move arm to up position
        
        Args:
            smooth: Whether to use smooth movement
            duration: Duration of smooth movement in seconds
            
        Returns:
            Success status
        """
        try:
            # Read arm up position from config
            from config.aibot_config import ARM_UP_ANGLE
            up_angle = ARM_UP_ANGLE
            
            if "arm_vertical" not in self.servos:
                logger.error("Arm vertical servo not configured")
                return False
            
            if smooth:
                success = self.smooth_move_servo("arm_vertical", up_angle, duration)
            else:
                success = self.set_servo_angle("arm_vertical", up_angle)
            
            if success:
                logger.info(f"Arm moved to up position: {up_angle}°")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to move arm up: {e}")
            return False
    
    def move_arm_down(self, smooth: bool = True, duration: float = 1.5) -> bool:
        """
        Move arm to down position
        
        Args:
            smooth: Whether to use smooth movement
            duration: Duration of smooth movement in seconds
            
        Returns:
            Success status
        """
        try:
            # Read arm down position from config
            from config.aibot_config import ARM_DOWN_ANGLE
            down_angle = ARM_DOWN_ANGLE
            
            if "arm_vertical" not in self.servos:
                logger.error("Arm vertical servo not configured")
                return False
            
            if smooth:
                success = self.smooth_move_servo("arm_vertical", down_angle, duration)
            else:
                success = self.set_servo_angle("arm_vertical", down_angle)
            
            if success:
                logger.info(f"Arm moved to down position: {down_angle}°")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to move arm down: {e}")
            return False
    
    def move_arm_middle(self, smooth: bool = True, duration: float = 1.0) -> bool:
        """
        Move arm to middle/neutral position
        
        Args:
            smooth: Whether to use smooth movement
            duration: Duration of smooth movement in seconds
            
        Returns:
            Success status
        """
        try:
            # Read arm middle position from config
            from config.aibot_config import ARM_MIDDLE_ANGLE
            middle_angle = ARM_MIDDLE_ANGLE
            
            if "arm_vertical" not in self.servos:
                logger.error("Arm vertical servo not configured")
                return False
            
            if smooth:
                success = self.smooth_move_servo("arm_vertical", middle_angle, duration)
            else:
                success = self.set_servo_angle("arm_vertical", middle_angle)
            
            if success:
                logger.info(f"Arm moved to middle position: {middle_angle}°")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to move arm to middle: {e}")
            return False
    
    def set_arm_angle(self, angle: float, smooth: bool = True, duration: float = 1.0) -> bool:
        """
        Set arm to specific angle
        
        Args:
            angle: Target angle in degrees
            smooth: Whether to use smooth movement
            duration: Duration of smooth movement in seconds
            
        Returns:
            Success status
        """
        try:
            if "arm_vertical" not in self.servos:
                logger.error("Arm vertical servo not configured")
                return False
            
            if smooth:
                success = self.smooth_move_servo("arm_vertical", angle, duration)
            else:
                success = self.set_servo_angle("arm_vertical", angle)
            
            if success:
                logger.info(f"Arm set to angle: {angle}°")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to set arm angle: {e}")
            return False
    
    # =============================================================================
    # GRIPPER CONTROL METHODS
    # =============================================================================
    
    def open_gripper(self, smooth: bool = True, duration: float = 1.0) -> bool:
        """
        Open the gripper
        
        Args:
            smooth: Whether to use smooth movement
            duration: Duration of smooth movement in seconds
            
        Returns:
            Success status
        """
        try:
            # Read gripper open position from config
            from config.aibot_config import GRIPPER_OPEN_ANGLE
            open_angle = GRIPPER_OPEN_ANGLE
            logger.info(f"Opening gripper to angle: {open_angle}°")
            
            if "gripper" not in self.servos:
                logger.error("Gripper servo not configured")
                return False
            
            if smooth:
                success = self.smooth_move_servo("gripper", open_angle, duration)
            else:
                success = self.set_servo_angle("gripper", open_angle)
            
            if success:
                logger.info(f"Gripper opened: {open_angle}°")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to open gripper: {e}")
            return False
    
    def close_gripper(self, smooth: bool = True, duration: float = 1.0) -> bool:
        """
        Close the gripper
        
        Args:
            smooth: Whether to use smooth movement
            duration: Duration of smooth movement in seconds
            
        Returns:
            Success status
        """
        try:
            # Read gripper close position from config
            from config.aibot_config import GRIPPER_CLOSED_ANGLE
            close_angle = GRIPPER_CLOSED_ANGLE
            
            if "gripper" not in self.servos:
                logger.error("Gripper servo not configured")
                return False
            
            if smooth:
                success = self.smooth_move_servo("gripper", close_angle, duration)
            else:
                success = self.set_servo_angle("gripper", close_angle)
            
            if success:
                logger.info(f"Gripper closed: {close_angle}°")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to close gripper: {e}")
            return False
    
    def set_gripper_opening(self, opening_percent: float, smooth: bool = True, duration: float = 1.0) -> bool:
        """
        Set gripper opening to specific percentage
        
        Args:
            opening_percent: Opening percentage (0=closed, 100=fully open)
            smooth: Whether to use smooth movement
            duration: Duration of smooth movement in seconds
            
        Returns:
            Success status
        """
        try:
            if "gripper" not in self.servos:
                logger.error("Gripper servo not configured")
                return False
            
            # Clamp percentage
            opening_percent = max(0, min(100, opening_percent))
            
            # Calculate angle based on percentage using config values
            # Read min and max angles from config
            from config.aibot_config import GRIPPER_CLOSED_ANGLE, GRIPPER_OPEN_ANGLE
            min_angle = GRIPPER_CLOSED_ANGLE
            max_angle = GRIPPER_OPEN_ANGLE
            target_angle = min_angle + (opening_percent / 100.0) * (max_angle - min_angle)
            
            if smooth:
                success = self.smooth_move_servo("gripper", target_angle, duration)
            else:
                success = self.set_servo_angle("gripper", target_angle)
            
            if success:
                logger.info(f"Gripper set to {opening_percent}% opening: {target_angle}°")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to set gripper opening: {e}")
            return False
    
    # =============================================================================
    # COMBINED OPERATIONS
    # =============================================================================
    
    def grab_sequence(self, approach_height: float = None, grab_duration: float = 2.0) -> bool:
        """
        Perform a complete grab sequence: arm down, close gripper, arm up
        
        Args:
            approach_height: Height angle for approaching object (uses config default if None)
            grab_duration: Total duration for the sequence
            
        Returns:
            Success status
        """
        try:
            # Use config default if approach_height not specified
            if approach_height is None:
                from config.aibot_config import GRAB_APPROACH_HEIGHT
                approach_height = GRAB_APPROACH_HEIGHT
                
            logger.info("Starting grab sequence...")
            
            # Step 1: Move arm to approach height
            if not self.set_arm_angle(approach_height, smooth=True, duration=grab_duration * 0.3):
                logger.error("Failed to move arm to approach height")
                return False
            
            time.sleep(0.2)  # Small pause
            
            # Step 2: Open gripper to prepare
            if not self.open_gripper(smooth=True, duration=grab_duration * 0.2):
                logger.error("Failed to open gripper")
                return False
            
            time.sleep(0.5)  # Pause for positioning
            
            # Step 3: Close gripper to grab
            if not self.close_gripper(smooth=True, duration=grab_duration * 0.2):
                logger.error("Failed to close gripper")
                return False
            
            time.sleep(0.2)  # Small pause to ensure grip
            
            # Step 4: Lift arm with object
            if not self.move_arm_up(smooth=True, duration=grab_duration * 0.3):
                logger.error("Failed to lift arm")
                return False
            
            logger.info("Grab sequence completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to perform grab sequence: {e}")
            return False
    
    def drop_sequence(self, drop_height: float = None, drop_duration: float = 2.0) -> bool:
        """
        Perform a complete drop sequence: arm down, open gripper, arm up
        
        Args:
            drop_height: Height angle for dropping object (uses config default if None)
            drop_duration: Total duration for the sequence
            
        Returns:
            Success status
        """
        try:
            # Use config default if drop_height not specified
            if drop_height is None:
                from config.aibot_config import DROP_HEIGHT
                drop_height = DROP_HEIGHT
                
            logger.info("Starting drop sequence...")
            
            # Step 1: Move arm to drop height
            if not self.set_arm_angle(drop_height, smooth=True, duration=drop_duration * 0.4):
                logger.error("Failed to move arm to drop height")
                return False
            
            time.sleep(0.3)  # Pause for positioning
            
            # Step 2: Open gripper to release
            if not self.open_gripper(smooth=True, duration=drop_duration * 0.2):
                logger.error("Failed to open gripper")
                return False
            
            time.sleep(0.5)  # Pause for object to drop
            
            # Step 3: Return arm to safe position
            if not self.move_arm_up(smooth=True, duration=drop_duration * 0.4):
                logger.error("Failed to return arm to safe position")
                return False
            
            logger.info("Drop sequence completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to perform drop sequence: {e}")
            return False
    
    def wave_gesture(self, wave_count: int = 3, wave_speed: float = 1.0) -> bool:
        """
        Perform a waving gesture with the arm
        
        Args:
            wave_count: Number of waves to perform
            wave_speed: Speed of waving (higher = faster)
            
        Returns:
            Success status
        """
        try:
            logger.info(f"Starting wave gesture: {wave_count} waves")
            
            wave_duration = 0.5 / wave_speed
            
            for i in range(wave_count):
                # Wave up
                if not self.move_arm_up(smooth=True, duration=wave_duration):
                    return False
                
                # Wave down
                if not self.move_arm_down(smooth=True, duration=wave_duration):
                    return False
            
            # Return to middle position
            if not self.move_arm_middle(smooth=True, duration=wave_duration):
                return False
            
            logger.info("Wave gesture completed")
            return True
            
        except Exception as e:
            logger.error(f"Failed to perform wave gesture: {e}")
            return False
    
    def initialize_to_safe_position(self) -> bool:
        """
        Initialize arm and gripper to safe starting positions
        
        Returns:
            Success status
        """
        try:
            logger.info("Initializing arm and gripper to safe positions...")
            
            success = True
            
            # Read safe position angles from config
            from config.aibot_config import ARM_SAFE_ANGLE, GRIPPER_SAFE_ANGLE
            
            # Set arm to safe position
            if "arm_vertical" in self.servos:
                success &= self.set_servo_angle("arm_vertical", ARM_SAFE_ANGLE)
            
            # Set gripper to safe position
            if "gripper" in self.servos:
                success &= self.set_servo_angle("gripper", GRIPPER_SAFE_ANGLE)
            
            if success:
                logger.info("Arm and gripper initialized to safe positions")
            else:
                logger.warning("Some servos failed to initialize to safe positions")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to initialize to safe positions: {e}")
            return False
    
    # =============================================================================
    # STATUS AND UTILITY METHODS
    # =============================================================================
    
    def get_arm_gripper_position(self) -> Dict[str, Any]:
        """
        Get current arm and gripper positions
        
        Returns:
            Dictionary with current positions and states
        """
        return {
            "arm_vertical": {
                "angle": self.get_servo_angle("arm_vertical"),
                "state": self.arm_state
            },
            "gripper": {
                "angle": self.get_servo_angle("gripper"),
                "state": self.gripper_state,
                "opening_percent": self._calculate_gripper_opening_percent()
            }
        }
    
    def _calculate_gripper_opening_percent(self) -> float:
        """Calculate gripper opening percentage based on current angle"""
        current_angle = self.get_servo_angle("gripper")
        
        # Use config values for min and max angles
        from config.aibot_config import GRIPPER_CLOSED_ANGLE, GRIPPER_OPEN_ANGLE
        min_angle = GRIPPER_CLOSED_ANGLE  # Closed
        max_angle = GRIPPER_OPEN_ANGLE    # Open
        
        if current_angle <= min_angle:
            return 0.0
        elif current_angle >= max_angle:
            return 100.0
        else:
            return ((current_angle - min_angle) / (max_angle - min_angle)) * 100.0
    
    def get_status(self) -> Dict[str, Any]:
        """
        Get comprehensive status of arm and gripper system
        
        Returns:
            Status dictionary with all servo information
        """
        try:
            status = {
                "servos": {},
                "arm_gripper_position": self.get_arm_gripper_position(),
                "movement_limits": self.movement_limits,
                "servo_count": len(self.servos),
                "states": {
                    "arm_state": self.arm_state,
                    "gripper_state": self.gripper_state
                }
            }
            
            for servo_name, channel in self.servos.items():
                status["servos"][servo_name] = {
                    "channel": channel,
                    "current_angle": self.get_servo_angle(servo_name),
                    "limits": self.movement_limits.get(servo_name, {"min": 0, "max": 180})
                }
            
            return status
            
        except Exception as e:
            logger.error(f"Failed to get arm gripper status: {e}")
            return {"error": str(e)}
    
    def disable_servos(self) -> bool:
        """
        Disable all servos by setting PWM to 0
        
        Returns:
            Success status
        """
        try:
            for servo_name, channel in self.servos.items():
                self.pca.set_pwm(channel, 0)
            
            logger.info("All arm and gripper servos disabled")
            return True
            
        except Exception as e:
            logger.error(f"Failed to disable servos: {e}")
            return False
    
    def emergency_stop(self) -> bool:
        """
        Emergency stop - disable all servos immediately
        
        Returns:
            Success status
        """
        try:
            logger.warning("EMERGENCY STOP - Disabling all arm and gripper servos")
            return self.disable_servos()
            
        except Exception as e:
            logger.error(f"Failed to execute emergency stop: {e}")
            return False
    
    def cleanup(self):
        """Clean up arm and gripper controller resources"""
        try:
            # Move to safe positions before cleanup
            self.initialize_to_safe_position()
            time.sleep(1.0)
            
            # Disable servos
            self.disable_servos()
            
            logger.info("Arm and gripper controller cleanup completed")
            
        except Exception as e:
            logger.error(f"Error during arm gripper controller cleanup: {e}")