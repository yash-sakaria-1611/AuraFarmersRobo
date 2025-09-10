#!/usr/bin/env python3
"""
Ultrasonic Sensor Plugin Module for AiBot
Semantic Kernel plugin for ultrasonic distance sensing and obstacle detection
"""

import logging
import asyncio
from typing import Annotated

from semantic_kernel.functions import kernel_function
from ..hardware.ultrasonic_controller import UltrasonicController

logger = logging.getLogger(__name__)


class UltrasonicSensorPlugin:
    """
    Semantic Kernel plugin for ultrasonic distance sensing and obstacle detection.
    
    This plugin provides distance measurement, obstacle detection, and sensor monitoring
    capabilities using an HC-SR04 ultrasonic sensor.
    """
    
    def __init__(self, ultrasonic_controller: UltrasonicController = None):
        """
        Initialize the ultrasonic sensor plugin.
        
        Args:
            ultrasonic_controller: Ultrasonic controller instance (creates default if None)
        """
        if ultrasonic_controller is None:
            self.ultrasonic_controller = UltrasonicController(trigger_pin=27, echo_pin=17)
            self.ultrasonic_controller.initialize()
        else:
            self.ultrasonic_controller = ultrasonic_controller
        
        logger.info("Ultrasonic sensor plugin initialized")
    
    @kernel_function(
        description="Get current distance measurement from the ultrasonic sensor. Returns the distance to the nearest object in front of the robot. Useful for obstacle detection and navigation.",
        name="get_distance"
    )
    async def get_distance(
        self,
        unit: Annotated[str, "Unit for measurement: 'cm' for centimeters or 'inches' for inches"] = "cm",
        filtered: Annotated[bool, "Whether to use filtered reading (multiple samples for accuracy)"] = True
    ) -> Annotated[str, "Distance measurement result"]:
        """
        Get distance measurement from ultrasonic sensor.
        
        Args:
            unit: Unit for measurement ("cm" or "inches")
            filtered: Whether to use filtered reading for better accuracy
            
        Returns:
            String with distance measurement result
        """
        try:
            if filtered:
                # Use filtered measurement for better accuracy
                distance = await self.ultrasonic_controller.get_filtered_distance_async(
                    num_readings=5, 
                    filter_method="median"
                )
            else:
                # Use single measurement
                distance = await self.ultrasonic_controller.get_distance_async(unit)
            
            if distance is None:
                return "Unable to get distance reading - sensor may be blocked or out of range"
            
            # Convert to inches if requested
            if unit.lower() in ["in", "inches"] and filtered:
                distance = round(distance / 2.54, 1)
                unit_text = "inches"
            elif unit.lower() in ["cm", "centimeters"]:
                unit_text = "cm"
            else:
                unit_text = "cm"
            
            # Provide contextual information
            if distance < 10:
                context = "Very close - immediate obstacle"
            elif distance < 30:
                context = "Close - obstacle detected"
            elif distance < 100:
                context = "Moderate distance - clear path"
            else:
                context = "Far distance - clear path"
            
            logger.info(f"Distance measurement: {distance}{unit_text}")
            return f"Distance: {distance} {unit_text} ({context})"
            
        except Exception as e:
            logger.error(f"Error getting distance: {e}")
            return f"Error measuring distance: {e}"
    
    @kernel_function(
        description="Check if there is an obstacle within a specified distance threshold. Returns yes/no answer for obstacle detection, useful for navigation and safety.",
        name="check_obstacle"
    )
    async def check_obstacle(
        self,
        threshold_cm: Annotated[float, "Distance threshold in centimeters (5.0-200.0)"] = 30.0,
        confidence_readings: Annotated[int, "Number of readings for confirmation (1-10)"] = 3
    ) -> Annotated[str, "Obstacle detection result"]:
        """Check if obstacle is detected within threshold distance."""
        ##TODO: Implement check_obstacle functionality
        pass
    
    @kernel_function(
        description="Get multiple distance readings for detailed analysis. Provides statistical information about distance measurements including minimum, maximum, and average distances.",
        name="scan_distance"
    )
    async def scan_distance(
        self,
        num_readings: Annotated[int, "Number of readings to take (3-20)"] = 10,
        delay_ms: Annotated[int, "Delay between readings in milliseconds (50-500)"] = 100
    ) -> Annotated[str, "Detailed distance scan results"]:
        """Take multiple distance readings for detailed analysis."""
        ##TODO: Implement scan_distance functionality
        pass
    
    @kernel_function(
        description="Get comprehensive sensor status and statistics including recent measurement history and sensor health information.",
        name="get_sensor_status"
    )
    def get_sensor_status(self) -> Annotated[str, "Sensor status and statistics"]:
        """Get comprehensive sensor status and statistics."""
        ##TODO: Implement get_sensor_status functionality
        pass
    
    @kernel_function(
        description="Test the ultrasonic sensor by taking a reading and verifying sensor functionality. Useful for troubleshooting and verification.",
        name="test_sensor"
    )
    async def test_sensor(self) -> Annotated[str, "Sensor test results"]:
        """Test ultrasonic sensor functionality."""
        ##TODO: Implement test_sensor functionality
        pass

    def cleanup(self):
        """Clean up ultrasonic sensor resources."""
        ##TODO: Implement cleanup functionality
        pass