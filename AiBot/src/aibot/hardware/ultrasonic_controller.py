#!/usr/bin/env python3
"""
Ultrasonic Sensor Controller Module for AiBot
Handles HC-SR04 ultrasonic distance sensor for obstacle detection and distance measurement
"""

import logging
import time
import asyncio
import statistics
from typing import Optional, List, Dict

# Try different GPIO libraries for maximum compatibility (Raspberry Pi 5 support)
GPIO_AVAILABLE = False
GPIO_LIB = None

try:
    import lgpio
    GPIO_LIB = "lgpio"
    GPIO_AVAILABLE = True
    logger = logging.getLogger(__name__)
    logger.info("Using lgpio library (Raspberry Pi 5 compatible)")
except ImportError:
    try:
        import RPi.GPIO as GPIO
        GPIO_LIB = "RPi.GPIO"
        GPIO_AVAILABLE = True
        logger = logging.getLogger(__name__)
        logger.info("Using RPi.GPIO library (legacy compatibility)")
    except ImportError:
        GPIO_AVAILABLE = False
        logger = logging.getLogger(__name__)
        logger.error("No GPIO library available - ultrasonic sensor will not work")

logger = logging.getLogger(__name__)


class UltrasonicController:
    """Controller for HC-SR04 ultrasonic distance sensor with Raspberry Pi 5 support"""
    
    def __init__(self, trigger_pin: int = 27, echo_pin: int = 17):
        """
        Initialize ultrasonic sensor controller
        
        Args:
            trigger_pin: GPIO pin number for trigger (default: 27)
            echo_pin: GPIO pin number for echo (default: 17)
        """
        self.trigger_pin = trigger_pin
        self.echo_pin = echo_pin
        self.initialized = False
        self.max_distance = 400.0  # Maximum reliable distance in cm
        self.min_distance = 2.0    # Minimum reliable distance in cm
        self.speed_of_sound = 34300  # cm/s at 20°C
        self.timeout = 0.03  # 30ms timeout for echo (equivalent to ~5m max range)
        
        # GPIO library specific variables
        self.gpio_handle = None  # For lgpio
        
        # Statistics tracking
        self.measurement_history = []
        self.history_size = 10
        
        logger.info(f"Ultrasonic controller initialized - Trigger: GPIO{trigger_pin}, Echo: GPIO{echo_pin}")
        logger.info(f"GPIO Library: {GPIO_LIB if GPIO_AVAILABLE else 'None'}")
    
    def initialize(self) -> bool:
        """
        Initialize GPIO pins for ultrasonic sensor
        
        Returns:
            bool: Success status
        """
        try:
            # Check if GPIO is available
            if not GPIO_AVAILABLE:
                logger.error("No GPIO library available - cannot initialize ultrasonic sensor")
                return False
            
            if GPIO_LIB == "lgpio":
                return self._initialize_lgpio()
            elif GPIO_LIB == "RPi.GPIO":
                return self._initialize_rpi_gpio()
            else:
                logger.error("Unknown GPIO library")
                return False
                
        except Exception as e:
            logger.error(f"Failed to initialize ultrasonic sensor: {e}")
            logger.error("This error often occurs due to:")
            logger.error("1. Insufficient permissions (try running with sudo)")
            logger.error("2. GPIO already in use by another process")
            logger.error("3. Hardware compatibility issues")
            logger.error("4. Unsupported Raspberry Pi model")
            return False
    
    def _initialize_lgpio(self) -> bool:
        """Initialize using lgpio library (Raspberry Pi 5 compatible)"""
        try:
            # Open GPIO chip
            self.gpio_handle = lgpio.gpiochip_open(0)
            logger.info("lgpio chip opened successfully")
            
            # Configure trigger pin as output
            lgpio.gpio_claim_output(self.gpio_handle, self.trigger_pin, lgpio.SET_PULL_NONE)
            logger.info(f"Trigger pin GPIO{self.trigger_pin} configured as output")
            
            # Configure echo pin as input  
            lgpio.gpio_claim_input(self.gpio_handle, self.echo_pin, lgpio.SET_PULL_DOWN)
            logger.info(f"Echo pin GPIO{self.echo_pin} configured as input")
            
            # Ensure trigger starts low
            lgpio.gpio_write(self.gpio_handle, self.trigger_pin, 0)
            time.sleep(0.1)  # Let sensor settle
            logger.info("Trigger pin set to LOW, sensor settling")
            
            # Test GPIO functionality with a quick pulse
            lgpio.gpio_write(self.gpio_handle, self.trigger_pin, 1)
            time.sleep(0.00001)  # 10 microseconds
            lgpio.gpio_write(self.gpio_handle, self.trigger_pin, 0)
            logger.info("GPIO test pulse successful")
            
            self.initialized = True
            logger.info(f"Ultrasonic sensor initialized successfully using lgpio")
            return True
            
        except Exception as e:
            logger.error(f"lgpio initialization failed: {e}")
            if self.gpio_handle:
                try:
                    lgpio.gpiochip_close(self.gpio_handle)
                except:
                    pass
            return False
    
    def _initialize_rpi_gpio(self) -> bool:
        """Initialize using RPi.GPIO library (legacy compatibility)"""
        try:
            # Check if we're running on a Raspberry Pi
            try:
                with open('/proc/cpuinfo', 'r') as f:
                    cpuinfo = f.read()
                if 'Raspberry Pi' not in cpuinfo:
                    logger.warning("Not running on Raspberry Pi - GPIO may not work correctly")
            except Exception:
                logger.warning("Could not determine hardware platform")
            
            # Try to detect board revision for better compatibility
            try:
                import RPi.GPIO as GPIO
                # Force GPIO mode detection
                GPIO.setmode(GPIO.BCM)
                logger.info("GPIO mode set to BCM successfully")
            except Exception as e:
                logger.error(f"Failed to set GPIO mode: {e}")
                # Try alternative approach
                try:
                    import os
                    if os.path.exists('/sys/firmware/devicetree/base/model'):
                        with open('/sys/firmware/devicetree/base/model', 'r') as f:
                            model = f.read().strip('\x00')
                        logger.info(f"Detected hardware: {model}")
                    
                    # Try setting mode again
                    GPIO.setmode(GPIO.BCM)
                    logger.info("GPIO mode set successfully on second attempt")
                except Exception as e2:
                    logger.error(f"GPIO initialization failed completely: {e2}")
                    return False
            
            # Disable GPIO warnings
            GPIO.setwarnings(False)
            
            # Setup GPIO pins with error handling
            try:
                GPIO.setup(self.trigger_pin, GPIO.OUT)
                logger.info(f"Trigger pin GPIO{self.trigger_pin} configured as output")
            except Exception as e:
                logger.error(f"Failed to setup trigger pin GPIO{self.trigger_pin}: {e}")
                return False
            
            try:
                GPIO.setup(self.echo_pin, GPIO.IN)
                logger.info(f"Echo pin GPIO{self.echo_pin} configured as input")
            except Exception as e:
                logger.error(f"Failed to setup echo pin GPIO{self.echo_pin}: {e}")
                return False
            
            # Ensure trigger starts low
            try:
                GPIO.output(self.trigger_pin, GPIO.LOW)
                time.sleep(0.1)  # Let sensor settle
                logger.info("Trigger pin set to LOW, sensor settling")
            except Exception as e:
                logger.error(f"Failed to set trigger pin LOW: {e}")
                return False
            
            # Test GPIO functionality with a quick pulse
            try:
                GPIO.output(self.trigger_pin, GPIO.HIGH)
                time.sleep(0.00001)  # 10 microseconds
                GPIO.output(self.trigger_pin, GPIO.LOW)
                logger.info("GPIO test pulse successful")
            except Exception as e:
                logger.error(f"GPIO test pulse failed: {e}")
                return False
            
            self.initialized = True
            logger.info(f"Ultrasonic sensor initialized successfully using RPi.GPIO")
            return True
            
        except Exception as e:
            logger.error(f"RPi.GPIO initialization failed: {e}")
            return False
    
    def cleanup(self) -> None:
        """
        Clean up GPIO resources
        """
        try:
            if self.initialized:
                if GPIO_LIB == "lgpio" and self.gpio_handle:
                    lgpio.gpiochip_close(self.gpio_handle)
                    logger.info("lgpio resources cleaned up")
                elif GPIO_LIB == "RPi.GPIO":
                    import RPi.GPIO as GPIO
                    GPIO.cleanup([self.trigger_pin, self.echo_pin])
                    logger.info("RPi.GPIO resources cleaned up")
                    
                self.initialized = False
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def measure_distance(self) -> Optional[float]:
        """
        Measure distance using ultrasonic sensor
        
        Returns:
            float: Distance in cm, or None if measurement failed
        """
        if not self.initialized:
            logger.error("Ultrasonic sensor not initialized")
            return None
        
        if GPIO_LIB == "lgpio":
            return self._measure_distance_lgpio()
        elif GPIO_LIB == "RPi.GPIO":
            return self._measure_distance_rpi_gpio()
        else:
            logger.error("No valid GPIO library available")
            return None
    
    def _measure_distance_lgpio(self) -> Optional[float]:
        """Measure distance using lgpio library"""
        try:
            # Ensure trigger is low
            lgpio.gpio_write(self.gpio_handle, self.trigger_pin, 0)
            time.sleep(0.00002)  # 20 microseconds
            
            # Send trigger pulse
            lgpio.gpio_write(self.gpio_handle, self.trigger_pin, 1)
            time.sleep(0.00001)  # 10 microseconds
            lgpio.gpio_write(self.gpio_handle, self.trigger_pin, 0)
            
            # Wait for echo to start
            pulse_start = None
            timeout = time.time() + 0.1  # 100ms timeout
            while lgpio.gpio_read(self.gpio_handle, self.echo_pin) == 0:
                if time.time() > timeout:
                    logger.warning("Timeout waiting for echo start")
                    return None
            pulse_start = time.time()
            
            # Wait for echo to end
            pulse_end = None
            timeout = time.time() + 0.1  # 100ms timeout
            while lgpio.gpio_read(self.gpio_handle, self.echo_pin) == 1:
                if time.time() > timeout:
                    logger.warning("Timeout waiting for echo end")
                    return None
            pulse_end = time.time()
            
            # Check if we got valid timing
            if pulse_start is None or pulse_end is None:
                logger.warning("Failed to get valid pulse timing")
                return None
            
            # Calculate distance
            pulse_duration = pulse_end - pulse_start
            distance = (pulse_duration * 34300) / 2  # Speed of sound = 343 m/s
            
            # Validate reading - Extended range for real sensor testing
            if 1 <= distance <= 500:  # HC-SR04 practical range extended for testing
                return round(distance, 2)
            else:
                logger.debug(f"Distance reading out of range: {distance} cm (valid range: 1-500cm)")
                return None
                
        except Exception as e:
            logger.error(f"Distance measurement failed with lgpio: {e}")
            return None
    
    def _measure_distance_rpi_gpio(self) -> Optional[float]:
        """Measure distance using RPi.GPIO library"""
        try:
            import RPi.GPIO as GPIO
            
            # Ensure trigger is low
            GPIO.output(self.trigger_pin, GPIO.LOW)
            time.sleep(0.00002)  # 20 microseconds
            
            # Send trigger pulse
            GPIO.output(self.trigger_pin, GPIO.HIGH)
            time.sleep(0.00001)  # 10 microseconds
            GPIO.output(self.trigger_pin, GPIO.LOW)
            
            # Wait for echo to start
            pulse_start = None
            timeout = time.time() + 0.1  # 100ms timeout
            while GPIO.input(self.echo_pin) == 0:
                if time.time() > timeout:
                    logger.warning("Timeout waiting for echo start")
                    return None
            pulse_start = time.time()
            
            # Wait for echo to end
            pulse_end = None
            timeout = time.time() + 0.1  # 100ms timeout
            while GPIO.input(self.echo_pin) == 1:
                if time.time() > timeout:
                    logger.warning("Timeout waiting for echo end")
                    return None
            pulse_end = time.time()
            
            # Check if we got valid timing
            if pulse_start is None or pulse_end is None:
                logger.warning("Failed to get valid pulse timing")
                return None
            
            # Calculate distance
            pulse_duration = pulse_end - pulse_start
            distance = (pulse_duration * 34300) / 2  # Speed of sound = 343 m/s
            
            # Validate reading - Extended range for real sensor testing
            if 1 <= distance <= 500:  # HC-SR04 practical range extended for testing
                return round(distance, 2)
            else:
                logger.debug(f"Distance reading out of range: {distance} cm (valid range: 1-500cm)")
                return None
                
        except Exception as e:
            logger.error(f"Distance measurement failed with RPi.GPIO: {e}")
            return None
    
    def get_distance_cm(self) -> Optional[float]:
        """
        Get single distance measurement in centimeters
        
        Returns:
            float: Distance in centimeters, or None if measurement failed
        """
        if not self.initialized:
            logger.error("Ultrasonic sensor not initialized")
            return None
        
        try:
            distance = self.measure_distance()
            
            if distance is None:
                return None
            
            # Add to measurement history for statistics
            self.measurement_history.append(distance)
            if len(self.measurement_history) > self.history_size:
                self.measurement_history.pop(0)
            
            return distance
            
        except Exception as e:
            logger.error(f"Error measuring distance: {e}")
            return None
    
    def get_distance_inches(self) -> Optional[float]:
        """
        Get single distance measurement in inches
        
        Returns:
            float: Distance in inches, or None if measurement failed
        """
        distance_cm = self.get_distance_cm()
        if distance_cm is not None:
            return round(distance_cm / 2.54, 1)
        return None
    
    async def get_distance_async(self, unit: str = "cm") -> Optional[float]:
        """
        Get distance measurement asynchronously
        
        Args:
            unit: Unit for measurement ("cm" or "inches")
            
        Returns:
            float: Distance in specified unit, or None if measurement failed
        """
        # Run measurement in thread to avoid blocking async loop
        loop = asyncio.get_event_loop()
        
        if unit.lower() in ["cm", "centimeters"]:
            distance = await loop.run_in_executor(None, self.get_distance_cm)
        elif unit.lower() in ["in", "inches"]:
            distance = await loop.run_in_executor(None, self.get_distance_inches)
        else:
            logger.error(f"Invalid unit: {unit}. Use 'cm' or 'inches'")
            return None
        
        return distance
    
    def get_multiple_readings(self, num_readings: int = 5, delay: float = 0.1) -> List[float]:
        """
        Take multiple distance readings for improved accuracy
        
        Args:
            num_readings: Number of readings to take (default: 5)
            delay: Delay between readings in seconds (default: 0.1)
            
        Returns:
            List of valid distance measurements in cm
        """
        readings = []
        
        for i in range(num_readings):
            distance = self.get_distance_cm()
            if distance is not None:
                readings.append(distance)
            
            if i < num_readings - 1:  # Don't delay after last reading
                time.sleep(delay)
        
        return readings
    
    async def get_multiple_readings_async(self, num_readings: int = 5, delay: float = 0.1) -> List[float]:
        """
        Take multiple distance readings asynchronously
        
        Args:
            num_readings: Number of readings to take (default: 5)
            delay: Delay between readings in seconds (default: 0.1)
            
        Returns:
            List of valid distance measurements in cm
        """
        readings = []
        
        for i in range(num_readings):
            distance = await self.get_distance_async("cm")
            if distance is not None:
                readings.append(distance)
            
            if i < num_readings - 1:  # Don't delay after last reading
                await asyncio.sleep(delay)
        
        return readings
    
    def get_filtered_distance(self, num_readings: int = 5, filter_method: str = "median") -> Optional[float]:
        """
        Get filtered distance measurement using multiple readings
        
        Args:
            num_readings: Number of readings to take (default: 5)
            filter_method: Filtering method ("median", "mean", "mode")
            
        Returns:
            float: Filtered distance in cm, or None if no valid readings
        """
        readings = self.get_multiple_readings(num_readings)
        
        if not readings:
            logger.warning("No valid distance readings obtained")
            return None
        
        try:
            if filter_method.lower() == "median":
                return round(statistics.median(readings), 1)
            elif filter_method.lower() == "mean":
                return round(statistics.mean(readings), 1)
            elif filter_method.lower() == "mode":
                # For mode, round readings to nearest cm first
                rounded_readings = [round(r) for r in readings]
                return float(statistics.mode(rounded_readings))
            else:
                logger.error(f"Invalid filter method: {filter_method}")
                return round(statistics.median(readings), 1)  # Default to median
                
        except Exception as e:
            logger.error(f"Error filtering readings: {e}")
            return readings[0] if readings else None
    
    async def get_filtered_distance_async(self, num_readings: int = 5, filter_method: str = "median") -> Optional[float]:
        """
        Get filtered distance measurement asynchronously
        
        Args:
            num_readings: Number of readings to take (default: 5)
            filter_method: Filtering method ("median", "mean", "mode")
            
        Returns:
            float: Filtered distance in cm, or None if no valid readings
        """
        readings = await self.get_multiple_readings_async(num_readings)
        
        if not readings:
            logger.warning("No valid distance readings obtained")
            return None
        
        try:
            if filter_method.lower() == "median":
                return round(statistics.median(readings), 1)
            elif filter_method.lower() == "mean":
                return round(statistics.mean(readings), 1)
            elif filter_method.lower() == "mode":
                # For mode, round readings to nearest cm first
                rounded_readings = [round(r) for r in readings]
                return float(statistics.mode(rounded_readings))
            else:
                logger.error(f"Invalid filter method: {filter_method}")
                return round(statistics.median(readings), 1)  # Default to median
                
        except Exception as e:
            logger.error(f"Error filtering readings: {e}")
            return readings[0] if readings else None
    
    def is_obstacle_detected(self, threshold_cm: float = 30.0, num_readings: int = 3) -> bool:
        """
        Check if obstacle is detected within threshold distance
        
        Args:
            threshold_cm: Distance threshold in cm (default: 30.0)
            num_readings: Number of readings to confirm detection (default: 3)
            
        Returns:
            bool: True if obstacle detected within threshold
        """
        readings = self.get_multiple_readings(num_readings, delay=0.05)
        
        if not readings:
            logger.warning("No readings available for obstacle detection")
            return False
        
        # Consider obstacle detected if majority of readings are below threshold
        below_threshold = sum(1 for r in readings if r <= threshold_cm)
        return below_threshold >= (num_readings // 2 + 1)
    
    async def is_obstacle_detected_async(self, threshold_cm: float = 30.0, num_readings: int = 3) -> bool:
        """
        Check if obstacle is detected within threshold distance (async)
        
        Args:
            threshold_cm: Distance threshold in cm (default: 30.0)
            num_readings: Number of readings to confirm detection (default: 3)
            
        Returns:
            bool: True if obstacle detected within threshold
        """
        readings = await self.get_multiple_readings_async(num_readings, delay=0.05)
        
        if not readings:
            logger.warning("No readings available for obstacle detection")
            return False
        
        # Consider obstacle detected if majority of readings are below threshold
        below_threshold = sum(1 for r in readings if r <= threshold_cm)
        return below_threshold >= (num_readings // 2 + 1)
    
    def get_sensor_stats(self) -> Dict[str, float]:
        """
        Get statistics from recent measurements
        
        Returns:
            Dict with measurement statistics
        """
        if not self.measurement_history:
            return {"count": 0}
        
        try:
            stats = {
                "count": len(self.measurement_history),
                "latest": self.measurement_history[-1],
                "min": min(self.measurement_history),
                "max": max(self.measurement_history),
                "mean": round(statistics.mean(self.measurement_history), 1),
                "median": round(statistics.median(self.measurement_history), 1)
            }
            
            # Add standard deviation if enough samples
            if len(self.measurement_history) >= 2:
                stats["std_dev"] = round(statistics.stdev(self.measurement_history), 1)
            
            return stats
            
        except Exception as e:
            logger.error(f"Error calculating sensor stats: {e}")
            return {"count": len(self.measurement_history), "error": str(e)}
    
    def __del__(self):
        """Destructor to ensure cleanup"""
        self.cleanup()