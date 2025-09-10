#!/usr/bin/env python3
"""
Camera Controller Module for AiBot
Handles camera initialization, frame capture, and video operations
Optimized for Raspberry Pi 5 with picamera2 integration
"""

import cv2
import numpy as np
import threading
import time
import logging
import os
import sys
from typing import Optional, Callable

logger = logging.getLogger(__name__)

# Load configuration
def _load_camera_config():
    """Load camera configuration from config file."""
    config_values = {}
    
    # Try to find config file
    current_dir = os.path.dirname(os.path.abspath(__file__))
    config_paths = [
        os.path.join(current_dir, "..", "..", "..", "config", "aibot_config.py"),
        os.path.join(current_dir, "..", "..", "config", "aibot_config.py"),
        os.path.join(current_dir, "..", "config", "aibot_config.py"),
        "config/aibot_config.py"
    ]
    
    for config_path in config_paths:
        if os.path.exists(config_path):
            try:
                # Add config directory to path
                config_dir = os.path.dirname(os.path.abspath(config_path))
                if config_dir not in sys.path:
                    sys.path.insert(0, config_dir)
                
                # Import config module
                import aibot_config
                
                # Extract camera-related configuration values
                camera_attrs = [
                    'CAMERA_RESOLUTION', 'CAMERA_FRAMERATE', 'CAMERA_FORMAT', 'CAMERA_ROTATION',
                    'CAMERA_DEVICE_ID', 'CAMERA_STABILIZATION_DELAY', 'SIMULATION_TEXT',
                    'SIMULATION_FONT_SCALE', 'SIMULATION_FONT_COLOR', 'SIMULATION_FONT_THICKNESS',
                    'CAPTURE_TIMEOUT', 'FPS_UPDATE_INTERVAL'
                ]
                
                for attr in camera_attrs:
                    if hasattr(aibot_config, attr):
                        config_values[attr] = getattr(aibot_config, attr)
                
                break
            except Exception as e:
                logger.warning(f"Failed to load config from {config_path}: {e}")
                continue
    
    return config_values

# Load camera configuration
_CAMERA_CONFIG = _load_camera_config()

try:
    from picamera2 import Picamera2
    PICAMERA2_AVAILABLE = True
    logger.info("picamera2 available")
except ImportError:
    PICAMERA2_AVAILABLE = False
    logger.warning("picamera2 not available, using cv2 fallback")


class CameraController:
    """Manages camera operations for AiBot with frame capture capabilities"""
    
    def __init__(self, resolution=None, framerate=None, format=None, rotation=None):
        """
        Initialize camera controller
        
        Args:
            resolution: Camera resolution tuple (width, height) - defaults to config value
            framerate: Camera framerate - defaults to config value
            format: Camera format (RGB888, BGR888, etc.) - defaults to config value
            rotation: Camera rotation in degrees - defaults to config value
        """
        self.resolution = resolution or _CAMERA_CONFIG.get('CAMERA_RESOLUTION')
        self.framerate = framerate or _CAMERA_CONFIG.get('CAMERA_FRAMERATE')
        self.format = format or _CAMERA_CONFIG.get('CAMERA_FORMAT', "RGB888")
        self.rotation = rotation or _CAMERA_CONFIG.get('CAMERA_ROTATION')
        
        self.camera = None
        self.camera_type = None
        self.frame_buffer = None
        self.latest_frame = None
        self.capture_thread = None
        self.stop_capture = False
        self.frame_count = 0
        self.fps = 0
        self.last_fps_time = time.time()
        
        # Frame processing callbacks
        self.frame_processors = []
        
        self._initialize_camera()
        logger.info(f"Camera controller initialized with {self.camera_type or 'simulation'}")
    
    def _initialize_camera(self):
        """Initialize camera hardware"""
        try:
            self.camera = None
            self.camera_type = None
            
            if PICAMERA2_AVAILABLE:
                self._initialize_picamera2()
            
            if self.camera is None:
                self._initialize_cv2_camera()
                
        except Exception as e:
            logger.error(f"Failed to initialize camera: {e}")
            logger.warning("Running in simulation mode")
            self.camera = None
            self.camera_type = "simulation"
    
    def _initialize_picamera2(self):
        """Initialize Picamera2 with optimized settings"""
        try:
            picam2 = Picamera2()
            
            # Check if camera is available by attempting to configure it
            try:
                # Optimized camera configuration
                camera_config = picam2.create_video_configuration(
                    main={"size": self.resolution, "format": self.format},
                    controls={"FrameRate": self.framerate}
                )
                picam2.configure(camera_config)
                
                # Start the camera
                picam2.start()
                # Wait for camera to stabilize
                time.sleep(_CAMERA_CONFIG.get('CAMERA_STABILIZATION_DELAY', 1.0))
                
                self.camera = picam2
                self.camera_type = "picamera2"
                logger.info(f"Picamera2 initialized: {self.resolution} {self.format} @ {self.framerate}fps")
                
            except Exception as config_error:
                logger.error(f"Failed to configure camera: {config_error}")
                if picam2:
                    try:
                        picam2.close()
                    except:
                        pass
                
        except ImportError:
            logger.warning("Picamera2 not available")
        except Exception as e:
            logger.error(f"Failed to initialize Picamera2: {e}")
    
    def _initialize_cv2_camera(self):
        """Initialize OpenCV camera as fallback"""
        try:
            # Try to find an available camera device
            camera_device = self._find_available_camera_device()
            if camera_device is None:
                logger.warning("No camera hardware detected - running in simulation mode")
                self.camera = None
                self.camera_type = "simulation"
                return
            
            camera = cv2.VideoCapture(camera_device)
            
            # Set camera properties
            camera.set(cv2.CAP_PROP_FRAME_WIDTH, self.resolution[0])
            camera.set(cv2.CAP_PROP_FRAME_HEIGHT, self.resolution[1])
            camera.set(cv2.CAP_PROP_FPS, self.framerate)
            
            # Test camera
            ret, _ = camera.read()
            if not ret:
                logger.warning(f"Camera device {camera_device} found but not functional - running in simulation mode")
                camera.release()
                self.camera = None
                self.camera_type = "simulation"
                return
            
            self.camera = camera
            self.camera_type = "opencv"
            logger.info(f"OpenCV camera initialized on device {camera_device}: {self.resolution} @ {self.framerate}fps")
            
        except Exception as e:
            logger.warning(f"OpenCV camera initialization failed: {e} - running in simulation mode")
            self.camera = None
            self.camera_type = "simulation"
    
    def _find_available_camera_device(self):
        """Find an available camera device by testing different indices"""
        # Start with configured device
        config_device = _CAMERA_CONFIG.get('CAMERA_DEVICE_ID', 0)
        
        # Test devices in order: configured, then 0-10, then 19-35 for this system
        test_devices = [config_device] + list(range(0, 11)) + list(range(19, 36))
        
        for device_id in test_devices:
            try:
                cap = cv2.VideoCapture(device_id)
                if cap.isOpened():
                    ret, _ = cap.read()
                    cap.release()
                    if ret:
                        logger.info(f"Found working camera at device {device_id}")
                        return device_id
                else:
                    cap.release()
            except Exception as e:
                logger.debug(f"Failed to test camera device {device_id}: {e}")
                continue
        
        logger.warning("No working camera devices found")
        return None
    
    def is_initialized(self) -> bool:
        """Check if camera is properly initialized"""
        return self.camera is not None or self.camera_type == "simulation"
    
    def get_camera_type(self) -> str:
        """Get the type of camera being used"""
        return self.camera_type or "unknown"
    
    async def capture_frame(self) -> Optional[np.ndarray]:
        """
        Async version of frame capture
        
        Returns:
            Captured frame as numpy array in RGB format for picamera2, BGR for opencv
        """
        return self.get_frame()
    
    def get_frame(self) -> Optional[np.ndarray]:
        """
        Capture a single frame from camera
        
        Returns:
            Captured frame as numpy array in RGB format for picamera2, BGR for opencv
        """
        if self.camera_type == "simulation":
            # Generate a test frame for simulation mode
            height, width = self.resolution[1], self.resolution[0]
            frame = np.zeros((height, width, 3), dtype=np.uint8)
            # Add some pattern to make it clear it's simulated
            sim_text = _CAMERA_CONFIG.get('SIMULATION_TEXT', "SIMULATION MODE")
            font_scale = _CAMERA_CONFIG.get('SIMULATION_FONT_SCALE', 1)
            font_color = _CAMERA_CONFIG.get('SIMULATION_FONT_COLOR', (255, 255, 255))
            font_thickness = _CAMERA_CONFIG.get('SIMULATION_FONT_THICKNESS', 2)
            
            cv2.putText(frame, sim_text, (width//4, height//2), 
                       cv2.FONT_HERSHEY_SIMPLEX, font_scale, font_color, font_thickness)
            # Add timestamp for variety
            cv2.putText(frame, f"Frame: {self.frame_count}", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, font_color, 1)
            self.frame_count += 1
            return frame
            
        if self.camera is None:
            return None
            
        try:
            if self.camera_type == "picamera2":
                # picamera2 method with RGB format
                frame = self.camera.capture_array()
                return frame
            elif self.camera_type == "opencv":
                # OpenCV method (BGR format)
                ret, frame = self.camera.read()
                return frame if ret else None
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error capturing frame: {e}")
            return None
    
    def start_continuous_capture(self):
        """Start continuous frame capture in background thread"""
        if self.capture_thread is None or not self.capture_thread.is_alive():
            self.stop_capture = False
            self.capture_thread = threading.Thread(target=self._capture_loop, daemon=True)
            self.capture_thread.start()
            logger.info("Continuous capture started")
    
    def stop_continuous_capture(self):
        """Stop continuous frame capture"""
        self.stop_capture = True
        if self.capture_thread:
            timeout = _CAMERA_CONFIG.get('CAPTURE_TIMEOUT', 2.0)
            self.capture_thread.join(timeout=timeout)
        logger.info("Continuous capture stopped")
    
    def _capture_loop(self):
        """Main capture loop running in background thread"""
        while not self.stop_capture:
            try:
                frame = self.get_frame()
                if frame is not None:
                    self.latest_frame = frame.copy()
                    self._update_fps()
                    
                    # Process frame with registered processors
                    for processor in self.frame_processors:
                        try:
                            processor(frame)
                        except Exception as e:
                            logger.error(f"Error in frame processor: {e}")
                
                # Small delay to prevent excessive CPU usage
                time.sleep(1 / self.framerate)
                
            except Exception as e:
                logger.error(f"Error in capture loop: {e}")
                time.sleep(0.1)
    
    def _update_fps(self):
        """Update FPS calculation"""
        self.frame_count += 1
        current_time = time.time()
        fps_interval = _CAMERA_CONFIG.get('FPS_UPDATE_INTERVAL', 1.0)
        
        if current_time - self.last_fps_time >= fps_interval:
            self.fps = self.frame_count / (current_time - self.last_fps_time)
            self.frame_count = 0
            self.last_fps_time = current_time
    
    def get_latest_frame(self) -> Optional[np.ndarray]:
        """
        Get the most recent captured frame from continuous capture
        
        Returns:
            Latest frame as numpy array, or None if no frame available
        """
        return self.latest_frame.copy() if self.latest_frame is not None else None
    
    def add_frame_processor(self, processor: Callable[[np.ndarray], None]):
        """
        Add a frame processor callback
        
        Args:
            processor: Callable that takes a frame as input
        """
        self.frame_processors.append(processor)
    
    def remove_frame_processor(self, processor: Callable[[np.ndarray], None]):
        """
        Remove a frame processor callback
        
        Args:
            processor: Processor to remove
        """
        if processor in self.frame_processors:
            self.frame_processors.remove(processor)
    
    def get_status(self) -> dict:
        """Get camera status information"""
        return {
            'fps': self.fps,
            'frame_count': self.frame_count,
            'resolution': self.resolution,
            'framerate': self.framerate,
            'format': self.format,
            'capture_active': self.capture_thread is not None and self.capture_thread.is_alive(),
            'camera_type': self.get_camera_type(),
            'camera_initialized': self.is_initialized()
        }
    
    def cleanup(self):
        """Cleanup camera resources"""
        try:
            self.stop_continuous_capture()
            
            if self.camera:
                if self.camera_type == "picamera2":
                    self.camera.stop()
                    self.camera.close()
                elif self.camera_type == "opencv":
                    self.camera.release()
            
            self.camera = None
            self.camera_type = None
            logger.info("Camera cleaned up")
            
        except Exception as e:
            logger.error(f"Error during camera cleanup: {e}")