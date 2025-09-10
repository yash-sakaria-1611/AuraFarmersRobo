#!/usr/bin/env python3
"""
MPU6050 Controller Module for AiBot - FIXED VERSION
Handles gyroscope/accelerometer sensor for orientation tracking and feedback control
"""

import logging
import time
import math
import asyncio
from typing import Dict, Optional, List, Deque
from collections import deque
from smbus2 import SMBus

logger = logging.getLogger(__name__)

# MPU6050 Registers
MPU6050_ADDR = 0x68
PWR_MGMT_1 = 0x6B
ACCEL_XOUT_H = 0x3B
GYRO_XOUT_H = 0x43
GYRO_CONFIG = 0x1B
ACCEL_CONFIG = 0x1C
WHO_AM_I = 0x75
DLPF_CFG = 0x1A

class MPU6050Controller:
    """Controller for MPU6050 gyroscope/accelerometer sensor for orientation feedback"""
    
    def __init__(self, i2c_bus: int = 1, calibration_samples: int = 200):
        """
        Initialize MPU6050 controller
        
        Args:
            i2c_bus: I2C bus number (default: 1 for Raspberry Pi)
            calibration_samples: Number of samples to collect for calibration
        """
        self.bus = None
        self.i2c_bus = i2c_bus
        self.calibration_samples = calibration_samples
        self.initialized = False
        
        # Sensor data
        self.angle_x = 0.0
        self.angle_y = 0.0
        self.angle_z = 0.0
        self.gyro_x = 0.0
        self.gyro_y = 0.0
        self.gyro_z = 0.0
        self.accel_x = 0.0
        self.accel_y = 0.0
        self.accel_z = 0.0
        
        # Calibration
        self.gyro_offset_x = 0.0
        self.gyro_offset_y = 0.0
        self.gyro_offset_z = 0.0
        
        # Filtering
        self.filter_size = 5  # Reduced from 10 to be more responsive
        self.filter_buffer_x = deque([0] * self.filter_size, maxlen=self.filter_size)
        self.filter_buffer_y = deque([0] * self.filter_size, maxlen=self.filter_size)
        self.filter_buffer_z = deque([0] * self.filter_size, maxlen=self.filter_size)
        
        # Complementary filter coefficient - increased accelerometer influence
        self.alpha = 0.95  # 95% gyroscope, 5% accelerometer for better stability
        
        # Timing
        self.last_read_time = time.time()
        self.update_interval = 0.01  # Target update interval in seconds
        
        # Debug flag
        self.debug = True
        
        logger.info("MPU6050 controller initialized")
    
    async def initialize(self) -> bool:
        """
        Initialize the MPU6050 sensor and configure settings
        
        Returns:
            bool: Success status
        """
        try:
            logger.info("Initializing MPU6050 sensor...")
            self.bus = SMBus(self.i2c_bus)
            
            # Wake up the MPU6050 by writing 0 to the power management register
            self.bus.write_byte_data(MPU6050_ADDR, PWR_MGMT_1, 0)
            logger.info("MPU6050 wakeup command sent successfully")
            
            # Wait for sensor to stabilize
            await asyncio.sleep(0.2)
            
            # Configure settings for better performance
            try:
                # Set gyro range to ±250 deg/s for better precision
                self.bus.write_byte_data(MPU6050_ADDR, GYRO_CONFIG, 0x00)  # 0x00 = ±250 deg/s
                
                # Set accel range to ±2g for better precision
                self.bus.write_byte_data(MPU6050_ADDR, ACCEL_CONFIG, 0x00)  # 0x00 = ±2g
                
                # Configure Digital Low Pass Filter for better readings
                # 0x03 = ~44Hz bandwidth, which is a good balance between
                # response time and noise reduction
                self.bus.write_byte_data(MPU6050_ADDR, DLPF_CFG, 0x03)
                
                logger.info("MPU6050 sensor configured for optimal precision")
            except Exception as e:
                logger.warning(f"Failed to configure MPU6050 settings: {e}")
            
            # Verify device is responding by reading WHO_AM_I register
            try:
                device_id = self.bus.read_byte_data(MPU6050_ADDR, WHO_AM_I)
                
                if device_id == 0x68:
                    logger.info(f"MPU6050 identified successfully (ID: 0x{device_id:02x})")
                else:
                    logger.warning(f"Unexpected device ID: 0x{device_id:02x}, expected 0x68")
            except Exception as e:
                logger.error(f"MPU6050 identification test failed: {e}")
                return False
            
            # Read some initial data to verify functionality
            try:
                self._read_raw_data()
                logger.info(f"Initial readings - Gyro: X={self.gyro_x:.2f}, Y={self.gyro_y:.2f}, Z={self.gyro_z:.2f}")
                logger.info(f"Initial readings - Accel: X={self.accel_x:.2f}, Y={self.accel_y:.2f}, Z={self.accel_z:.2f}")
            except Exception as e:
                logger.error(f"Failed to get initial readings: {e}")
                return False
            
            # Reset the angles and timer
            self.angle_x = 0.0
            self.angle_y = 0.0
            self.angle_z = 0.0
            self.last_read_time = time.time()
            
            self.initialized = True
            logger.info("MPU6050 initialized successfully")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize MPU6050: {e}")
            return False
    
    async def calibrate(self) -> bool:
        """
        Calibrate the gyroscope by taking multiple readings at rest
        
        Returns:
            bool: Success status
        """
        try:
            logger.info(f"Calibrating MPU6050 with {self.calibration_samples} samples...")
            
            # Ensure we're initialized
            if not self.initialized:
                success = await self.initialize()
                if not success:
                    logger.error("Cannot calibrate - MPU6050 initialization failed")
                    return False
            
            # Reset angles before calibration
            self.angle_x = 0.0
            self.angle_y = 0.0
            self.angle_z = 0.0
            
            # Take a bit longer pause before calibration to let the sensor stabilize
            await asyncio.sleep(1.0)
            
            # Store all samples for better statistical analysis
            gyro_samples_x = []
            gyro_samples_y = []
            gyro_samples_z = []
            
            # Take multiple samples with more time between them for better accuracy
            for i in range(self.calibration_samples):
                # Read raw data without offset correction
                self._read_raw_data_for_calibration()
                
                # Store samples
                gyro_samples_x.append(self.gyro_x)
                gyro_samples_y.append(self.gyro_y)
                gyro_samples_z.append(self.gyro_z)
                
                # Log intermediate values occasionally to help with debugging
                if i % 50 == 0 or i == self.calibration_samples - 1:
                    logger.debug(f"Calibration sample {i+1}/{self.calibration_samples}: X={self.gyro_x:.3f}, Y={self.gyro_y:.3f}, Z={self.gyro_z:.3f}")
                
                await asyncio.sleep(0.01)  # Short delay between samples
            
            # Calculate average offset
            self.gyro_offset_x = sum(gyro_samples_x) / len(gyro_samples_x)
            self.gyro_offset_y = sum(gyro_samples_y) / len(gyro_samples_y)
            self.gyro_offset_z = sum(gyro_samples_z) / len(gyro_samples_z)
            
            # Calculate standard deviation to identify unstable readings
            x_std = self._calculate_std(gyro_samples_x)
            y_std = self._calculate_std(gyro_samples_y)
            z_std = self._calculate_std(gyro_samples_z)
            
            logger.info(f"Calibration statistics:")
            logger.info(f"X-axis: Offset={self.gyro_offset_x:.4f}°/s, StdDev={x_std:.4f}°/s")
            logger.info(f"Y-axis: Offset={self.gyro_offset_y:.4f}°/s, StdDev={y_std:.4f}°/s")
            logger.info(f"Z-axis: Offset={self.gyro_offset_z:.4f}°/s, StdDev={z_std:.4f}°/s")
            
            # Warn if calibration is unstable
            if max(x_std, y_std, z_std) > 0.5:
                logger.warning("Calibration may be unreliable - sensor readings are unstable")
                logger.warning("Try to keep the sensor more stable during calibration")
            
            # Reset the time for accurate angle tracking
            self.last_read_time = time.time()
            
            # Reset angles after calibration
            self.angle_x = 0.0
            self.angle_y = 0.0
            self.angle_z = 0.0
            
            # Clear the filter buffers
            self.filter_buffer_x = deque([0] * self.filter_size, maxlen=self.filter_size)
            self.filter_buffer_y = deque([0] * self.filter_size, maxlen=self.filter_size)
            self.filter_buffer_z = deque([0] * self.filter_size, maxlen=self.filter_size)
            
            logger.info(f"Gyroscope calibration completed")
            return True
            
        except Exception as e:
            logger.error(f"Failed to calibrate MPU6050: {e}")
            return False
            
    def calibrate_sync(self) -> bool:
        """
        Synchronous version of calibrate() for use in non-async contexts
        
        Returns:
            bool: Success status
        """
        try:
            logger.info(f"Calibrating MPU6050 (sync) with {self.calibration_samples} samples...")
            
            # Ensure we're initialized
            if not self.bus:
                try:
                    self.bus = SMBus(self.i2c_bus)
                    # Wake up the MPU6050
                    self.bus.write_byte_data(MPU6050_ADDR, PWR_MGMT_1, 0)
                    logger.info("MPU6050 wakeup command sent successfully")
                    time.sleep(0.1)  # Wait for device to stabilize
                except Exception as e:
                    logger.error(f"Cannot calibrate - MPU6050 initialization failed: {e}")
                    return False
            
            # Reset angles before calibration
            self.angle_x = 0.0
            self.angle_y = 0.0
            self.angle_z = 0.0
            
            # Store all samples for better statistical analysis
            gyro_samples_x = []
            gyro_samples_y = []
            gyro_samples_z = []
            
            # Take longer stabilization pause
            time.sleep(1.0)
            
            for i in range(self.calibration_samples):
                self._read_raw_data_for_calibration()
                gyro_samples_x.append(self.gyro_x)
                gyro_samples_y.append(self.gyro_y)
                gyro_samples_z.append(self.gyro_z)
                time.sleep(0.01)
            
            # Calculate average offset
            self.gyro_offset_x = sum(gyro_samples_x) / len(gyro_samples_x)
            self.gyro_offset_y = sum(gyro_samples_y) / len(gyro_samples_y)
            self.gyro_offset_z = sum(gyro_samples_z) / len(gyro_samples_z)
            
            # Calculate standard deviation
            x_std = self._calculate_std(gyro_samples_x)
            y_std = self._calculate_std(gyro_samples_y)
            z_std = self._calculate_std(gyro_samples_z)
            
            logger.info(f"Calibration statistics:")
            logger.info(f"X-axis: Offset={self.gyro_offset_x:.4f}°/s, StdDev={x_std:.4f}°/s")
            logger.info(f"Y-axis: Offset={self.gyro_offset_y:.4f}°/s, StdDev={y_std:.4f}°/s")
            logger.info(f"Z-axis: Offset={self.gyro_offset_z:.4f}°/s, StdDev={z_std:.4f}°/s")
            
            logger.info(f"Gyroscope calibration completed")
            return True
            
        except Exception as e:
            logger.error(f"Failed to calibrate MPU6050 (sync): {e}")
            return False
    
    def _calculate_std(self, values):
        """Calculate standard deviation of a list of values"""
        if not values:
            return 0.0
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return math.sqrt(variance)
    
    def _read_raw_data_for_calibration(self) -> None:
        """Read raw sensor data without offset correction (for calibration)"""
        if not self.bus:
            logger.debug("MPU6050 not initialized")
            return
            
        try:
            # Read accelerometer data
            high = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H)
            low = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+1)
            self.accel_x = self._convert_to_signed(high << 8 | low) / 16384.0
            
            high = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+2)
            low = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+3)
            self.accel_y = self._convert_to_signed(high << 8 | low) / 16384.0
            
            high = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+4)
            low = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+5)
            self.accel_z = self._convert_to_signed(high << 8 | low) / 16384.0
            
            # Read gyroscope data WITHOUT offset correction
            high = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H)
            low = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+1)
            self.gyro_x = self._convert_to_signed(high << 8 | low) / 131.0
            
            high = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+2)
            low = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+3)
            self.gyro_y = self._convert_to_signed(high << 8 | low) / 131.0
            
            high = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+4)
            low = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+5)
            # Invert Z-axis so that right rotation = positive, left rotation = negative
            self.gyro_z = -(self._convert_to_signed(high << 8 | low) / 131.0)
            
        except Exception as e:
            logger.error(f"Error reading raw MPU6050 data: {e}")
    
    def _read_raw_data(self) -> None:
        """Read raw sensor data with offset correction"""
        if not self.bus:
            logger.debug("MPU6050 not initialized")
            return
            
        try:
            # Read accelerometer data
            high = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H)
            low = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+1)
            self.accel_x = self._convert_to_signed(high << 8 | low) / 16384.0  # ±2g
            
            high = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+2)
            low = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+3)
            self.accel_y = self._convert_to_signed(high << 8 | low) / 16384.0  # ±2g
            
            high = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+4)
            low = self.bus.read_byte_data(MPU6050_ADDR, ACCEL_XOUT_H+5)
            self.accel_z = self._convert_to_signed(high << 8 | low) / 16384.0  # ±2g
            
            # Read gyroscope data WITH offset correction
            high = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H)
            low = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+1)
            raw_gyro_x = self._convert_to_signed(high << 8 | low)
            self.gyro_x = (raw_gyro_x / 131.0) - self.gyro_offset_x  # ±250°/s
            
            high = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+2)
            low = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+3)
            raw_gyro_y = self._convert_to_signed(high << 8 | low)
            self.gyro_y = (raw_gyro_y / 131.0) - self.gyro_offset_y  # ±250°/s
            
            high = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+4)
            low = self.bus.read_byte_data(MPU6050_ADDR, GYRO_XOUT_H+5)
            raw_gyro_z = self._convert_to_signed(high << 8 | low)
            # Invert Z-axis so that right rotation = positive, left rotation = negative
            self.gyro_z = -((raw_gyro_z / 131.0) - self.gyro_offset_z)  # ±250°/s
            
            # Apply a threshold to eliminate noise/drift (if very small movement, consider it as no movement)
            gyro_threshold = 0.15  # degrees per second
            if abs(self.gyro_x) < gyro_threshold:
                self.gyro_x = 0.0
            if abs(self.gyro_y) < gyro_threshold:
                self.gyro_y = 0.0
            if abs(self.gyro_z) < gyro_threshold:
                self.gyro_z = 0.0
                
            # Debug high rate of change
            if self.debug and (abs(self.gyro_z) > 10.0):
                logger.debug(f"High rotation rate detected: {self.gyro_z:.2f}°/s")
                
        except Exception as e:
            logger.error(f"Error reading MPU6050 data: {e}")
    
    def _convert_to_signed(self, value: int) -> int:
        """Convert unsigned 16-bit to signed value"""
        if value >= 32768:
            return value - 65536
        return value
    
    async def update_angles(self) -> Dict[str, float]:
        """
        Update the orientation angles based on gyroscope and accelerometer data
        
        Returns:
            Dict with current angles and raw data
        """
        if not self.initialized:
            await self.initialize()
            
        # Read the raw sensor data
        self._read_raw_data()
        
        # Get the current time for integration
        current_time = time.time()
        
        # Initialize default return values in case of early return
        filtered_x = self.angle_x
        filtered_y = self.angle_y 
        filtered_z = self.angle_z
        
        if self.last_read_time:
            # Calculate time delta
            dt = current_time - self.last_read_time
            
            # Handle large time gaps (if function wasn't called for a while)
            if dt > 0.1:  # Cap at 100ms to prevent large jumps
                if self.debug:
                    logger.debug(f"Large time gap detected: {dt:.4f}s, limiting to {self.update_interval}s")
                dt = self.update_interval
                
            # Calculate pitch and roll from accelerometer
            # Only when the sensor is not experiencing high acceleration
            accel_magnitude = math.sqrt(self.accel_x**2 + self.accel_y**2 + self.accel_z**2)
            
            # If acceleration magnitude is close to 1g (0.8g-1.2g range), use accelerometer for pitch and roll
            accel_reliable = 0.8 <= accel_magnitude <= 1.2
            
            if accel_reliable:
                # Pitch and roll from accelerometer (in degrees)
                accel_roll = math.atan2(self.accel_y, math.sqrt(self.accel_x**2 + self.accel_z**2)) * 180 / math.pi
                accel_pitch = math.atan2(-self.accel_x, self.accel_z) * 180 / math.pi
            else:
                # If accelerometer is not reliable (e.g., during acceleration), use gyroscope only
                accel_roll = self.angle_x
                accel_pitch = self.angle_y
                
                if self.debug:
                    logger.debug(f"Unreliable acceleration detected: {accel_magnitude:.2f}g")
            
            # Integrate gyroscope data to get angles
            gyro_roll = self.angle_x + self.gyro_x * dt
            gyro_pitch = self.angle_y + self.gyro_y * dt
            gyro_yaw = self.angle_z + self.gyro_z * dt
            
            # Complementary filter - blend accelerometer and gyroscope
            if accel_reliable:
                # Standard complementary filter
                self.angle_x = self.alpha * gyro_roll + (1 - self.alpha) * accel_roll
                self.angle_y = self.alpha * gyro_pitch + (1 - self.alpha) * accel_pitch
            else:
                # If accelerometer is unreliable, trust gyroscope more
                self.angle_x = 0.98 * gyro_roll + 0.02 * accel_roll
                self.angle_y = 0.98 * gyro_pitch + 0.02 * accel_pitch
            
            # For yaw, we can only use gyroscope
            self.angle_z = gyro_yaw
            
            # Add to filter buffers for smoothing
            self.filter_buffer_x.append(self.angle_x)
            self.filter_buffer_y.append(self.angle_y)
            self.filter_buffer_z.append(self.angle_z)
            
            # Apply simple moving average filter
            filtered_x = sum(self.filter_buffer_x) / len(self.filter_buffer_x)
            filtered_y = sum(self.filter_buffer_y) / len(self.filter_buffer_y)
            filtered_z = sum(self.filter_buffer_z) / len(self.filter_buffer_z)
            
            # Normalize angle_z to keep it in -180 to 180 range
            filtered_z = ((filtered_z + 180) % 360) - 180
            
            # Log angle for debugging
            if self.debug and abs(self.gyro_z) > 1.0:
                logger.debug(f"Angle Z: {filtered_z:.2f}°, Gyro Z: {self.gyro_z:.4f}°/s, dt: {dt:.4f}s")
                
        # Update the last read time
        self.last_read_time = current_time
        
        return {
            "angle_x": filtered_x,
            "angle_y": filtered_y,
            "angle_z": filtered_z,
            "gyro_x": self.gyro_x,
            "gyro_y": self.gyro_y,
            "gyro_z": self.gyro_z,
            "accel_x": self.accel_x,
            "accel_y": self.accel_y,
            "accel_z": self.accel_z
        }
    
    async def get_yaw_angle(self) -> float:
        """
        Get current yaw (heading) angle
        
        Returns:
            float: Current yaw angle in degrees (-180 to 180)
        """
        try:
            # Update angles and return the filtered z-angle
            angles_data = await self.update_angles()
            return angles_data["angle_z"]
        except Exception as e:
            logger.error(f"Error getting yaw angle: {e}")
            return 0.0
            
    async def get_z_angle(self) -> float:
        """
        Get current z-axis (yaw) angle - alias for get_yaw_angle
        
        Returns:
            float: Current z-axis angle in degrees (-180 to 180)
        """
        return await self.get_yaw_angle()
        
    async def get_x_angle(self) -> float:
        """
        Get current x-axis (roll) angle
        
        Returns:
            float: Current x-axis angle in degrees
        """
        try:
            angles_data = await self.update_angles()
            return angles_data["angle_x"]
        except Exception as e:
            logger.error(f"Error getting x angle: {e}")
            return 0.0
            
    async def get_y_angle(self) -> float:
        """
        Get current y-axis (pitch) angle
        
        Returns:
            float: Current y-axis angle in degrees
        """
        try:
            angles_data = await self.update_angles()
            return angles_data["angle_y"]
        except Exception as e:
            logger.error(f"Error getting y angle: {e}")
            return 0.0
    
    def reset_angles(self) -> None:
        """Reset all angle tracking to zero"""
        self.angle_x = 0.0
        self.angle_y = 0.0
        self.angle_z = 0.0
        self.last_read_time = time.time()
        
        # Clear filter buffers
        self.filter_buffer_x = deque([0] * self.filter_size, maxlen=self.filter_size)
        self.filter_buffer_y = deque([0] * self.filter_size, maxlen=self.filter_size)
        self.filter_buffer_z = deque([0] * self.filter_size, maxlen=self.filter_size)
        
        logger.info("MPU6050 angles reset to zero")
    
    def cleanup(self) -> None:
        """Clean up MPU6050 resources"""
        try:
            if self.bus:
                self.bus.close()
                logger.info("MPU6050 resources cleaned up")
        except Exception as e:
            logger.error(f"Error cleaning up MPU6050: {e}")