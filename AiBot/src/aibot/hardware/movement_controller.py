#!/usr/bin/env python3
"""
Movement Controller Module for AiBot
Handles robot movement using PCA9685 PWM driver for motor control with automatic stop delays
Enhanced with MPU6050 gyroscope for PID-controlled movement and orientation feedback
"""

import logging
import time
import asyncio
import math
from typing import Optional, Dict, List, Tuple
from .pca9685_controller import PCA9685Controller
from .mpu6050_controller import MPU6050Controller
from ..core.config import ConfigManager

logger = logging.getLogger(__name__)


class MovementController:
    """Controller for robot movement using PCA9685 motor driver with MPU6050 gyroscope for PID control"""
    
    def __init__(self, config=None, 
                 pca_controller: Optional[PCA9685Controller] = None, 
                 mpu_controller: Optional[MPU6050Controller] = None,
                 motor_config: dict = None,
                 pca9685_address: int = None, 
                 pca9685_frequency: int = None,
                 use_gyro: bool = True,
                 pid_config: Dict = None):
        """
        Initialize movement controller
        
        Args:
            config: Configuration object with all settings (preferred method)
            pca_controller: Instance of PCA9685Controller (will create if None)
            mpu_controller: Instance of MPU6050Controller (will create if None and use_gyro is True)
            motor_config: Motor configuration dictionary (fallback if config not provided)
            pca9685_address: I2C address for PCA9685 (fallback if config not provided)
            pca9685_frequency: PWM frequency for PCA9685 (fallback if config not provided)
            use_gyro: Whether to use MPU6050 gyroscope for orientation feedback
            pid_config: PID controller configuration (defaults provided if None)
            
        Raises:
            ValueError: If neither config nor motor_config is provided
        """
        # Extract parameters from config object if provided
        if config is not None:
            self.motors = config.motor_config
            pca_address = config.pca9685_address
            pca_freq = config.pca9685_frequency
        else:
            # Fallback to individual parameters
            if motor_config is None:
                raise ValueError("Either config object or motor_config parameter is required.")
            self.motors = motor_config
            pca_address = pca9685_address if pca9685_address is not None else 0x40
            pca_freq = pca9685_frequency if pca9685_frequency is not None else 50
        
        # Initialize PCA9685 controller if not provided
        if pca_controller is None:
            self.pca = PCA9685Controller(i2c_address=pca_address, frequency=pca_freq)
        else:
            self.pca = pca_controller
        self.use_gyro = use_gyro
        
        # Initialize MPU6050 controller if needed and not provided
        self.mpu = None
        if use_gyro:
            if mpu_controller is None:
                try:
                    self.mpu = MPU6050Controller()
                    logger.info("MPU6050 gyroscope instance created")
                    
                    # Immediately initialize the MPU6050
                    asyncio.create_task(self._initialize_gyro())
                except Exception as e:
                    logger.error(f"Failed to create MPU6050 gyroscope instance: {e}")
                    self.use_gyro = False
            else:
                self.mpu = mpu_controller
        
        # Setup PID controller parameters with defaults if not provided
        default_pid = {
            "kp": 2.0,        # Proportional gain - reduced for smoother correction
            "ki": 0.05,       # Integral gain - reduced to prevent integral windup
            "kd": 0.1,        # Derivative gain - reduced to reduce oscillation
            "sample_time": 0.1,  # PID sample time in seconds - increased for stability
            "output_limits": (-50, 50),  # Output limits for PID controller - reduced range
            "angle_tolerance": 2.0,  # Angle tolerance in degrees for precision movements
            "straight_adjustment_max": 15,  # Maximum adjustment for straight movement - reduced
            "correction_deadband": 5.0,  # Minimum correction value to apply (prevents tiny adjustments)
            "min_correction_interval": 0.2  # Minimum time between corrections in seconds
        }
        
        self.pid_config = default_pid if pid_config is None else {**default_pid, **pid_config}
        
        # PID error tracking
        self.last_error = 0
        self.integral = 0
        self.last_time = time.time()
        self.last_correction_time = 0  # Track when last correction was applied
        
        # Orientation tracking
        self.target_angle = 0.0
        
        # Track current movement task for stopping
        self._current_movement_task = None
        self._is_moving = False
        self._pid_control_task = None
        
        # Track motor speeds for PID correction
        self._base_motor_speeds = {}
        self._current_motor_directions = {}
        
        # Initialize all motors to stopped state
        self.stop_all_motors()
        
        logger.info(f"Movement controller initialized with {len(self.motors)} motors, Gyro: {self.use_gyro}")
        
    async def _initialize_gyro(self) -> None:
        """Initialize the MPU6050 gyroscope asynchronously"""
        if self.mpu and self.use_gyro:
            try:
                logger.info("Initializing MPU6050 gyroscope...")
                success = await self.mpu.initialize()
                if success:
                    logger.info("MPU6050 gyroscope initialized successfully")
                    
                    # Calibrate after initialization
                    cal_success = await self.mpu.calibrate()
                    if cal_success:
                        logger.info("MPU6050 gyroscope calibrated successfully")
                    else:
                        logger.warning("MPU6050 gyroscope calibration failed, but initialization succeeded")
                else:
                    logger.error("MPU6050 initialization failed")
                    self.use_gyro = False
            except Exception as e:
                logger.error(f"Error initializing MPU6050: {e}")
                self.use_gyro = False
    
    def _pid_compute(self, current_angle: float, target_angle: float) -> float:
        """
        Compute PID correction based on angular error
        
        Args:
            current_angle: Current orientation angle from gyroscope
            target_angle: Target orientation angle
            
        Returns:
            float: PID correction value (-100 to 100)
        """
        # Normalize angles to -180 to 180 range
        current_angle = ((current_angle + 180) % 360) - 180
        target_angle = ((target_angle + 180) % 360) - 180
        
        # Calculate shortest angle difference (handles angle wrap)
        error = target_angle - current_angle
        if error > 180:
            error -= 360
        elif error < -180:
            error += 360
            
        # Get time interval
        current_time = time.time()
        dt = current_time - self.last_time
        if dt <= 0:
            dt = 0.001  # Prevent division by zero
            
        # Calculate PID terms
        self.integral += error * dt
        derivative = (error - self.last_error) / dt if dt > 0 else 0
        
        # Calculate PID output
        p_term = self.pid_config["kp"] * error
        i_term = self.pid_config["ki"] * self.integral
        d_term = self.pid_config["kd"] * derivative
        
        # Update state for next calculation
        self.last_error = error
        self.last_time = current_time
        
        # Calculate and limit output
        output = p_term + i_term + d_term
        min_output, max_output = self.pid_config["output_limits"]
        output = max(min_output, min(max_output, output))
        
        return output
    
    async def _run_pid_control(self) -> None:
        """
        Run PID control loop to maintain target orientation
        This runs as a separate task during movement
        """
        try:
            if not self.use_gyro or not self.mpu:
                return
                
            logger.info(f"Starting PID control with target angle: {self.target_angle:.1f}°")
            sample_time = self.pid_config["sample_time"]
            
            while self._is_moving:
                # Get current orientation
                current_angle = await self.mpu.get_z_angle()
                
                # Calculate PID correction
                correction = self._pid_compute(current_angle, self.target_angle)
                
                # Apply correction to motor speeds
                await self._apply_correction(correction)
                
                # Wait for next sample
                await asyncio.sleep(sample_time)
                
        except asyncio.CancelledError:
            logger.info("PID control loop cancelled")
        except Exception as e:
            logger.error(f"Error in PID control loop: {e}")
    
    async def _apply_correction(self, correction: float) -> None:
        """
        Apply PID correction to motor speeds while maintaining forward/backward movement
        
        Args:
            correction: PID correction value (-100 to 100)
                       Positive = robot needs to turn right (reduce left motor speeds)
                       Negative = robot needs to turn left (reduce right motor speeds)
        """
        if not self._is_moving or not self._base_motor_speeds:
            return
        
        # Check if enough time has passed since last correction (rate limiting)
        current_time = time.time()
        if current_time - self.last_correction_time < self.pid_config["min_correction_interval"]:
            return
        
        # Apply deadband - ignore small corrections to prevent oscillation
        if abs(correction) < self.pid_config["correction_deadband"]:
            # Apply base speeds without correction for small errors
            for motor_name in self._base_motor_speeds:
                base_speed = self._base_motor_speeds[motor_name]
                direction = self._current_motor_directions[motor_name]
                self.set_motor_speed(motor_name, base_speed, direction)
            return
        
        # Define motor groups
        left_motors = ["front_left", "rear_left"]
        right_motors = ["front_right", "rear_right"]
        
        # Calculate adjustment percentage (limit to max allowed)
        adjustment_percent = min(abs(correction), self.pid_config["straight_adjustment_max"]) / 100.0
        
        if correction > 0:  # Need to turn right - reduce left motor speeds
            for motor in left_motors:
                if motor in self._base_motor_speeds:
                    base_speed = self._base_motor_speeds[motor]
                    direction = self._current_motor_directions[motor]
                    # Reduce left motor speed to create right turn
                    adjusted_speed = int(base_speed * (1 - adjustment_percent))
                    self.set_motor_speed(motor, adjusted_speed, direction)
            
            # Maintain right motor speeds at base level
            for motor in right_motors:
                if motor in self._base_motor_speeds:
                    base_speed = self._base_motor_speeds[motor]
                    direction = self._current_motor_directions[motor]
                    self.set_motor_speed(motor, base_speed, direction)
                    
        elif correction < 0:  # Need to turn left - reduce right motor speeds
            for motor in right_motors:
                if motor in self._base_motor_speeds:
                    base_speed = self._base_motor_speeds[motor]
                    direction = self._current_motor_directions[motor]
                    # Reduce right motor speed to create left turn
                    adjusted_speed = int(base_speed * (1 - adjustment_percent))
                    self.set_motor_speed(motor, adjusted_speed, direction)
            
            # Maintain left motor speeds at base level
            for motor in left_motors:
                if motor in self._base_motor_speeds:
                    base_speed = self._base_motor_speeds[motor]
                    direction = self._current_motor_directions[motor]
                    self.set_motor_speed(motor, base_speed, direction)
        
        # Update last correction time
        self.last_correction_time = current_time
    
    def _reset_pid(self) -> None:
        """Reset PID controller state to prevent integral windup and ensure clean state for new movements"""
        self.integral = 0
        self.last_error = 0
        self.last_time = time.time()
        self.last_correction_time = 0  # Reset correction timing
        logger.info("PID controller reset")
    
    def set_target_angle(self, angle: float) -> None:
        """
        Set target orientation angle
        
        Args:
            angle: Target angle in degrees (0-359)
        """
        self.target_angle = angle
        logger.info(f"Target angle set to {angle:.1f}°")
    
    async def get_current_angle(self) -> float:
        """
        Get current orientation angle
        
        Returns:
            float: Current angle in degrees or 0 if gyro not available
        """
        if self.use_gyro and self.mpu:
            return await self.mpu.get_z_angle()
        return 0.0
    
    async def _start_pid_control(self) -> None:
        """Start PID control task if using gyroscope"""
        if not self.use_gyro or not self.mpu:
            return
            
        # Cancel previous PID task if running
        if self._pid_control_task and not self._pid_control_task.done():
            self._pid_control_task.cancel()
            try:
                await self._pid_control_task
            except asyncio.CancelledError:
                pass
        
        # Reset PID state
        self._reset_pid()
        
        # Start new PID control task
        self._pid_control_task = asyncio.create_task(self._run_pid_control())
    
    async def _stop_pid_control(self) -> None:
        """Stop PID control task"""
        if self._pid_control_task and not self._pid_control_task.done():
            self._pid_control_task.cancel()
            try:
                await self._pid_control_task
            except asyncio.CancelledError:
                pass
    
    def set_motor_speed(self, motor_name: str, speed: int, direction: str = "forward") -> bool:
        """
        Set motor speed and direction
        
        Args:
            motor_name: Name of the motor from config
            speed: Speed value (0-100)
            direction: Direction ("forward" or "backward")
            
        Returns:
            bool: Success status
        """
        if motor_name not in self.motors:
            logger.error(f"Motor {motor_name} not found in configuration")
            return False
        
        try:
            motor = self.motors[motor_name]
            
            # Convert speed percentage to PWM duty cycle (0-65535)
            speed = max(0, min(100, speed))  # Clamp between 0-100
            duty_cycle = int((speed / 100) * 65535)
            
            # Set PWM for motor enable/speed
            self.pca.set_pwm(motor["channel"], duty_cycle)
            
            # Set direction pins
            if direction == "forward":
                self.pca.set_pwm(motor["in1"], 65535)  # High
                self.pca.set_pwm(motor["in2"], 0)      # Low
            elif direction == "backward":
                self.pca.set_pwm(motor["in1"], 0)      # Low
                self.pca.set_pwm(motor["in2"], 65535)  # High
            else:
                logger.error(f"Invalid direction: {direction}")
                return False
            
            logger.info(f"Motor {motor_name}: Speed={speed}%, Direction={direction}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to set motor speed for {motor_name}: {e}")
            return False
    
    def stop_motor(self, motor_name: str) -> bool:
        """
        Stop a specific motor
        
        Args:
            motor_name: Name of the motor from config
            
        Returns:
            bool: Success status
        """
        if motor_name not in self.motors:
            logger.error(f"Motor {motor_name} not found in configuration")
            return False
        
        try:
            motor = self.motors[motor_name]
            
            # Set all channels to 0
            self.pca.set_pwm(motor["channel"], 0)
            self.pca.set_pwm(motor["in1"], 0)
            self.pca.set_pwm(motor["in2"], 0)
            
            logger.info(f"Motor {motor_name} stopped")
            return True
            
        except Exception as e:
            logger.error(f"Failed to stop motor {motor_name}: {e}")
            return False
    
    def stop_all_motors(self) -> bool:
        """Stop all motors - does not cancel current movement task if called from within it"""
        try:
            # Only cancel movement task if we're not being called from within the task itself
            # (This prevents self-cancellation when movement completes normally)
            current_task = None
            try:
                current_task = asyncio.current_task()
            except RuntimeError:
                pass  # No event loop running
            
            if (self._current_movement_task and 
                not self._current_movement_task.done() and 
                current_task != self._current_movement_task):
                self._current_movement_task.cancel()
            
            # Stop PID control task in next run loop
            if (self._pid_control_task and 
                not self._pid_control_task.done() and 
                current_task != self._pid_control_task):
                asyncio.create_task(self._stop_pid_control())
            
            success = True
            for motor_name in self.motors:
                if not self.stop_motor(motor_name):
                    success = False
            
            self._is_moving = False
            logger.info("All motors stopped")
            return success
        except Exception as e:
            logger.error(f"Failed to stop all motors: {e}")
            return False
    
    async def _movement_with_timeout(self, movement_func, speed: int, duration: float = 1.0, 
                                target_angle: Optional[float] = None, disable_pid: bool = False) -> bool:
        """
        Execute a movement function with automatic timeout and optional PID control
        
        Args:
            movement_func: Function to execute the movement
            speed: Speed value (0-100)
            duration: Duration in seconds before auto-stop
            target_angle: Target orientation angle (None = maintain current angle)
            disable_pid: If True, disable PID control for this movement (e.g., for turns)
            
        Returns:
            bool: Success status
        """
        try:
            # Set target angle for PID control (only if not disabled)
            if not disable_pid and self.use_gyro and self.mpu:
                if target_angle is None:
                    # Maintain current orientation
                    self.target_angle = await self.mpu.get_z_angle()
                else:
                    self.target_angle = target_angle
            
            # Execute the movement
            success = movement_func(speed)
            if not success:
                return False
            
            self._is_moving = True
            
            # Start PID control if using gyroscope and not disabled
            if not disable_pid:
                await self._start_pid_control()
            
            # Wait for the specified duration
            await asyncio.sleep(duration)
            
            # Auto-stop after duration
            self.stop_all_motors()
            
            return True
            
        except asyncio.CancelledError:
            # Movement was cancelled, stop motors and PID control
            self.stop_all_motors()
            if not disable_pid:
                await self._stop_pid_control()
            logger.info("Movement cancelled")
            return False
        except Exception as e:
            logger.error(f"Error in movement with timeout: {e}")
            self.stop_all_motors()
            if not disable_pid:
                await self._stop_pid_control()
            return False
    
    def _execute_forward(self, speed: int) -> bool:
        """Internal method to execute forward movement"""
        success = True
        
        # Clear previous speed tracking
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # Set all motors to forward and track speeds
        for motor_name in self.motors:
            if not self.set_motor_speed(motor_name, speed, "forward"):
                success = False
            else:
                # Track the base speed and direction for PID correction
                self._base_motor_speeds[motor_name] = speed
                self._current_motor_directions[motor_name] = "forward"
                
        logger.info(f"Moving forward at {speed}% speed")
        return success
    
    def _execute_backward(self, speed: int) -> bool:
        """Internal method to execute backward movement"""
        success = True
        
        # Clear previous speed tracking
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # Set all motors to backward and track speeds
        for motor_name in self.motors:
            if not self.set_motor_speed(motor_name, speed, "backward"):
                success = False
            else:
                # Track the base speed and direction for PID correction
                self._base_motor_speeds[motor_name] = speed
                self._current_motor_directions[motor_name] = "backward"
                
        logger.info(f"Moving backward at {speed}% speed")
        return success
    
    def _execute_turn_left(self, speed: int) -> bool:
        """Internal method to execute left turn"""
        success = True
        
        # Clear previous speed tracking to prevent PID interference during turns
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # Right motors forward
        if not self.set_motor_speed("rear_right", speed, "forward"):
            success = False
        if not self.set_motor_speed("front_right", speed, "forward"):
            success = False
        # Left motors backward
        if not self.set_motor_speed("rear_left", speed, "backward"):
            success = False
        if not self.set_motor_speed("front_left", speed, "backward"):
            success = False
        logger.info(f"Turning left at {speed}% speed")
        return success
    
    def _execute_turn_right(self, speed: int) -> bool:
        """Internal method to execute right turn"""
        success = True
        
        # Clear previous speed tracking to prevent PID interference during turns
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # Left motors forward
        if not self.set_motor_speed("rear_left", speed, "forward"):
            success = False
        if not self.set_motor_speed("front_left", speed, "forward"):
            success = False
        # Right motors backward
        if not self.set_motor_speed("rear_right", speed, "backward"):
            success = False
        if not self.set_motor_speed("front_right", speed, "backward"):
            success = False
        logger.info(f"Turning right at {speed}% speed")
        return success
    
    def _execute_strafe_right(self, speed: int) -> bool:
        """Internal method to execute right strafe"""
        success = True
        
        # Clear previous speed tracking
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # Front left and rear right forward, front right and rear left backward
        if not self.set_motor_speed("front_left", speed, "forward"):
            success = False
        else:
            self._base_motor_speeds["front_left"] = speed
            self._current_motor_directions["front_left"] = "forward"
            
        if not self.set_motor_speed("rear_right", speed, "forward"):
            success = False
        else:
            self._base_motor_speeds["rear_right"] = speed
            self._current_motor_directions["rear_right"] = "forward"
            
        if not self.set_motor_speed("front_right", speed, "backward"):
            success = False
        else:
            self._base_motor_speeds["front_right"] = speed
            self._current_motor_directions["front_right"] = "backward"
            
        if not self.set_motor_speed("rear_left", speed, "backward"):
            success = False
        else:
            self._base_motor_speeds["rear_left"] = speed
            self._current_motor_directions["rear_left"] = "backward"
            
        logger.info(f"Strafing right at {speed}% speed")
        return success
    
    def _execute_strafe_left(self, speed: int) -> bool:
        """Internal method to execute left strafe"""
        success = True
        
        # Clear previous speed tracking
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # Front right and rear left forward, front left and rear right backward
        if not self.set_motor_speed("front_right", speed, "forward"):
            success = False
        else:
            self._base_motor_speeds["front_right"] = speed
            self._current_motor_directions["front_right"] = "forward"
            
        if not self.set_motor_speed("rear_left", speed, "forward"):
            success = False
        else:
            self._base_motor_speeds["rear_left"] = speed
            self._current_motor_directions["rear_left"] = "forward"
            
        if not self.set_motor_speed("front_left", speed, "backward"):
            success = False
        else:
            self._base_motor_speeds["front_left"] = speed
            self._current_motor_directions["front_left"] = "backward"
            
        if not self.set_motor_speed("rear_right", speed, "backward"):
            success = False
        else:
            self._base_motor_speeds["rear_right"] = speed
            self._current_motor_directions["rear_right"] = "backward"
            
        logger.info(f"Strafing left at {speed}% speed")
        return success
        
    def _execute_diagonal_forward_left(self, speed: int) -> bool:
        """Internal method to execute diagonal forward-left movement"""
        success = True
        
        # Clear previous speed tracking
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # For diagonal forward-left: front_right and rear_left both move forward
        if not self.set_motor_speed("front_right", speed, "forward"):
            success = False
        else:
            self._base_motor_speeds["front_right"] = speed
            self._current_motor_directions["front_right"] = "forward"
            
        if not self.set_motor_speed("rear_left", speed, "forward"):
            success = False
        else:
            self._base_motor_speeds["rear_left"] = speed
            self._current_motor_directions["rear_left"] = "forward"
            
        # Stop other motors
        self.stop_motor("front_left")
        self.stop_motor("rear_right")
        logger.info(f"Moving diagonal forward-left at {speed}% speed")
        return success
        
    def _execute_diagonal_forward_right(self, speed: int) -> bool:
        """Internal method to execute diagonal forward-right movement"""
        success = True
        
        # Clear previous speed tracking
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # For diagonal forward-right: front_left and rear_right both move forward
        if not self.set_motor_speed("front_left", speed, "forward"):
            success = False
        else:
            self._base_motor_speeds["front_left"] = speed
            self._current_motor_directions["front_left"] = "forward"
            
        if not self.set_motor_speed("rear_right", speed, "forward"):
            success = False
        else:
            self._base_motor_speeds["rear_right"] = speed
            self._current_motor_directions["rear_right"] = "forward"
            
        # Stop other motors
        self.stop_motor("front_right")
        self.stop_motor("rear_left")
        logger.info(f"Moving diagonal forward-right at {speed}% speed")
        return success
        
    def _execute_diagonal_backward_left(self, speed: int) -> bool:
        """Internal method to execute diagonal backward-left movement"""
        success = True
        
        # Clear previous speed tracking
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # For diagonal backward-left: front_left and rear_right both move backward
        if not self.set_motor_speed("front_left", speed, "backward"):
            success = False
        else:
            self._base_motor_speeds["front_left"] = speed
            self._current_motor_directions["front_left"] = "backward"
            
        if not self.set_motor_speed("rear_right", speed, "backward"):
            success = False
        else:
            self._base_motor_speeds["rear_right"] = speed
            self._current_motor_directions["rear_right"] = "backward"
            
        # Stop other motors
        self.stop_motor("front_right")
        self.stop_motor("rear_left")
        logger.info(f"Moving diagonal backward-left at {speed}% speed")
        return success
        
    def _execute_diagonal_backward_right(self, speed: int) -> bool:
        """Internal method to execute diagonal backward-right movement"""
        success = True
        
        # Clear previous speed tracking
        self._base_motor_speeds.clear()
        self._current_motor_directions.clear()
        
        # For diagonal backward-right: front_right and rear_left both move backward
        if not self.set_motor_speed("front_right", speed, "backward"):
            success = False
        else:
            self._base_motor_speeds["front_right"] = speed
            self._current_motor_directions["front_right"] = "backward"
            
        if not self.set_motor_speed("rear_left", speed, "backward"):
            success = False
        else:
            self._base_motor_speeds["rear_left"] = speed
            self._current_motor_directions["rear_left"] = "backward"
            
        # Stop other motors
        self.stop_motor("front_left")
        self.stop_motor("rear_right")
        logger.info(f"Moving diagonal backward-right at {speed}% speed")
        return success
    
    async def move_forward(self, speed: int = 50, duration: float = 1.0, maintain_heading: bool = True) -> bool:
        """
        Move all motors forward at specified speed with auto-stop and orientation correction
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement only if it's still running
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass  # Expected cancellation
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading if maintaining orientation
            target_angle = None
            if maintain_heading and self.use_gyro and self.mpu:
                target_angle = await self.mpu.get_z_angle()
            
            # Start new movement task
            self._current_movement_task = asyncio.create_task(
                self._movement_with_timeout(self._execute_forward, speed, duration, target_angle)
            )
            
            # Await the result without additional cancellation handling
            result = await self._current_movement_task
            return result
            
        except asyncio.CancelledError:
            logger.info("Forward movement cancelled externally")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to move forward: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
    
    async def move_backward(self, speed: int = 50, duration: float = 1.0, maintain_heading: bool = True) -> bool:
        """
        Move all motors backward at specified speed with auto-stop and orientation correction
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass  # Expected cancellation
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading if maintaining orientation
            target_angle = None
            if maintain_heading and self.use_gyro and self.mpu:
                target_angle = await self.mpu.get_z_angle()
            
            # Start new movement task
            self._current_movement_task = asyncio.create_task(
                self._movement_with_timeout(self._execute_backward, speed, duration, target_angle)
            )
            
            result = await self._current_movement_task
            return result
            
        except asyncio.CancelledError:
            logger.info("Movement cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to move backward: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
    
    async def turn_left(self, speed: int = 50, duration: float = 1.0, degrees: float = None) -> bool:
        """
        Turn left with auto-stop, optionally for a specific angle
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            degrees: Degrees to turn (if None, turn for duration)
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass  # Expected cancellation
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # If using gyroscope and degrees is specified, calculate target angle
            target_angle = None
            if degrees is not None and self.use_gyro and self.mpu:
                current_angle = await self.mpu.get_z_angle()
                # For left turn, we subtract degrees (with inverted Z-axis)
                # Physical counter-clockwise rotation now gives negative Z changes
                target_angle = current_angle - degrees
                
                logger.info(f"Starting turn left from {current_angle:.1f}° to target {target_angle:.1f}°")
                
                # Use PID control to turn to target angle
                self._reset_pid()
                self.target_angle = target_angle
                
                # Start turning
                self._execute_turn_left(speed)
                self._is_moving = True
                
                # Start PID control
                await self._start_pid_control()
                
                # Wait until we reach the target angle
                start_time = time.time()
                max_duration = 10.0  # Maximum time to prevent infinite loops
                
                while self._is_moving and (time.time() - start_time) < max_duration:
                    current_angle = await self.mpu.get_z_angle()
                    # Calculate shortest angular distance to target
                    angle_diff = abs(((current_angle - target_angle + 180) % 360) - 180)
                    
                    logger.info(f"Current: {current_angle:.1f}°, Target: {target_angle:.1f}°, Diff: {angle_diff:.1f}°")
                    
                    if angle_diff <= self.pid_config["angle_tolerance"]:
                        logger.info(f"Reached target angle: {target_angle:.1f}°")
                        break
                    
                    await asyncio.sleep(0.05)
                
                # Stop motors
                self.stop_all_motors()
                await self._stop_pid_control()
                
                return True
            else:
                # Start new movement task with duration (disable PID for simple turns)
                self._current_movement_task = asyncio.create_task(
                    self._movement_with_timeout(self._execute_turn_left, speed, duration, disable_pid=True)
                )
                
                return await self._current_movement_task
            
        except asyncio.CancelledError:
            logger.info("Movement cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to turn left: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
    
    async def turn_right(self, speed: int = 50, duration: float = 1.0, degrees: float = None) -> bool:
        """
        Turn right with auto-stop, optionally for a specific angle
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            degrees: Degrees to turn (if None, turn for duration)
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass  # Expected cancellation
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # If using gyroscope and degrees is specified, calculate target angle
            target_angle = None
            if degrees is not None and self.use_gyro and self.mpu:
                current_angle = await self.mpu.get_z_angle()
                # For right turn, we add degrees (with inverted Z-axis)
                # Physical clockwise rotation now gives positive Z changes
                target_angle = current_angle + degrees
                
                logger.info(f"Starting turn right from {current_angle:.1f}° to target {target_angle:.1f}°")
                
                # Use PID control to turn to target angle
                self._reset_pid()
                self.target_angle = target_angle
                
                # Start turning
                self._execute_turn_right(speed)
                self._is_moving = True
                
                # Start PID control
                await self._start_pid_control()
                
                # Wait until we reach the target angle
                start_time = time.time()
                max_duration = 10.0  # Maximum time to prevent infinite loops
                
                while self._is_moving and (time.time() - start_time) < max_duration:
                    current_angle = await self.mpu.get_z_angle()
                    # Calculate shortest angular distance to target
                    angle_diff = abs(((current_angle - target_angle + 180) % 360) - 180)
                    
                    logger.info(f"Current: {current_angle:.1f}°, Target: {target_angle:.1f}°, Diff: {angle_diff:.1f}°")
                    
                    if angle_diff <= self.pid_config["angle_tolerance"]:
                        logger.info(f"Reached target angle: {target_angle:.1f}°")
                        break
                    
                    await asyncio.sleep(0.05)
                
                # Stop motors
                self.stop_all_motors()
                await self._stop_pid_control()
                
                return True
            else:
                # Start new movement task with duration (disable PID for simple turns)
                self._current_movement_task = asyncio.create_task(
                    self._movement_with_timeout(self._execute_turn_right, speed, duration, disable_pid=True)
                )
                
                return await self._current_movement_task
            
        except asyncio.CancelledError:
            logger.info("Movement cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to turn right: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
    
    async def strafe_left(self, speed: int = 50, duration: float = 1.0, maintain_heading: bool = True) -> bool:
        """
        Strafe left using mecanum wheel kinematics with auto-stop
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading if maintaining orientation
            target_angle = None
            if maintain_heading and self.use_gyro and self.mpu:
                target_angle = await self.mpu.get_z_angle()
            
            # Start new movement task
            self._current_movement_task = asyncio.create_task(
                self._movement_with_timeout(self._execute_strafe_left, speed, duration, target_angle)
            )
            
            return await self._current_movement_task
            
        except asyncio.CancelledError:
            logger.info("Movement cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to strafe left: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
    
    async def strafe_right(self, speed: int = 50, duration: float = 1.0, maintain_heading: bool = True) -> bool:
        """
        Strafe right using mecanum wheel kinematics with auto-stop
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading if maintaining orientation
            target_angle = None
            if maintain_heading and self.use_gyro and self.mpu:
                target_angle = await self.mpu.get_z_angle()
            
            # Start new movement task
            self._current_movement_task = asyncio.create_task(
                self._movement_with_timeout(self._execute_strafe_right, speed, duration, target_angle)
            )
            
            return await self._current_movement_task
            
        except asyncio.CancelledError:
            logger.info("Movement cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to strafe right: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
            
    async def move_diagonal_forward_left(self, speed: int = 50, duration: float = 1.0, maintain_heading: bool = True) -> bool:
        """
        Move diagonal forward-left with auto-stop
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading if maintaining orientation
            target_angle = None
            if maintain_heading and self.use_gyro and self.mpu:
                target_angle = await self.mpu.get_z_angle()
            
            # Start new movement task
            self._current_movement_task = asyncio.create_task(
                self._movement_with_timeout(self._execute_diagonal_forward_left, speed, duration, target_angle)
            )
            
            return await self._current_movement_task
            
        except asyncio.CancelledError:
            logger.info("Movement cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to move diagonal forward-left: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
            
    async def move_diagonal_forward_right(self, speed: int = 50, duration: float = 1.0, maintain_heading: bool = True) -> bool:
        """
        Move diagonal forward-right with auto-stop
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading if maintaining orientation
            target_angle = None
            if maintain_heading and self.use_gyro and self.mpu:
                target_angle = await self.mpu.get_z_angle()
            
            # Start new movement task
            self._current_movement_task = asyncio.create_task(
                self._movement_with_timeout(self._execute_diagonal_forward_right, speed, duration, target_angle)
            )
            
            return await self._current_movement_task
            
        except asyncio.CancelledError:
            logger.info("Movement cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to move diagonal forward-right: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
            
    async def move_diagonal_backward_left(self, speed: int = 50, duration: float = 1.0, maintain_heading: bool = True) -> bool:
        """
        Move diagonal backward-left with auto-stop
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading if maintaining orientation
            target_angle = None
            if maintain_heading and self.use_gyro and self.mpu:
                target_angle = await self.mpu.get_z_angle()
            
            # Start new movement task
            self._current_movement_task = asyncio.create_task(
                self._movement_with_timeout(self._execute_diagonal_backward_left, speed, duration, target_angle)
            )
            
            return await self._current_movement_task
            
        except asyncio.CancelledError:
            logger.info("Movement cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to move diagonal backward-left: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
            
    async def move_diagonal_backward_right(self, speed: int = 50, duration: float = 1.0, maintain_heading: bool = True) -> bool:
        """
        Move diagonal backward-right with auto-stop
        
        Args:
            speed: Speed value (0-100)
            duration: Duration in seconds (default: 1.0 second)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            bool: Success status
        """
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading if maintaining orientation
            target_angle = None
            if maintain_heading and self.use_gyro and self.mpu:
                target_angle = await self.mpu.get_z_angle()
            
            # Start new movement task
            self._current_movement_task = asyncio.create_task(
                self._movement_with_timeout(self._execute_diagonal_backward_right, speed, duration, target_angle)
            )
            
            return await self._current_movement_task
            
        except asyncio.CancelledError:
            logger.info("Movement cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to move diagonal backward-right: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
    
    def _calculate_distance_from_power_and_time(self, power: int, duration: float, wheel_config: Dict, motor_performance: Dict) -> float:
        """
        Calculate approximate distance traveled based on motor power and time
        
        Args:
            power: Motor power percentage (0-100)
            duration: Movement duration in seconds
            wheel_config: Wheel configuration dictionary
            motor_performance: Motor performance dictionary
            
        Returns:
            float: Estimated distance traveled in millimeters
        """
        try:
            # Calculate wheel circumference if not provided
            circumference_mm = wheel_config.get("circumference_mm")
            if circumference_mm is None:
                diameter_mm = wheel_config.get("diameter_mm", 65)  # Default 65mm
                circumference_mm = math.pi * diameter_mm
            
            # Get RPM for the given power level using interpolation
            power_to_rpm = motor_performance.get("power_to_rpm_mapping", {})
            
            # Find RPM using linear interpolation
            rpm = 0
            if power in power_to_rpm:
                rpm = power_to_rpm[power]
            else:
                # Linear interpolation between nearest values
                powers = sorted(power_to_rpm.keys())
                if power < powers[0]:
                    rpm = power_to_rpm[powers[0]] * (power / powers[0])
                elif power > powers[-1]:
                    rpm = power_to_rpm[powers[-1]] * (power / powers[-1])
                else:
                    # Find bracketing values
                    for i in range(len(powers) - 1):
                        if powers[i] <= power <= powers[i + 1]:
                            # Linear interpolation
                            p1, p2 = powers[i], powers[i + 1]
                            rpm1, rpm2 = power_to_rpm[p1], power_to_rpm[p2]
                            rpm = rpm1 + (rpm2 - rpm1) * ((power - p1) / (p2 - p1))
                            break
            
            # Apply efficiency and load factors
            efficiency_factor = motor_performance.get("efficiency_factor", 0.85)
            load_factor = motor_performance.get("load_factor", 0.9)
            gear_ratio = wheel_config.get("gear_ratio", 1.0)
            
            # Calculate effective RPM
            effective_rpm = rpm * efficiency_factor * load_factor / gear_ratio
            
            # Calculate revolutions during the time period
            revolutions = (effective_rpm * duration) / 60.0  # Convert minutes to seconds
            
            # Calculate distance
            distance_mm = revolutions * circumference_mm
            
            logger.debug(f"Distance calculation: Power={power}%, Duration={duration}s, "
                        f"RPM={rpm:.1f}, Effective RPM={effective_rpm:.1f}, "
                        f"Revolutions={revolutions:.3f}, Distance={distance_mm:.1f}mm")
            
            return distance_mm
            
        except Exception as e:
            logger.error(f"Error calculating distance: {e}")
            return 0.0
    
    def _calculate_time_for_distance(self, target_distance_mm: float, power: int, wheel_config: Dict, motor_performance: Dict) -> float:
        """
        Calculate time needed to travel a specific distance at given power
        
        Args:
            target_distance_mm: Target distance in millimeters
            power: Motor power percentage (0-100)
            wheel_config: Wheel configuration dictionary
            motor_performance: Motor performance dictionary
            
        Returns:
            float: Estimated time needed in seconds
        """
        try:
            # Calculate wheel circumference if not provided
            circumference_mm = wheel_config.get("circumference_mm")
            if circumference_mm is None:
                diameter_mm = wheel_config.get("diameter_mm", 65)  # Default 65mm
                circumference_mm = math.pi * diameter_mm
            
            # Get RPM for the given power level (same logic as distance calculation)
            power_to_rpm = motor_performance.get("power_to_rpm_mapping", {})
            
            rpm = 0
            if power in power_to_rpm:
                rpm = power_to_rpm[power]
            else:
                # Linear interpolation between nearest values
                powers = sorted(power_to_rpm.keys())
                if power < powers[0]:
                    rpm = power_to_rpm[powers[0]] * (power / powers[0])
                elif power > powers[-1]:
                    rpm = power_to_rpm[powers[-1]] * (power / powers[-1])
                else:
                    for i in range(len(powers) - 1):
                        if powers[i] <= power <= powers[i + 1]:
                            p1, p2 = powers[i], powers[i + 1]
                            rpm1, rpm2 = power_to_rpm[p1], power_to_rpm[p2]
                            rpm = rpm1 + (rpm2 - rpm1) * ((power - p1) / (p2 - p1))
                            break
            
            # Apply efficiency and load factors
            efficiency_factor = motor_performance.get("efficiency_factor", 0.85)
            load_factor = motor_performance.get("load_factor", 0.9)
            gear_ratio = wheel_config.get("gear_ratio", 1.0)
            
            # Calculate effective RPM
            effective_rpm = rpm * efficiency_factor * load_factor / gear_ratio
            
            if effective_rpm <= 0:
                logger.error("Invalid effective RPM calculated")
                return 0.0
            
            # Calculate required revolutions for target distance
            required_revolutions = target_distance_mm / circumference_mm
            
            # Calculate time needed (convert RPM to revolutions per second)
            time_seconds = (required_revolutions * 60.0) / effective_rpm
            
            logger.debug(f"Time calculation: Distance={target_distance_mm}mm, Power={power}%, "
                        f"RPM={rpm:.1f}, Effective RPM={effective_rpm:.1f}, "
                        f"Required revolutions={required_revolutions:.3f}, Time={time_seconds:.2f}s")
            
            return time_seconds
            
        except Exception as e:
            logger.error(f"Error calculating time for distance: {e}")
            return 0.0
    
    async def move_forward_distance(self, distance_mm: float, speed: int = 50, 
                                  wheel_config: Dict = None, motor_performance: Dict = None,
                                  maintain_heading: bool = True) -> Tuple[bool, float]:
        """
        Move forward for a specific distance with distance estimation
        
        Args:
            distance_mm: Target distance to move in millimeters
            speed: Speed value (0-100)
            wheel_config: Wheel configuration (if None, will try to import from config)
            motor_performance: Motor performance data (if None, will try to import from config)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            Tuple[bool, float]: (Success status, Estimated distance traveled in mm)
        """
        try:
            # Get config if not provided
            if wheel_config is None or motor_performance is None:
                try:
                    config_manager = ConfigManager()
                    config = config_manager.get_config()
                    if wheel_config is None:
                        wheel_config = config.wheel_config
                    if motor_performance is None:
                        motor_performance = config.motor_performance
                except Exception as e:
                    logger.error(f"Could not load wheel/motor config: {e}")
                    return False, 0.0
            
            # Calculate time needed for the target distance
            duration = self._calculate_time_for_distance(distance_mm, speed, wheel_config, motor_performance)
            
            if duration <= 0:
                logger.error(f"Invalid duration calculated: {duration}")
                return False, 0.0
            
            logger.info(f"Moving forward {distance_mm}mm at {speed}% speed for {duration:.2f}s")
            
            # Execute the movement
            success = await self.move_forward(speed=speed, duration=duration, maintain_heading=maintain_heading)
            
            # Calculate actual distance traveled (based on time and power)
            actual_distance = self._calculate_distance_from_power_and_time(speed, duration, wheel_config, motor_performance)
            
            logger.info(f"Forward movement completed. Target: {distance_mm}mm, "
                       f"Estimated actual: {actual_distance:.1f}mm, "
                       f"Error: {abs(distance_mm - actual_distance):.1f}mm")
            
            return success, actual_distance
            
        except Exception as e:
            logger.error(f"Failed to move forward distance: {e}")
            return False, 0.0
    
    async def move_backward_distance(self, distance_mm: float, speed: int = 50,
                                   wheel_config: Dict = None, motor_performance: Dict = None,
                                   maintain_heading: bool = True) -> Tuple[bool, float]:
        """
        Move backward for a specific distance with distance estimation
        
        Args:
            distance_mm: Target distance to move in millimeters
            speed: Speed value (0-100)
            wheel_config: Wheel configuration (if None, will try to import from config)
            motor_performance: Motor performance data (if None, will try to import from config)
            maintain_heading: Whether to maintain current heading using gyroscope
            
        Returns:
            Tuple[bool, float]: (Success status, Estimated distance traveled in mm)
        """
        try:
            # Get config if not provided
            if wheel_config is None or motor_performance is None:
                try:
                    config_manager = ConfigManager()
                    config = config_manager.get_config()
                    if wheel_config is None:
                        wheel_config = config.wheel_config
                    if motor_performance is None:
                        motor_performance = config.motor_performance
                except Exception as e:
                    logger.error(f"Could not load wheel/motor config: {e}")
                    return False, 0.0
            
            # Calculate time needed for the target distance
            duration = self._calculate_time_for_distance(distance_mm, speed, wheel_config, motor_performance)
            
            if duration <= 0:
                logger.error(f"Invalid duration calculated: {duration}")
                return False, 0.0
            
            logger.info(f"Moving backward {distance_mm}mm at {speed}% speed for {duration:.2f}s")
            
            # Execute the movement
            success = await self.move_backward(speed=speed, duration=duration, maintain_heading=maintain_heading)
            
            # Calculate actual distance traveled (based on time and power)
            actual_distance = self._calculate_distance_from_power_and_time(speed, duration, wheel_config, motor_performance)
            
            logger.info(f"Backward movement completed. Target: {distance_mm}mm, "
                       f"Estimated actual: {actual_distance:.1f}mm, "
                       f"Error: {abs(distance_mm - actual_distance):.1f}mm")
            
            return success, actual_distance
            
        except Exception as e:
            logger.error(f"Failed to move backward distance: {e}")
            return False, 0.0
    
    async def calibrate_movement_parameters(self, test_distance_mm: float = 200, test_speed: int = 50,
                                          wheel_config: Dict = None, motor_performance: Dict = None) -> Dict:
        """
        Calibrate movement parameters by performing test movements and measuring actual distance
        This function helps improve distance estimation accuracy
        
        Args:
            test_distance_mm: Test distance for calibration in millimeters
            test_speed: Test speed for calibration (0-100)
            wheel_config: Wheel configuration (if None, will try to import from config)
            motor_performance: Motor performance data (if None, will try to import from config)
            
        Returns:
            Dict: Calibration results and suggested correction factors
        """
        try:
            logger.info(f"Starting movement calibration with {test_distance_mm}mm at {test_speed}% speed")
            logger.info("Please measure the actual distance traveled manually for accurate calibration")
            
            # Get config if not provided
            if wheel_config is None or motor_performance is None:
                try:
                    config_manager = ConfigManager()
                    config = config_manager.get_config()
                    if wheel_config is None:
                        wheel_config = config.wheel_config
                    if motor_performance is None:
                        motor_performance = config.motor_performance
                except Exception as e:
                    logger.error(f"Could not load wheel/motor config: {e}")
                    return {}
            
            # Perform forward test
            logger.info("Performing forward movement test...")
            forward_success, forward_estimated = await self.move_forward_distance(
                test_distance_mm, test_speed, wheel_config, motor_performance, maintain_heading=True
            )
            
            await asyncio.sleep(2)  # Pause between tests
            
            # Perform backward test
            logger.info("Performing backward movement test...")
            backward_success, backward_estimated = await self.move_backward_distance(
                test_distance_mm, test_speed, wheel_config, motor_performance, maintain_heading=True
            )
            
            # Calculate calibration results
            calibration_results = {
                "test_parameters": {
                    "target_distance_mm": test_distance_mm,
                    "test_speed": test_speed,
                    "timestamp": time.time()
                },
                "forward_test": {
                    "success": forward_success,
                    "estimated_distance_mm": forward_estimated,
                    "error_mm": abs(test_distance_mm - forward_estimated) if forward_success else None
                },
                "backward_test": {
                    "success": backward_success,
                    "estimated_distance_mm": backward_estimated,
                    "error_mm": abs(test_distance_mm - backward_estimated) if backward_success else None
                },
                "suggestions": {
                    "measure_actual_distance": "Please measure the actual distance traveled and compare with estimates",
                    "adjustment_formula": "correction_factor = actual_distance / estimated_distance",
                    "apply_correction": "Update MOTOR_PERFORMANCE efficiency_factor with correction_factor"
                }
            }
            
            logger.info("Calibration completed. Results:")
            logger.info(f"Forward - Estimated: {forward_estimated:.1f}mm")
            logger.info(f"Backward - Estimated: {backward_estimated:.1f}mm")
            logger.info("Please measure actual distances and apply correction factors to config")
            
            return calibration_results
            
        except Exception as e:
            logger.error(f"Error during movement calibration: {e}")
            return {}
    
    async def rotate_right_degrees(self, degrees: float, speed: int = 50, timeout: float = 10.0) -> bool:
        """
        Rotate robot clockwise (right) by a specific number of degrees using gyroscope feedback
        
        Args:
            degrees: Degrees to rotate clockwise (positive value)
            speed: Speed value (0-100)
            timeout: Maximum time to try reaching the target in seconds
            
        Returns:
            bool: Success status (True if target reached, False if timeout)
        """
        if not self.use_gyro or not self.mpu:
            logger.error("Cannot rotate by degrees without gyroscope")
            return False
            
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading
            initial_angle = await self.mpu.get_z_angle()
            
            # Calculate target angle (clockwise/right rotation increases angle with inverted Z-axis)
            target_angle = initial_angle + degrees
            if target_angle >= 360:
                target_angle -= 360
            
            logger.info(f"Starting {degrees:.1f}° clockwise rotation from {initial_angle:.1f}° to {target_angle:.1f}°")
            
            # Use rotate_to_heading for the actual rotation
            success = await self.rotate_to_heading(target_angle, speed, timeout)
            
            # Get final angle and calculate actual rotation
            final_angle = await self.mpu.get_z_angle()
            actual_rotation = final_angle - initial_angle  # Right turn increases angle with inverted Z-axis
            
            # Handle angle wraparound
            if actual_rotation > 180:
                actual_rotation -= 360
            elif actual_rotation < -180:
                actual_rotation += 360
                actual_rotation -= 360
            elif actual_rotation < -180:
                actual_rotation += 360
            
            logger.info(f"Rotation completed. Target: {degrees:.1f}°, Actual: {abs(actual_rotation):.1f}°, Error: {abs(abs(actual_rotation) - degrees):.1f}°")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to rotate right {degrees}°: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
    
    async def rotate_left_degrees(self, degrees: float, speed: int = 50, timeout: float = 10.0) -> bool:
        """
        Rotate robot counter-clockwise (left) by a specific number of degrees using gyroscope feedback
        
        Args:
            degrees: Degrees to rotate counter-clockwise (positive value)
            speed: Speed value (0-100)
            timeout: Maximum time to try reaching the target in seconds
            
        Returns:
            bool: Success status (True if target reached, False if timeout)
        """
        if not self.use_gyro or not self.mpu:
            logger.error("Cannot rotate by degrees without gyroscope")
            return False
            
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Get current heading
            initial_angle = await self.mpu.get_z_angle()
            
            # Calculate target angle (counter-clockwise/left rotation decreases angle with inverted Z-axis)
            target_angle = initial_angle - degrees
            if target_angle < 0:
                target_angle += 360
            
            logger.info(f"Starting {degrees:.1f}° counter-clockwise rotation from {initial_angle:.1f}° to {target_angle:.1f}°")
            
            # Use rotate_to_heading for the actual rotation
            success = await self.rotate_to_heading(target_angle, speed, timeout)
            
            # Get final angle and calculate actual rotation
            final_angle = await self.mpu.get_z_angle()
            actual_rotation = initial_angle - final_angle  # Left turn decreases angle with inverted Z-axis
            
            # Handle angle wraparound
            if actual_rotation > 180:
                actual_rotation -= 360
            elif actual_rotation < -180:
                actual_rotation += 360
            
            logger.info(f"Rotation completed. Target: {degrees:.1f}°, Actual: {abs(actual_rotation):.1f}°, Error: {abs(abs(actual_rotation) - degrees):.1f}°")
            
            return success
            
        except Exception as e:
            logger.error(f"Failed to rotate left {degrees}°: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False

    async def rotate_to_heading(self, target_heading: float, speed: int = 50, timeout: float = 10.0) -> bool:
        """
        Rotate robot to a specific absolute heading using gyroscope feedback
        
        Args:
            target_heading: Target heading in degrees (0-359)
            speed: Speed value (0-100)
            timeout: Maximum time to try reaching the target in seconds
            
        Returns:
            bool: Success status (True if target reached, False if timeout)
        """
        if not self.use_gyro or not self.mpu:
            logger.error("Cannot rotate to heading without gyroscope")
            return False
            
        try:
            # Cancel any previous movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
                try:
                    await self._current_movement_task
                except asyncio.CancelledError:
                    pass
                await asyncio.sleep(0.1)  # Brief pause for cleanup
            
            # Reset PID controller
            self._reset_pid()
            
            # Get current heading using z_angle for consistency with turn functions
            current_heading = await self.mpu.get_z_angle()
            
            # Normalize headings to 0-360 range for clearer logging
            normalized_target = target_heading % 360
            normalized_current = current_heading % 360
            
            # Calculate shortest direction to turn
            heading_diff = ((normalized_target - normalized_current + 180) % 360) - 180
            
            logger.info(f"Starting rotation from {normalized_current:.1f}° to target {normalized_target:.1f}°, diff: {heading_diff:.1f}°")
            
            # Set the target angle for PID control
            self.target_angle = normalized_target
            
            # Start turning in the appropriate direction
            if heading_diff > 0:
                # Turn right (clockwise)
                logger.info(f"Turning right (clockwise) at speed {speed}")
                self._execute_turn_right(speed)
            else:
                # Turn left (counter-clockwise)
                logger.info(f"Turning left (counter-clockwise) at speed {speed}")
                self._execute_turn_left(speed)
                
            self._is_moving = True
            
            # Start PID control
            await self._start_pid_control()
            
            # Wait until we reach the target heading or timeout
            start_time = time.time()
            reached_target = False
            
            while self._is_moving and (time.time() - start_time) < timeout:
                # Get the latest angle using z_angle for continuous accurate reading
                current_heading = await self.mpu.get_z_angle()
                normalized_current = current_heading % 360
                
                # Calculate absolute difference accounting for wraparound
                heading_diff = abs(((normalized_current - normalized_target + 180) % 360) - 180)
                
                logger.info(f"Current: {normalized_current:.1f}°, Target: {normalized_target:.1f}°, Diff: {heading_diff:.1f}°")
                
                if heading_diff <= self.pid_config["angle_tolerance"]:
                    logger.info(f"Reached target heading: {normalized_target:.1f}°")
                    reached_target = True
                    break
                
                # Adjust speed based on how close we are to the target
                adjustment_factor = min(1.0, max(0.3, heading_diff / 45.0))
                adjusted_speed = int(speed * adjustment_factor)
                
                # Update direction based on shortest path
                new_heading_diff = ((normalized_target - normalized_current + 180) % 360) - 180
                
                # Ensure we don't oscillate near the target by using a minimum speed
                min_adjusted_speed = max(20, adjusted_speed)
                
                if new_heading_diff > 0:
                    # Turn right (clockwise)
                    logger.info(f"Turning right at {min_adjusted_speed}% speed")
                    if not self._execute_turn_right(min_adjusted_speed):
                        break
                else:
                    # Turn left (counter-clockwise)  
                    logger.info(f"Turning left at {min_adjusted_speed}% speed")
                    if not self._execute_turn_left(min_adjusted_speed):
                        break
                
                await asyncio.sleep(0.05)
            
            # Stop motors
            self.stop_all_motors()
            await self._stop_pid_control()
            
            # Final heading check using z_angle for consistency
            final_heading = await self.mpu.get_z_angle()
            final_diff = abs(((final_heading - normalized_target + 180) % 360) - 180)
            logger.info(f"Rotation completed. Final heading: {final_heading:.1f}°, Target: {normalized_target:.1f}°, Final diff: {final_diff:.1f}°")
            
            return reached_target
            
        except asyncio.CancelledError:
            logger.info("Rotation cancelled")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
        except Exception as e:
            logger.error(f"Failed to rotate to heading: {e}")
            self.stop_all_motors()
            await self._stop_pid_control()
            return False
    
    async def calibrate_gyroscope(self) -> bool:
        """
        Calibrate the gyroscope to eliminate drift
        
        Returns:
            bool: Success status
        """
        if not self.use_gyro or not self.mpu:
            logger.error("Gyroscope not available for calibration")
            return False
            
        try:
            logger.info("Calibrating gyroscope...")
            result = await self.mpu.calibrate()
            if result:
                logger.info("Gyroscope calibration successful")
            else:
                logger.error("Gyroscope calibration failed")
            return result
        except Exception as e:
            logger.error(f"Error during gyroscope calibration: {e}")
            return False
            
    def calibrate_gyroscope_sync(self) -> bool:
        """
        Calibrate the gyroscope to eliminate drift (synchronous version)
        
        Returns:
            bool: Success status
        """
        if not self.use_gyro or not self.mpu:
            logger.error("Gyroscope not available for calibration")
            return False
            
        try:
            logger.info("Calibrating gyroscope (sync)...")
            result = self.mpu.calibrate_sync()
            if result:
                logger.info("Gyroscope calibration successful")
            else:
                logger.error("Gyroscope calibration failed")
            return result
        except Exception as e:
            logger.error(f"Error during gyroscope calibration: {e}")
            return False
    
    def get_movement_status(self) -> Dict:
        """
        Get current movement status with orientation if available
        
        Returns:
            Dict: Status information including movement state and orientation
        """
        try:
            status = {
                "state": "moving" if self._is_moving else "stopped",
                "orientation": None
            }
            
            if self.use_gyro and self.mpu:
                try:
                    # Since this is a sync function, we can't await these
                    # Just indicate gyro is available without live data
                    status["orientation"] = {
                        "gyro_available": True,
                        "note": "Use async methods for live orientation data"
                    }
                except Exception as e:
                    logger.warning(f"Could not check gyro availability: {e}")
                    status["orientation"] = None
                
            return status
        except Exception as e:
            logger.error(f"Failed to get movement status: {e}")
            return {"state": "unknown", "orientation": None}
    
    def cleanup(self):
        """Clean up movement controller resources"""
        try:
            # Cancel any ongoing movement
            if self._current_movement_task and not self._current_movement_task.done():
                self._current_movement_task.cancel()
            
            # Cancel PID control task
            if self._pid_control_task and not self._pid_control_task.done():
                self._pid_control_task.cancel()
            
            self.stop_all_motors()
            self.pca.cleanup()
            
            # Clean up MPU if available
            if self.mpu:
                self.mpu.cleanup()
                
            logger.info("Movement controller resources cleaned up")
        except Exception as e:
            logger.error(f"Error during movement controller cleanup: {e}")
