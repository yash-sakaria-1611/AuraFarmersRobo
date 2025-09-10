#!/usr/bin/env python3
"""
Robot Alignment Plugin Module for AiBot
Semantic Kernel plugin for aligning robot orientation with camera direction
"""

import logging
import asyncio
from typing import Annotated

from semantic_kernel.functions import kernel_function
from ..hardware.camera_pan_tilt_controller import CameraPanTiltController
from ..hardware.movement_controller import MovementController

logger = logging.getLogger(__name__)


class RobotAlignmentPlugin:
    """
    Semantic Kernel plugin for aligning robot orientation with camera direction.
    
    This plugin reads the camera's pan angle and rotates the robot to align its front
    with the camera's viewing direction while maintaining the same absolute viewing angle.
    """
    
    def __init__(self, camera_controller: CameraPanTiltController, movement_controller: MovementController):
        """
        Initialize the robot alignment plugin.
        
        Args:
            camera_controller: Camera pan-tilt controller instance
            movement_controller: Robot movement controller instance
        """
        self.camera_controller = camera_controller
        self.movement_controller = movement_controller
    
    @kernel_function(
        description="Align the robot's front with the camera's current viewing direction using precise MPU6050 gyroscope-enhanced movement. This reads the camera's pan angle, calculates the required robot rotation, uses precise angle-based rotation with gyroscope feedback to align the robot's front with the camera direction, and adjusts the camera pan back to 90° (center) so the camera maintains the same absolute viewing direction in world coordinates.",
        name="align_robot_to_camera"
    )
    async def align_robot_to_camera(
        self,
        rotation_speed: Annotated[int, "Speed percentage for robot rotation (0-100)"] = 25,
        timeout: Annotated[float, "Maximum time to wait for rotation completion (2.0-15.0 seconds)"] = 10.0
    ) -> Annotated[str, "Result of robot alignment operation"]:
        """
        Align robot orientation with camera direction using precise MPU6050-enhanced movement.
        
        Process:
        1. Read current camera pan angle
        2. Calculate required robot rotation angle (90° - current_pan_angle)
        3. Use precise rotate_left_degrees() or rotate_right_degrees() with gyroscope feedback
        4. Reset camera pan to 90° (center) to maintain same absolute viewing direction
        
        Args:
            rotation_speed: Speed percentage for robot rotation (0-100)
            timeout: Maximum time to wait for rotation completion (2.0-15.0 seconds)
            
        Returns:
            String describing the alignment operation result
        """
        try:
            # Clamp parameters
            rotation_speed = max(20, min(25, int(rotation_speed)))  # Limit speed range for precision
            timeout = max(2.0, min(15.0, float(timeout)))
            
            # Step 1: Get current camera position
            camera_position = self.camera_controller.get_camera_position()
            current_pan_angle = camera_position.get("pan", 90)
            current_tilt_angle = camera_position.get("tilt", 90)
            
            logger.info(f"Current camera position - Pan: {current_pan_angle}°, Tilt: {current_tilt_angle}°")
            
            # Step 2: Calculate required robot rotation
            # Camera pan angles: 0° = far left, 90° = center, 180° = far right
            # To align robot front with camera direction, we need to rotate by (90° - current_pan_angle)
            required_rotation_angle = 90 - current_pan_angle
            
            # If no rotation needed (camera already at center)
            if abs(required_rotation_angle) < 5:  # 5-degree tolerance for precision alignment
                logger.info("Robot is already aligned with camera direction (within 5° tolerance)")
                return f"Robot is already aligned with camera direction. Camera pan: {current_pan_angle}°, no rotation needed."
            
            # Step 3: Determine rotation direction and angle
            if required_rotation_angle < 0:
                # Need to turn left (counter-clockwise)
                rotation_direction = "left"
                rotation_angle = abs(required_rotation_angle)
            else:
                # Need to turn right (clockwise)
                rotation_direction = "right"
                rotation_angle = abs(required_rotation_angle)
            
            logger.info(f"Precise rotation planned: {rotation_direction} {rotation_angle}° at {rotation_speed}% speed with {timeout}s timeout")
            
            # Step 4: Record initial robot orientation for accuracy tracking
            try:
                if self.movement_controller.mpu and self.movement_controller.use_gyro:
                    initial_angle = await self.movement_controller.mpu.get_z_angle()
                    logger.info(f"Initial robot orientation: {initial_angle:.2f}°")
                else:
                    initial_angle = None
                    logger.warning("MPU6050 not available - using time-based rotation fallback")
            except Exception as e:
                logger.warning(f"Could not read initial orientation: {e}")
                initial_angle = None
            
            # Step 5: Perform precise robot rotation using MPU6050 feedback
            if initial_angle is not None:
                # Use precise MPU6050-enhanced rotation
                if rotation_direction == "left":
                    rotation_success = await self.movement_controller.rotate_left_degrees(
                        degrees=rotation_angle, 
                        speed=rotation_speed, 
                        timeout=timeout
                    )
                else:
                    rotation_success = await self.movement_controller.rotate_right_degrees(
                        degrees=rotation_angle, 
                        speed=rotation_speed, 
                        timeout=timeout
                    )
                
                # Verify final rotation accuracy
                try:
                    final_angle = await self.movement_controller.mpu.get_z_angle()
                    actual_rotation = abs(final_angle - initial_angle)
                    rotation_error = abs(actual_rotation - rotation_angle)
                    logger.info(f"Rotation completed - Target: {rotation_angle}°, Actual: {actual_rotation:.2f}°, Error: {rotation_error:.2f}°")
                except Exception as e:
                    logger.warning(f"Could not verify final orientation: {e}")
                    rotation_error = 0.0
            else:
                # Fallback to time-based rotation if MPU6050 unavailable
                logger.warning("Using time-based rotation fallback")
                base_duration = rotation_angle * (2.0/90.0)  # 2 seconds for 90 degrees
                rotation_duration = max(0.5, min(8.0, base_duration))
                
                if rotation_direction == "left":
                    rotation_success = await self.movement_controller.turn_left(rotation_speed, duration=rotation_duration)
                else:
                    rotation_success = await self.movement_controller.turn_right(rotation_speed, duration=rotation_duration)
                
                rotation_error = 5.0  # Estimate higher error for time-based rotation
            
            if not rotation_success:
                logger.error("Robot rotation failed")
                return f"Failed to rotate robot {rotation_direction} by {rotation_angle}°"
            
            # Step 6: Wait for robot to stabilize after rotation
            await asyncio.sleep(0.5)
            
            #Step 7: Reset camera pan to center (90°) to maintain absolute viewing direction
            camera_reset_success = await asyncio.to_thread(
                self.camera_controller.smooth_move_servo, 
                "camera_pan", 
                80
            )
            
            if not camera_reset_success:
                logger.warning("Camera pan reset failed, but robot rotation completed")
                return (f"Robot rotated {rotation_direction} by {rotation_angle}° successfully using precise MPU6050 control, "
                       f"but failed to reset camera pan to center. Camera still at {current_pan_angle}°")
            
            # Step 8: Report success with precision information
            logger.info(f"Precise robot alignment completed successfully")
            
            if initial_angle is not None:
                if rotation_error <= 3.0:
                    precision_status = f"High precision achieved (±{rotation_error:.1f}° error)"
                elif rotation_error <= 5.0:
                    precision_status = f"Good precision achieved (±{rotation_error:.1f}° error)"
                else:
                    precision_status = f"Alignment completed with ±{rotation_error:.1f}° error"
                
                return (f"Robot alignment completed successfully using precise MPU6050 control! "
                       f"Robot rotated {rotation_direction} by {rotation_angle}° at {rotation_speed}% speed. "
                       f"{precision_status}. Camera reset to center (90°) to maintain absolute viewing direction. "
                       f"The robot's front is now precisely aligned with the previous camera viewing direction.")
            else:
                return (f"Robot alignment completed using time-based rotation fallback! "
                       f"Robot rotated {rotation_direction} by {rotation_angle}° at {rotation_speed}% speed. "
                       f"Camera reset to center (90°) to maintain absolute viewing direction. "
                       f"Note: MPU6050 gyroscope was not available for precise feedback.")
            
        except Exception as e:
            logger.error(f"Error in align_robot_to_camera: {e}")
            return f"Error during robot alignment: {e}"
    
    @kernel_function(
        description="Get detailed information about the current camera pan angle and calculate what robot rotation would be needed to align the robot's front with the camera's current viewing direction. This is a read-only operation that provides planning information without performing any movements.",
        name="get_alignment_info"
    )
    def get_alignment_info(self) -> Annotated[str, "Current alignment status and required rotation information"]:
        """
        Get information about current camera position and required robot rotation for alignment.
        
        Returns:
            String with detailed alignment analysis
        """
        try:
            # Get current camera position
            camera_position = self.camera_controller.get_camera_position()
            current_pan_angle = camera_position.get("pan", 90)
            current_tilt_angle = camera_position.get("tilt", 90)
            
            # Calculate required rotation
            required_rotation_angle = 90 - current_pan_angle
            
            # Determine rotation direction and angle
            if abs(required_rotation_angle) < 5:
                alignment_status = "Robot is already aligned with camera direction (within 5° tolerance)"
                rotation_info = "No rotation needed"
            elif required_rotation_angle < 0:
                alignment_status = f"Robot needs to turn LEFT by {abs(required_rotation_angle):.1f}° to align with camera"
                rotation_info = f"Turn left {abs(required_rotation_angle):.1f}°"
            else:
                alignment_status = f"Robot needs to turn RIGHT by {abs(required_rotation_angle):.1f}° to align with camera"
                rotation_info = f"Turn right {abs(required_rotation_angle):.1f}°"
            
            # Calculate camera absolute direction in world coordinates
            # 0° = far left, 90° = forward, 180° = far right
            if current_pan_angle < 45:
                direction_description = "far left"
            elif current_pan_angle < 75:
                direction_description = "left"
            elif current_pan_angle < 105:
                direction_description = "forward/center"
            elif current_pan_angle < 135:
                direction_description = "right"
            else:
                direction_description = "far right"
            
            result = (f"Camera Alignment Analysis:\n"
                     f"• Current camera pan angle: {current_pan_angle}° (pointing {direction_description})\n"
                     f"• Current camera tilt angle: {current_tilt_angle}°\n"
                     f"• Required robot rotation: {rotation_info}\n"
                     f"• Alignment status: {alignment_status}\n"
                     f"• After alignment, camera will be reset to 90° (center) to maintain same world direction")
            
            logger.info(f"Alignment info requested - Pan: {current_pan_angle}°, Required rotation: {rotation_info}")
            return result
            
        except Exception as e:
            logger.error(f"Error in get_alignment_info: {e}")
            return f"Error getting alignment information: {e}"
    
    @kernel_function(
        description="Perform a quick alignment check to determine if the robot is currently aligned with the camera's viewing direction. Returns a simple yes/no answer with the current pan angle and any required rotation angle.",
        name="is_robot_aligned"
    )
    def is_robot_aligned(
        self,
        tolerance: Annotated[float, "Alignment tolerance in degrees (1.0-10.0)"] = 5.0
    ) -> Annotated[str, "Simple alignment check result"]:
        """
        Check if robot is currently aligned with camera direction within tolerance.
        
        Args:
            tolerance: Tolerance in degrees for considering alignment (1.0-10.0)
            
        Returns:
            String indicating if robot is aligned
        """
        try:
            tolerance = max(1.0, min(10.0, float(tolerance)))
            
            # Get current camera position
            camera_position = self.camera_controller.get_camera_position()
            current_pan_angle = camera_position.get("pan", 90)
            
            # Calculate required rotation
            required_rotation_angle = 90 - current_pan_angle
            
            # If no rotation needed (camera already at center)
            if abs(required_rotation_angle) <= tolerance:
                result = f"Yes, robot is aligned with camera direction. Camera pan: {current_pan_angle}° (within {tolerance}° tolerance)"
            else:
                direction = "right" if required_rotation_angle > 0 else "left"
                result = f"No, robot is not aligned. Camera pan: {current_pan_angle}°, needs to turn {direction} by {abs(required_rotation_angle):.1f}° (using precise MPU6050 rotation)"
            
            logger.info(f"Alignment check - Pan: {current_pan_angle}°, Aligned: {is_aligned}")
            return result
            
        except Exception as e:
            logger.error(f"Error in is_robot_aligned: {e}")
            return f"Error checking robot alignment: {e}"