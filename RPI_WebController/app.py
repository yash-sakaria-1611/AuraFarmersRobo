#!/usr/bin/env python3
"""
RPI Bot Web Controller
A Flask web application for controlling a 4-wheel RPI bot with camera and arm servos.
Includes live camera streaming for Raspberry Pi 5.
"""

from flask import Flask, render_template, request, jsonify, Response
import json
import logging
import argparse
from typing import Dict, Any
import cv2
import numpy as np
import threading
import time
import io
import sys
import time
import subprocess

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Application modes
CAMERA_MODE_LIVE = "live"
CAMERA_MODE_MINIMAL = "minimal"
camera_mode = CAMERA_MODE_LIVE  # Default to live mode

import sys
import time
import subprocess
# Add system packages path for picamera2 and OpenCV access
sys.path.insert(0, '/usr/lib/python3/dist-packages')
sys.path.insert(0, '/usr/lib/python3.11/dist-packages')
from robot_controller import RobotController

# Import arm and gripper controller
ARM_GRIPPER_AVAILABLE = False
try:
    from arm_gripper_controller import ArmGripperController
    ARM_GRIPPER_AVAILABLE = True
    logger.info("ArmGripperController available")
except ImportError:
    logger.warning("ArmGripperController not available, using basic servo control")

# Try to import picamera2 for RPi 5
try:
    from picamera2 import Picamera2
    PICAMERA2_AVAILABLE = True
    logger.info("picamera2 available for RPi 5")
except ImportError:
    PICAMERA2_AVAILABLE = False
    logger.warning("picamera2 not available, using cv2 fallback")

# Motor and servo configuration (should match your hardware)
motors = {
    "front_right": {"channel": 4, "in1": 5, "in2": 6},
    "front_left": {"channel": 15, "in1": 13, "in2": 14},
    "rear_right": {"channel": 9, "in1": 8, "in2": 7},
    "rear_left": {"channel": 10, "in1": 11, "in2": 12},
}
servos = {
    "camera_tilt": 15,
    "camera_pan": 14,
    "arm": 12,
    "gripper": 13,
}

# Advanced arm and gripper configuration
arm_gripper_config = {
    "servo_config": {
        "arm_vertical": 12,  # Channel for arm servo
        "gripper": 13,       # Channel for gripper servo
    },
    "servo_min_pulse": 500,     # Minimum pulse width in microseconds
    "servo_max_pulse": 2500,    # Maximum pulse width in microseconds
    "servo_min_angle": 0,       # Minimum angle in degrees
    "servo_max_angle": 180,     # Maximum angle in degrees
    "servo_movement_limits": {
        "arm_vertical": {"min": 0, "max": 120},  # Safe movement limits for arm
        "gripper": {"min": 0, "max": 90},        # Safe movement limits for gripper
    },
    "pca9685_address": 0x40,    # I2C address for PCA9685
    "pca9685_frequency": 50,    # PWM frequency for servos
}

class CameraStreamer:
    """Handles camera streaming for live video feed"""
    def __init__(self, enable_camera=True):
        self.camera = None
        self.camera_type = None
        self.frame = None
        self.streaming = False
        self.lock = threading.Lock()
        self.frame_count = 0
        self.last_frame_time = time.time()
        self.enabled = enable_camera
        
        if self.enabled:
            self.initialize_camera()
        else:
            logger.info("📷 Camera streaming disabled - running in minimal mode")
    
    def set_camera_enabled(self, enabled: bool):
        """Enable or disable camera streaming"""
        if enabled and not self.enabled:
            logger.info("📷 Enabling camera streaming...")
            self.enabled = True
            self.initialize_camera()
        elif not enabled and self.enabled:
            logger.info("📷 Disabling camera streaming...")
            self.enabled = False
            self._close_camera()
    
    def _close_camera(self):
        """Close the camera properly"""
        try:
            if self.camera:
                if hasattr(self.camera, 'stop'):
                    self.camera.stop()
                if hasattr(self.camera, 'close'):
                    self.camera.close()
                if hasattr(self.camera, 'release'):
                    self.camera.release()
                logger.info("Camera closed successfully")
        except Exception as e:
            logger.warning(f"Error closing camera: {e}")
        finally:
            self.camera = None
            self.camera_type = None
    
    def initialize_camera(self):
        """Initialize camera for streaming with multiple fallback strategies"""
        if not self.enabled:
            logger.info("📷 Camera initialization skipped - streaming disabled")
            return
            
        logger.info("🎥 Initializing camera for streaming...")
        
        # Close any existing camera first
        if hasattr(self, 'camera') and self.camera is not None:
            try:
                if hasattr(self.camera, 'stop'):
                    self.camera.stop()
                if hasattr(self.camera, 'close'):
                    self.camera.close()
            except:
                pass
            self.camera = None
        
        try:
            # Strategy 1: Try Picamera2 first (best for RPi Camera Module)
            if PICAMERA2_AVAILABLE:
                if self._initialize_picamera2():
                    return
            
            # Strategy 2: Try OpenCV with different backends
            if self._initialize_cv2_camera():
                return
                
            # Strategy 3: Try libcamera through subprocess
            if self._test_libcamera():
                self.camera_type = "libcamera"
                logger.info("✓ Libcamera available as fallback")
                return
                
        except Exception as e:
            logger.error(f"❌ Camera initialization failed: {e}")
            
        # No camera available
        self.camera = None
        self.camera_type = None
        logger.warning("⚠️ No camera available - will show placeholder")
    
    def _initialize_picamera2(self):
        """Initialize Picamera2 for RPi 5 with simple approach"""
        try:
            logger.info("📹 Trying Picamera2...")
            picam2 = Picamera2()
            
            # Check available cameras
            camera_info = picam2.global_camera_info()
            if not camera_info:
                logger.warning("No cameras detected by picamera2")
                picam2.close()
                return False
                
            logger.info(f"📷 Available cameras: {camera_info}")
            
            # Use simple configuration
            config = picam2.create_video_configuration(
                main={"size": (640, 480), "format": "RGB888"}
            )
            picam2.configure(config)
            picam2.start()
            
            # Wait for camera to stabilize
            time.sleep(2)
            
            # Test capture
            test_frame = picam2.capture_array()
            
            if test_frame is not None and test_frame.size > 0:
                self.camera = picam2
                self.camera_type = "picamera2"
                logger.info("✅ Picamera2 initialized successfully")
                logger.info(f"📐 Frame size: {test_frame.shape}")
                return True
            else:
                logger.error("❌ Test frame capture failed")
                picam2.stop()
                picam2.close()
                return False
                
        except Exception as e:
            logger.error(f"❌ Picamera2 initialization failed: {e}")
            try:
                if 'picam2' in locals():
                    picam2.stop()
                    picam2.close()
            except:
                pass
            return False
    
    def _initialize_cv2_camera(self):
        """Initialize OpenCV camera with multiple backends"""
        backends_to_try = [
            (cv2.CAP_V4L2, "V4L2"),
            (cv2.CAP_GSTREAMER, "GStreamer"),
            (cv2.CAP_ANY, "Any"),
        ]
        
        for backend, name in backends_to_try:
            try:
                logger.info(f"🔄 Trying OpenCV with {name} backend...")
                camera = cv2.VideoCapture(0, backend)
                
                if not camera.isOpened():
                    camera.release()
                    continue
                
                # Set properties
                camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
                camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
                camera.set(cv2.CAP_PROP_FPS, 30)
                camera.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer for lower latency
                
                # Test capture multiple times
                for attempt in range(3):
                    ret, test_frame = camera.read()
                    if ret and test_frame is not None:
                        self.camera = camera
                        self.camera_type = f"cv2_{name.lower()}"
                        logger.info(f"✅ OpenCV camera initialized with {name} backend")
                        logger.info(f"📐 Frame size: {test_frame.shape}")
                        return True
                    time.sleep(0.5)
                
                camera.release()
                
            except Exception as e:
                logger.warning(f"OpenCV {name} backend failed: {e}")
                
        return False
    
    def _test_libcamera(self):
        """Test if libcamera commands are available"""
        try:
            import subprocess
            result = subprocess.run(['libcamera-hello', '--list-cameras'], 
                                  capture_output=True, text=True, timeout=5)
            return result.returncode == 0
        except:
            return False
    
    def get_frame(self):
        """Capture frame from camera with error handling"""
        if not self.enabled:
            return self._generate_placeholder_frame("Camera Streaming Disabled")
            
        current_time = time.time()
        
        # Rate limiting
        if current_time - self.last_frame_time < 0.033:  # ~30 FPS max
            return None
            
        self.last_frame_time = current_time
        
        if self.camera is None:
            return self._generate_placeholder_frame("Camera Not Available")
        
        try:
            if self.camera_type == "picamera2":
                frame = self.camera.capture_array()
                # Convert RGB to BGR for OpenCV
                if frame is not None and len(frame.shape) == 3:
                    frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                    self.frame_count += 1
                    return frame
                    
            elif self.camera_type.startswith("cv2_"):
                ret, frame = self.camera.read()
                if ret and frame is not None:
                    self.frame_count += 1
                    return frame
                else:
                    logger.warning("OpenCV read failed, trying to reinitialize...")
                    self._reinitialize_camera()
                    
            elif self.camera_type == "libcamera":
                return self._capture_with_libcamera()
                
        except Exception as e:
            logger.error(f"Frame capture error: {e}")
            self._reinitialize_camera()
            
        return self._generate_placeholder_frame("Camera Error")
    
    def _generate_placeholder_frame(self, message="No Camera"):
        """Generate a placeholder frame when camera is not available"""
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        frame[:] = (30, 30, 30)  # Dark background
        
        # Add status message
        cv2.putText(frame, message, (200, 200), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        cv2.putText(frame, f"Frame Count: {self.frame_count}", (200, 250), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (100, 255, 100), 2)
        cv2.putText(frame, "Robot Control Active", (160, 300), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.8, (79, 195, 247), 2)
        
        return frame
    
    def _capture_with_libcamera(self):
        """Capture frame using libcamera command"""
        try:
            import subprocess
            result = subprocess.run([
                'libcamera-still', '--output', '-', '--width', '640', 
                '--height', '480', '--quality', '80', '--timeout', '100'
            ], capture_output=True, timeout=2)
            
            if result.returncode == 0 and result.stdout:
                # Decode JPEG data
                import numpy as np
                nparr = np.frombuffer(result.stdout, np.uint8)
                frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                if frame is not None:
                    self.frame_count += 1
                    return frame
        except:
            pass
        return None
    
    def _reinitialize_camera(self):
        """Try to reinitialize camera if it fails"""
        # Prevent multiple reinitializations
        if hasattr(self, '_reinitializing') and self._reinitializing:
            return
            
        self._reinitializing = True
        logger.warning("🔄 Attempting camera reinitialization...")
        
        try:
            if self.camera:
                if hasattr(self.camera, 'stop'):
                    self.camera.stop()
                if hasattr(self.camera, 'close'):
                    self.camera.close()
                if hasattr(self.camera, 'release'):
                    self.camera.release()
        except:
            pass
            
        self.camera = None
        self.camera_type = None
        
        # Try to reinitialize after a delay
        def delayed_init():
            time.sleep(3)  # Wait a bit longer
            self.initialize_camera()
            self._reinitializing = False
            
        threading.Timer(3.0, delayed_init).start()
    
    def generate_frames(self):
        """Generate frames for streaming with robust error handling"""
        if not self.enabled:
            # Generate a single placeholder frame for minimal mode
            logger.info("🎬 Camera streaming disabled - generating placeholder frames...")
            while True:
                placeholder_frame = self._generate_placeholder_frame("Camera Streaming Disabled")
                encode_params = [cv2.IMWRITE_JPEG_QUALITY, 50]  # Lower quality for minimal mode
                ret, buffer = cv2.imencode('.jpg', placeholder_frame, encode_params)
                
                if ret:
                    frame_bytes = buffer.tobytes()
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                
                time.sleep(1)  # Much slower refresh rate for placeholder
        else:
            logger.info("🎬 Starting frame generation...")
        
        while True:
            try:
                frame = self.get_frame()
                if frame is not None:
                    # Encode frame as JPEG
                    encode_params = [cv2.IMWRITE_JPEG_QUALITY, 75]
                    ret, buffer = cv2.imencode('.jpg', frame, encode_params)
                    
                    if ret:
                        frame_bytes = buffer.tobytes()
                        yield (b'--frame\r\n'
                               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                    else:
                        logger.warning("Frame encoding failed")
                        
                time.sleep(0.033)  # ~30 FPS
                
            except Exception as e:
                logger.error(f"Frame generation error: {e}")
                # Send error frame
                error_frame = self._generate_placeholder_frame(f"Stream Error: {str(e)[:30]}")
                ret, buffer = cv2.imencode('.jpg', error_frame)
                if ret:
                    frame_bytes = buffer.tobytes()
                    yield (b'--frame\r\n'
                           b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                time.sleep(1)  # Slower rate during errors

# Initialize camera streamer based on mode
camera_streamer = None

def initialize_camera_streamer():
    """Initialize camera streamer based on current mode"""
    global camera_streamer
    enable_camera = (camera_mode == CAMERA_MODE_LIVE)
    camera_streamer = CameraStreamer(enable_camera=enable_camera)

def initialize_bot_controller():
    """Initialize bot controller"""
    global bot
    bot = BotController()

class BotController:
    """Controller class for robot with camera and movement."""
    def __init__(self):
        self.robot = RobotController(motors, servos, i2c_address=0x40)
        
        # Initialize advanced arm and gripper controller if available
        self.arm_gripper_controller = None
        if ARM_GRIPPER_AVAILABLE:
            try:
                self.arm_gripper_controller = ArmGripperController(**arm_gripper_config)
                logger.info("✅ Advanced arm and gripper controller initialized")
            except Exception as e:
                logger.error(f"❌ Failed to initialize arm gripper controller: {e}")
                # Don't modify global variable, just log the error
        
        self.bot_status = {
            "wheels": {"direction": "stopped", "speed": 0},
            "camera_tilt": 90,
            "camera_pan": 90,
            "arm": 90,
            "gripper": 0,
            "connected": True,
            "arm_gripper_advanced": ARM_GRIPPER_AVAILABLE
        }
        
        # Anti-glitch measures for servos (for camera servos only now)
        self.last_servo_commands = {}
        self.last_command_time = {}
        self.min_command_interval = 0.1  # Minimum 100ms between commands
        self.servo_deadband = 2  # Ignore changes smaller than 2 degrees

    def move_wheels(self, direction: str, speed: int = 50):
        valid_directions = [
            "forward", "backward", "strafe_left", "strafe_right",
            "forward_left", "forward_right", "backward_left", "backward_right", 
            "turn_left", "turn_right", "stop"
        ]
        if direction not in valid_directions:
            return {"success": False, "error": "Invalid direction"}
        logger.info(f"Moving wheels: {direction} at speed {speed}")
        
        # Execute actual motor commands
        try:
            if direction == "stop":
                self.robot.stop_movement()
            elif direction == "forward":
                self.robot.move_forward(speed)
            elif direction == "backward":
                self.robot.move_backward(speed)
            elif direction == "strafe_left":
                self.robot.strafe_left(speed)
            elif direction == "strafe_right":
                self.robot.strafe_right(speed)
            elif direction == "forward_left":
                self.robot.move_diagonal_forward_left(speed)
            elif direction == "forward_right":
                self.robot.move_diagonal_forward_right(speed)
            elif direction == "backward_left":
                self.robot.move_diagonal_backward_left(speed)
            elif direction == "backward_right":
                self.robot.move_diagonal_backward_right(speed)
            elif direction == "turn_left":
                self.robot.turn_left(speed)
            elif direction == "turn_right":
                self.robot.turn_right(speed)
        except Exception as e:
            logger.error(f"Motor control error: {e}")
            return {"success": False, "error": str(e)}
        
        self.bot_status["wheels"]["direction"] = direction
        self.bot_status["wheels"]["speed"] = speed if direction != "stop" else 0
        return {"success": True, "direction": direction, "speed": speed}

    def _should_send_servo_command(self, servo_name: str, angle: int) -> bool:
        """
        Check if servo command should be sent to prevent glitching
        
        Args:
            servo_name (str): Name of the servo
            angle (int): Target angle
            
        Returns:
            bool: True if command should be sent, False if filtered out
        """
        current_time = time.time()
        
        # Check rate limiting
        if servo_name in self.last_command_time:
            time_since_last = current_time - self.last_command_time[servo_name]
            if time_since_last < self.min_command_interval:
                logger.debug(f"Rate limiting {servo_name}: {time_since_last:.3f}s < {self.min_command_interval}s")
                return False
        
        # Check deadband (ignore small changes)
        if servo_name in self.last_servo_commands:
            angle_diff = abs(angle - self.last_servo_commands[servo_name])
            if angle_diff < self.servo_deadband:
                logger.debug(f"Deadband filtering {servo_name}: {angle_diff}° < {self.servo_deadband}°")
                return False
        
        # Update tracking
        self.last_servo_commands[servo_name] = angle
        self.last_command_time[servo_name] = current_time
        return True

    def control_camera_tilt(self, angle: int):
        angle = max(0, min(180, angle))
        
        # Anti-glitch filtering
        if not self._should_send_servo_command("camera_tilt", angle):
            # Return success but don't send command
            return {"success": True, "angle": self.bot_status["camera_tilt"], "filtered": True}
        
        logger.info(f"Camera tilt: {angle} degrees")
        try:
            self.robot.set_servo_angle("camera_tilt", angle)
        except Exception as e:
            logger.error(f"Camera tilt error: {e}")
            return {"success": False, "error": str(e)}
        self.bot_status["camera_tilt"] = angle
        return {"success": True, "angle": angle}

    def control_camera_pan(self, angle: int):
        angle = max(0, min(180, angle))
        
        # Anti-glitch filtering
        if not self._should_send_servo_command("camera_pan", angle):
            # Return success but don't send command
            return {"success": True, "angle": self.bot_status["camera_pan"], "filtered": True}
        
        logger.info(f"Camera pan: {angle} degrees")
        try:
            self.robot.set_servo_angle("camera_pan", angle)
        except Exception as e:
            logger.error(f"Camera pan error: {e}")
            return {"success": False, "error": str(e)}
        self.bot_status["camera_pan"] = angle
        return {"success": True, "angle": angle}

    def control_arm(self, angle: int):
        angle = max(0, min(180, angle))
        
        # Use advanced arm controller if available
        if self.arm_gripper_controller:
            try:
                logger.info(f"Advanced arm control: {angle} degrees")
                success = self.arm_gripper_controller.set_arm_angle(angle, smooth=True, duration=0.5)
                if success:
                    self.bot_status["arm"] = angle
                    return {"success": True, "angle": angle, "advanced": True}
                else:
                    return {"success": False, "error": "Advanced arm control failed"}
            except Exception as e:
                logger.error(f"Advanced arm control error: {e}")
                # Fall back to basic control
        
        # Fall back to basic servo control with anti-glitch filtering
        if not self._should_send_servo_command("arm", angle):
            return {"success": True, "angle": self.bot_status["arm"], "filtered": True}
        
        logger.info(f"Basic arm position: {angle} degrees")
        try:
            self.robot.set_servo_angle("arm", angle)
        except Exception as e:
            logger.error(f"Basic arm control error: {e}")
            return {"success": False, "error": str(e)}
        self.bot_status["arm"] = angle
        return {"success": True, "angle": angle, "advanced": False}

    def control_gripper(self, angle: int):
        angle = max(0, min(180, angle))
        
        # Use basic servo control directly for immediate response
        # Skip anti-glitch filtering for immediate gripper response
        logger.info(f"Basic gripper position: {angle} degrees")
        try:
            self.robot.set_servo_angle("gripper", angle)
        except Exception as e:
            logger.error(f"Basic gripper control error: {e}")
            return {"success": False, "error": str(e)}
        self.bot_status["gripper"] = angle
        return {"success": True, "angle": angle, "advanced": False}

    def open_gripper(self, smooth: bool = True):
        """Open the gripper to 75 degrees immediately"""
        logger.info("Opening gripper to 75 degrees - forcing basic control")
        # Force basic control - bypass any advanced controller logic
        angle = 75  # Always use 75 degrees for open position
        logger.info(f"Basic gripper position: {angle} degrees")
        try:
            self.robot.set_servo_angle("gripper", angle)
        except Exception as e:
            logger.error(f"Basic gripper control error: {e}")
            return {"success": False, "error": str(e)}
        self.bot_status["gripper"] = angle
        return {"success": True, "angle": angle, "advanced": False}
    
    def close_gripper(self, smooth: bool = True):
        """Close the gripper to 0 degrees immediately"""
        logger.info("Closing gripper to 0 degrees - forcing basic control")
        # Force basic control - bypass any advanced controller logic
        angle = 0  # Always use 0 degrees for closed position
        logger.info(f"Basic gripper position: {angle} degrees")
        try:
            self.robot.set_servo_angle("gripper", angle)
        except Exception as e:
            logger.error(f"Basic gripper control error: {e}")
            return {"success": False, "error": str(e)}
        self.bot_status["gripper"] = angle
        return {"success": True, "angle": angle, "advanced": False}
    
    def move_arm_up(self, smooth: bool = True):
        """Move arm to up position using advanced controller"""
        if self.arm_gripper_controller:
            try:
                logger.info("Moving arm up with advanced controller")
                success = self.arm_gripper_controller.move_arm_up(smooth=smooth, duration=1.5)
                if success:
                    # Update status to reflect up position
                    self.bot_status["arm"] = 140  # Up position
                    return {"success": True, "action": "up", "advanced": True}
                else:
                    return {"success": False, "error": "Failed to move arm up"}
            except Exception as e:
                logger.error(f"Advanced arm up error: {e}")
        
        # Fall back to basic control
        return self.control_arm(140)  # Up position
    
    def move_arm_down(self, smooth: bool = True):
        """Move arm to down position using advanced controller"""
        if self.arm_gripper_controller:
            try:
                logger.info("Moving arm down with advanced controller")
                success = self.arm_gripper_controller.move_arm_down(smooth=smooth, duration=1.5)
                if success:
                    # Update status to reflect down position
                    self.bot_status["arm"] = 40  # Down position
                    return {"success": True, "action": "down", "advanced": True}
                else:
                    return {"success": False, "error": "Failed to move arm down"}
            except Exception as e:
                logger.error(f"Advanced arm down error: {e}")
        
        # Fall back to basic control
        return self.control_arm(40)  # Down position
    
    def grab_sequence(self):
        """Perform a grab sequence using advanced controller"""
        if self.arm_gripper_controller:
            try:
                logger.info("Performing grab sequence with advanced controller")
                success = self.arm_gripper_controller.grab_sequence(approach_height=40, grab_duration=3.0)
                if success:
                    # Update status
                    self.bot_status["arm"] = 140  # Up position after grab
                    self.bot_status["gripper"] = 20  # Closed position
                    return {"success": True, "action": "grab_sequence", "advanced": True}
                else:
                    return {"success": False, "error": "Grab sequence failed"}
            except Exception as e:
                logger.error(f"Grab sequence error: {e}")
                return {"success": False, "error": str(e)}
        
        return {"success": False, "error": "Advanced controller not available"}
    
    def drop_sequence(self):
        """Perform a drop sequence using advanced controller"""
        if self.arm_gripper_controller:
            try:
                logger.info("Performing drop sequence with advanced controller")
                success = self.arm_gripper_controller.drop_sequence(drop_height=50, drop_duration=3.0)
                if success:
                    # Update status
                    self.bot_status["arm"] = 90   # Middle position after drop
                    self.bot_status["gripper"] = 160  # Open position
                    return {"success": True, "action": "drop_sequence", "advanced": True}
                else:
                    return {"success": False, "error": "Drop sequence failed"}
            except Exception as e:
                logger.error(f"Drop sequence error: {e}")
                return {"success": False, "error": str(e)}
        
        return {"success": False, "error": "Advanced controller not available"}
    
    def wave_gesture(self, wave_count: int = 3):
        """Perform a wave gesture using advanced controller"""
        if self.arm_gripper_controller:
            try:
                logger.info(f"Performing wave gesture ({wave_count} waves) with advanced controller")
                success = self.arm_gripper_controller.wave_gesture(wave_count=wave_count, wave_speed=1.0)
                if success:
                    # Update status to middle position after wave
                    self.bot_status["arm"] = 90
                    return {"success": True, "action": "wave_gesture", "wave_count": wave_count, "advanced": True}
                else:
                    return {"success": False, "error": "Wave gesture failed"}
            except Exception as e:
                logger.error(f"Wave gesture error: {e}")
                return {"success": False, "error": str(e)}
        
        return {"success": False, "error": "Advanced controller not available"}

    def stop_all(self):
        logger.info("Emergency stop activated")
        self.move_wheels("stop", 0)
        self.control_camera_tilt(90)
        self.control_camera_pan(90)
        
        # Use advanced controller for arm and gripper if available
        if self.arm_gripper_controller:
            try:
                # Move to safe positions
                self.arm_gripper_controller.move_arm_middle(smooth=False)
                self.arm_gripper_controller.close_gripper(smooth=False)  # Changed to close_gripper
                self.bot_status["arm"] = 90
                self.bot_status["gripper"] = 0  # Changed to 0 (closed position)
            except Exception as e:
                logger.error(f"Advanced controller emergency stop error: {e}")
                # Fall back to basic control
                self.control_arm(90)
                self.control_gripper(0)  # Changed to 0
        else:
            # Use basic control
            self.control_arm(90)
            self.control_gripper(0)  # Changed to 0
        
        return {"success": True, "message": "All systems stopped"}

# Initialize components (will be set up in main)
bot = None
camera_streamer = None

@app.route('/')
def index():
    """Main controller page."""
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    """Get current bot status."""
    status = bot.bot_status.copy()
    
    # Add advanced arm and gripper status if available
    if bot.arm_gripper_controller:
        try:
            advanced_status = bot.arm_gripper_controller.get_status()
            status["arm_gripper_advanced_status"] = advanced_status
        except Exception as e:
            logger.error(f"Failed to get advanced arm gripper status: {e}")
    
    return jsonify(status)

@app.route('/api/wheels/move', methods=['POST'])
def move_wheels():
    """Move wheels in specified direction."""
    data = request.get_json()
    direction = data.get('direction', 'stop')
    speed = data.get('speed', 50)
    
    result = bot.move_wheels(direction, speed)
    return jsonify(result)

@app.route('/api/wheels/stop', methods=['POST'])
def stop_wheels():
    """Stop wheel movement."""
    result = bot.move_wheels("stop", 0)
    return jsonify(result)

@app.route('/api/camera/tilt', methods=['POST'])
def camera_tilt():
    """Control camera tilt."""
    data = request.get_json()
    angle = data.get('angle', 90)
    
    result = bot.control_camera_tilt(angle)
    return jsonify(result)

@app.route('/api/camera/pan', methods=['POST'])
def camera_pan():
    """Control camera pan."""
    data = request.get_json()
    angle = data.get('angle', 90)
    
    result = bot.control_camera_pan(angle)
    return jsonify(result)

@app.route('/api/arm/move', methods=['POST'])
def move_arm():
    """Control arm position."""
    data = request.get_json()
    angle = data.get('angle', 90)
    
    result = bot.control_arm(angle)
    return jsonify(result)

@app.route('/api/gripper/move', methods=['POST'])
def move_gripper():
    """Control gripper position."""
    data = request.get_json()
    angle = data.get('angle', 90)
    
    result = bot.control_gripper(angle)
    return jsonify(result)

@app.route('/api/gripper/open', methods=['POST'])
def open_gripper():
    """Open the gripper."""
    data = request.get_json() or {}
    smooth = data.get('smooth', True)
    
    result = bot.open_gripper(smooth=smooth)
    return jsonify(result)

@app.route('/api/gripper/close', methods=['POST'])
def close_gripper():
    """Close the gripper."""
    data = request.get_json() or {}
    smooth = data.get('smooth', True)
    
    result = bot.close_gripper(smooth=smooth)
    return jsonify(result)

@app.route('/api/arm/up', methods=['POST'])
def move_arm_up():
    """Move arm to up position."""
    data = request.get_json() or {}
    smooth = data.get('smooth', True)
    
    result = bot.move_arm_up(smooth=smooth)
    return jsonify(result)

@app.route('/api/arm/down', methods=['POST'])
def move_arm_down():
    """Move arm to down position."""
    data = request.get_json() or {}
    smooth = data.get('smooth', True)
    
    result = bot.move_arm_down(smooth=smooth)
    return jsonify(result)

@app.route('/api/arm/grab', methods=['POST'])
def grab_sequence():
    """Perform a grab sequence."""
    result = bot.grab_sequence()
    return jsonify(result)

@app.route('/api/arm/drop', methods=['POST'])
def drop_sequence():
    """Perform a drop sequence."""
    result = bot.drop_sequence()
    return jsonify(result)

@app.route('/api/arm/wave', methods=['POST'])
def wave_gesture():
    """Perform a wave gesture."""
    data = request.get_json() or {}
    wave_count = data.get('wave_count', 3)
    
    result = bot.wave_gesture(wave_count=wave_count)
    return jsonify(result)

@app.route('/api/emergency_stop', methods=['POST'])
def emergency_stop():
    """Emergency stop all systems."""
    result = bot.stop_all()
    return jsonify(result)

@app.route('/api/arm_gripper/status')
def arm_gripper_status():
    """Get advanced arm and gripper controller status."""
    status = {
        "advanced_controller_available": ARM_GRIPPER_AVAILABLE,
        "controller_initialized": bot.arm_gripper_controller is not None,
        "configuration": arm_gripper_config if ARM_GRIPPER_AVAILABLE else None
    }
    
    if bot.arm_gripper_controller:
        try:
            detailed_status = bot.arm_gripper_controller.get_status()
            status["detailed_status"] = detailed_status
        except Exception as e:
            status["error"] = str(e)
    
    return jsonify(status)

@app.route('/api/arm_gripper/test', methods=['POST'])
def test_arm_gripper():
    """Test all arm and gripper functions."""
    if not bot.arm_gripper_controller:
        return jsonify({"success": False, "error": "Advanced controller not available"})
    
    test_results = {}
    
    try:
        # Test basic movements
        logger.info("Testing arm and gripper movements...")
        
        # Test arm movements
        test_results["arm_up"] = bot.move_arm_up(smooth=True)
        time.sleep(1)
        test_results["arm_down"] = bot.move_arm_down(smooth=True)
        time.sleep(1)
        
        # Test gripper movements
        test_results["gripper_open"] = bot.open_gripper(smooth=True)
        time.sleep(1)
        test_results["gripper_close"] = bot.close_gripper(smooth=True)
        time.sleep(1)
        
        # Test manual angle control
        test_results["arm_angle_90"] = bot.control_arm(90)
        time.sleep(1)
        test_results["gripper_angle_0"] = bot.control_gripper(0)  # Changed to 0
        
        # Return to safe position
        bot.arm_gripper_controller.initialize_to_safe_position()
        
        return jsonify({
            "success": True,
            "test_results": test_results,
            "message": "Arm and gripper test completed"
        })
        
    except Exception as e:
        logger.error(f"Arm gripper test error: {e}")
        return jsonify({
            "success": False,
            "error": str(e),
            "test_results": test_results
        })

@app.route('/video_feed')
def video_feed():
    """Video streaming route"""
    return Response(camera_streamer.generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/camera/status')
def camera_status():
    """Get detailed camera status"""
    status = {
        "available": camera_streamer.camera is not None if camera_streamer else False,
        "type": camera_streamer.camera_type if camera_streamer else "none",
        "frame_count": camera_streamer.frame_count if camera_streamer else 0,
        "picamera2_available": PICAMERA2_AVAILABLE,
        "mode": camera_mode,
        "enabled": camera_streamer.enabled if camera_streamer else False
    }
    
    # Don't create new camera objects - just return static info
    if PICAMERA2_AVAILABLE:
        status["camera_info"] = "RPi 5 Camera Module Detected"
    else:
        status["camera_info"] = "No camera library available"
    
    return jsonify(status)

@app.route('/api/camera/reinitialize', methods=['POST'])
def reinitialize_camera():
    """Manually reinitialize camera"""
    logger.info("🔄 Manual camera reinitialization requested")
    if camera_streamer:
        camera_streamer._reinitialize_camera()
    return jsonify({"success": True, "message": "Camera reinitialization started"})

@app.route('/api/camera/mode', methods=['GET', 'POST'])
def camera_mode_control():
    """Get or set camera mode"""
    global camera_mode
    
    if request.method == 'GET':
        return jsonify({
            "current_mode": camera_mode,
            "available_modes": [CAMERA_MODE_LIVE, CAMERA_MODE_MINIMAL],
            "descriptions": {
                CAMERA_MODE_LIVE: "Full camera streaming with live video feed",
                CAMERA_MODE_MINIMAL: "Minimal mode without camera streaming for better performance"
            }
        })
    else:
        data = request.get_json()
        new_mode = data.get('mode', camera_mode)
        
        if new_mode not in [CAMERA_MODE_LIVE, CAMERA_MODE_MINIMAL]:
            return jsonify({"success": False, "error": "Invalid mode"}), 400
        
        if new_mode != camera_mode:
            logger.info(f"🔄 Switching camera mode from {camera_mode} to {new_mode}")
            camera_mode = new_mode
            
            # Update camera streamer
            if camera_streamer:
                enable_camera = (camera_mode == CAMERA_MODE_LIVE)
                camera_streamer.set_camera_enabled(enable_camera)
        
        return jsonify({
            "success": True,
            "mode": camera_mode,
            "message": f"Camera mode set to {camera_mode}"
        })

@app.route('/api/servo/config', methods=['GET', 'POST'])
def servo_config():
    """Get or set servo anti-glitch configuration"""
    if request.method == 'GET':
        return jsonify({
            "min_command_interval": bot.min_command_interval,
            "servo_deadband": bot.servo_deadband,
            "last_commands": bot.last_servo_commands
        })
    else:
        data = request.get_json()
        if 'min_command_interval' in data:
            bot.min_command_interval = max(0.05, min(1.0, data['min_command_interval']))
        if 'servo_deadband' in data:
            bot.servo_deadband = max(1, min(10, data['servo_deadband']))
        
        return jsonify({
            "success": True,
            "min_command_interval": bot.min_command_interval,
            "servo_deadband": bot.servo_deadband
        })

if __name__ == '__main__':
    import argparse
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(description='RPI Bot Web Controller')
    parser.add_argument('--mode', choices=[CAMERA_MODE_LIVE, CAMERA_MODE_MINIMAL], 
                       default=CAMERA_MODE_LIVE, help='Camera mode')
    parser.add_argument('--port', type=int, default=3030, help='Port number')
    parser.add_argument('--host', default='0.0.0.0', help='Host address')
    args = parser.parse_args()
    
    # Set camera mode from command line
    camera_mode = args.mode
    
    print("🤖 Starting RPI Bot Web Controller...")
    print(f"� Camera Mode: {camera_mode.upper()}")
    if camera_mode == CAMERA_MODE_LIVE:
        print("�📱 Live camera streaming enabled")
    else:
        print("📱 Minimal mode - camera streaming disabled for better performance")
    print(f"🌐 Access the controller at: http://<RPI_IP>:{args.port}")
    print("🔧 Make sure your mobile device is on the same network")
    
    # Initialize camera streamer based on mode
    initialize_camera_streamer()
    
    # Initialize bot controller
    initialize_bot_controller()
    
    # Disable debug mode to prevent camera conflicts on restart
    app.run(host=args.host, port=args.port, debug=False)
