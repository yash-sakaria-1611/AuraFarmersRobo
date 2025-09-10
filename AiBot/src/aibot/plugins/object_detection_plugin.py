#!/usr/bin/env python3
"""
Object Detection Plugin Module for AiBot
Semantic Kernel plugin for object detection and tracking using Hailo NPU
"""

import logging
import asyncio
import json
import os
import sys
import threading
import time
import math
from typing import Annotated, List, Dict, Optional, Tuple, Union
import numpy as np

from semantic_kernel.functions import kernel_function

logger = logging.getLogger(__name__)

# Check if Hailo NPU components are available
HAILO_AVAILABLE = False
try:
    from picamera2.devices import Hailo
    HAILO_AVAILABLE = True
    logger.info("Hailo NPU available through picamera2")
except ImportError as e:
    logger.warning(f"Hailo NPU not available: {e}")


class ObjectDetectionPlugin:
    """Semantic Kernel plugin for object detection and tracking using Hailo NPU."""
    
    def __init__(self, camera_controller=None, camera_pan_tilt_controller=None, model_path=None, confidence_threshold=0.5):
        """Initialize the object detection plugin."""
        self.camera_controller = camera_controller
        self.camera_pan_tilt_controller = camera_pan_tilt_controller
        self.model_path = model_path or self._get_default_model_path()
        self.confidence_threshold = confidence_threshold
        self.hailo = None
        self.model_w = None
        self.model_h = None
        self.class_names = self._load_class_names()
        self.colors = self._generate_colors()
        self.last_detections = []
        self.tracking_target = None
        
        # Object tracking state
        self.target_object = None
        self.target_position = None
        self.tracking_active = False
        self.tracking_thread = None
        self.tracking_lock = threading.Lock()
        self.stop_tracking_event = threading.Event()
        
        # Tracking configuration
        self.tracking_config = {
            "center_threshold": 30,  # pixels from center to trigger movement
            "update_interval": 0.5,  # seconds between tracking updates
            "max_pan_angle": 180,    # maximum pan angle
            "min_pan_angle": 0,      # minimum pan angle
            "max_tilt_angle": 150,   # maximum tilt angle
            "min_tilt_angle": 30,    # minimum tilt angle
            "movement_speed": 0.25,   # camera movement speed multiplier
            "frame_width": 1280,      # assumed frame width
            "frame_height": 1280      # assumed frame height
        }
        
        logger.info(f"Object detection plugin initialized with model: {self.model_path}")
        
        # Initialize Hailo NPU automatically
        self._initialize_hailo()
    
    def _get_default_model_path(self):
        """Get the default model path"""
        # Try to find a Hailo model file
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Look in parent directories for models
        for level in range(4):  # Go up 4 levels max to reach AiBot root
            base_dir = script_dir
            for _ in range(level):
                base_dir = os.path.dirname(base_dir)
            
            # Check AiBot/models/hailo directory
            models_dir = os.path.join(base_dir, "models", "hailo")
            if os.path.exists(models_dir):
                preferred_models = [
                    "yolov8m.hef",      # YOLOv8 medium - good balance
                    "yolov6n.hef",      # YOLOv6 nano - fastest
                    "yolov5m_seg.hef",  # YOLOv5 medium with segmentation
                ]
                
                for model_name in preferred_models:
                    model_path = os.path.join(models_dir, model_name)
                    if os.path.exists(model_path):
                        logger.info(f"Using Hailo model: {model_name}")
                        return model_path
                
                # Try any .hef file
                for file in os.listdir(models_dir):
                    if file.endswith('.hef'):
                        model_path = os.path.join(models_dir, file)
                        logger.info(f"Using available Hailo model: {file}")
                        return model_path
        
        logger.warning("No Hailo model found, object detection may not work")
        return None
    
    def _load_class_names(self):
        """Load class names from labels file or use COCO classes"""
        # Try to load from coco.txt file
        script_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Look in parent directories for coco.txt
        for level in range(4):  # Go up 4 levels max to reach AiBot root
            base_dir = script_dir
            for _ in range(level):
                base_dir = os.path.dirname(base_dir)
            
            # Check AiBot/models/coco.txt
            labels_path = os.path.join(base_dir, "models", "coco.txt")
            if os.path.exists(labels_path):
                try:
                    with open(labels_path, 'r', encoding="utf-8") as f:
                        return f.read().splitlines()
                except Exception as e:
                    logger.warning(f"Could not load labels from {labels_path}: {e}")
        
        # Fallback to hardcoded COCO classes
        return [
            'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck',
            'boat', 'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench',
            'bird', 'cat', 'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra',
            'giraffe', 'backpack', 'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee',
            'skis', 'snowboard', 'sports ball', 'kite', 'baseball bat', 'baseball glove',
            'skateboard', 'surfboard', 'tennis racket', 'bottle', 'wine glass', 'cup',
            'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple', 'sandwich', 'orange',
            'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake', 'chair', 'couch',
            'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop', 'mouse',
            'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink',
            'refrigerator', 'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier',
            'toothbrush'
        ]
    
    def _generate_colors(self):
        """Generate colors for different classes"""
        np.random.seed(42)  # For consistent colors
        return np.random.randint(0, 255, size=(len(self.class_names), 3)).tolist()
    
    def _initialize_hailo(self):
        """Initialize the Hailo NPU object detection system."""
        try:
            if not HAILO_AVAILABLE:
                logger.warning("Hailo NPU not available - system packages required")
                return False
            
            if self.model_path is None or not os.path.exists(self.model_path):
                logger.warning(f"Model file not found at {self.model_path}")
                return False
            
            self.hailo = Hailo(self.model_path)
            self.model_h, self.model_w, _ = self.hailo.get_input_shape()
            
            logger.info(f"Hailo NPU initialized. Model shape: {self.model_w}x{self.model_h}")
            return True
            
        except Exception as e:
            logger.error(f"Error initializing Hailo NPU: {e}")
            return False
    
    @kernel_function(
        description="Retrieve comprehensive diagnostic information about the Hailo NPU object detection system including initialization status, model information, available object classes, camera connectivity, and current tracking state. Use this to verify system readiness before starting detection tasks or troubleshooting detection issues.",
        name="get_detection_status"
    )
    def get_detection_status(self) -> Annotated[str, "Detection system status"]:
        """Get the status of the object detection system."""
        try:
            if not HAILO_AVAILABLE:
                return "Object detection not available: Hailo NPU system packages not found"
            
            if self.hailo is None:
                return "Object detection not initialized: Model loading failed"
            
            status_info = {
                "status": "ready",
                "model_path": self.model_path,
                "model_input_size": f"{self.model_w}x{self.model_h}" if self.model_w else "unknown",
                "available_classes": len(self.class_names),
                "camera_available": self.camera_controller is not None,
                "tracking_active": self.tracking_active,
                "target_object": self.target_object if self.tracking_active else None
            }
            
            return json.dumps(status_info, indent=2)
            
        except Exception as e:
            logger.error(f"Error getting detection status: {e}")
            return f"Error getting detection status: {e}"
    
    @kernel_function(
        description="Initialize or reinitialize the Hailo NPU object detection system. Use this function if object detection is not working or if you need to restart the detector. This will attempt to load the Hailo model and set up the detection pipeline.",
        name="initialize_detector"
    )
    def initialize_detector(self) -> Annotated[str, "Initialization result"]:
        """Initialize or reinitialize the Hailo NPU detector."""
        ##TODO: Implement initialize_detector functionality
        pass
    
    @kernel_function(
        description="Analyze the current camera frame using the Hailo NPU to identify and locate all objects from 80+ COCO classes (people, vehicles, animals, household items, etc.). Returns detailed detection results including object names, confidence scores, and bounding box coordinates. Essential for surveillance, navigation obstacle detection, and environmental awareness.",
        name="detect_objects"
    )
    async def detect_objects(
        self, 
        confidence_threshold: Annotated[float, "Confidence threshold (0.0-1.0)"] = None
    ) -> Annotated[str, "Detection results as JSON string"]:
        """Detect objects in the current camera frame."""
        try:
            if self.hailo is None:
                return json.dumps({"error": "Hailo NPU not available or failed to initialize"})
            
            if self.camera_controller is None:
                return json.dumps({"error": "Camera controller not available"})
            
            # Capture frame from camera
            frame = await self._capture_frame()
            if frame is None:
                return json.dumps({"error": "Failed to capture frame from camera"})
            
            # Set confidence threshold
            threshold = confidence_threshold if confidence_threshold is not None else self.confidence_threshold
            
            # Run detection
            detections = self._detect_in_frame(frame, threshold)
            self.last_detections = detections
            
            # Format results
            result = {
                "detections": detections,
                "frame_size": {"width": frame.shape[1], "height": frame.shape[0]},
                "confidence_threshold": threshold,
                "detection_count": len(detections)
            }
            
            logger.info(f"Detected {len(detections)} objects")
            return json.dumps(result, indent=2)
            
        except Exception as e:
            logger.error(f"Error detecting objects: {e}")
            return json.dumps({"error": f"Detection error: {e}"})
    
    @kernel_function(
        description="Perform intelligent object search by scanning the surroundings from left to right (0° to 180°) until the specified objects are found. The camera moves systematically in 15-degree increments, detecting objects at each position and stopping immediately when target objects are located. Much more effective than static detection as it actively searches the entire field of view. Perfect for locating specific items, people, or objects that may not be in the current camera position.",
        name="search_for_objects"
    )
    async def search_for_objects(
        self, 
        target_classes: Annotated[str, "Comma-separated list of object classes to search for"],
        scan_increment: Annotated[int, "Angle increment for scanning in degrees (default: 15°)"] = 15,
        confidence_threshold: Annotated[float, "Detection confidence threshold (0.0-1.0, default: 0.6)"] = 0.6
    ) -> Annotated[str, "Search results as JSON string"]:
        """Search for specific objects by scanning surroundings and stopping when found."""
        try:
            # Try to initialize detector if not available
            if self.hailo is None:
                logger.warning("Detector not initialized, attempting initialization...")
                if not self._initialize_hailo():
                    # If Hailo is not available, provide a clear error message but don't fail completely
                    logger.error("Hailo NPU initialization failed - detector unavailable")
                    return json.dumps({
                        "error": "Hailo NPU detector not available or failed to initialize",
                        "search_targets": [cls.strip().lower() for cls in target_classes.split(',')],
                        "search_status": "failed",
                        "message": "Object detection requires Hailo NPU which is not available. Please check hardware installation or use alternative detection methods."
                    })
            
            if self.camera_controller is None:
                return json.dumps({"error": "Camera controller not available"})
            
            # Parse target classes
            target_list = [cls.strip().lower() for cls in target_classes.split(',')]
            
            # First, check current position before scanning
            logger.info(f"Searching for objects: {target_list}")
            logger.info("Checking current camera position first...")
            
            current_result = await self.detect_objects(confidence_threshold)
            current_data = json.loads(current_result)
            
            if "error" not in current_data:
                # Check if targets are found in current position
                current_targets = []
                for detection in current_data["detections"]:
                    if detection["class_name"].lower() in target_list:
                        current_targets.append(detection)
                
                if current_targets:
                    logger.info(f"Found {len(current_targets)} target objects at current position!")
                    return json.dumps({
                        "search_targets": target_list,
                        "found_objects": current_targets,
                        "found_count": len(current_targets),
                        "search_method": "current_position",
                        "camera_angle": "current",
                        "total_positions_checked": 1,
                        "message": f"Found {len(current_targets)} target objects at current camera position"
                    }, indent=2)
            
            # If not found at current position, start scanning
            logger.info("Target objects not found at current position. Starting systematic scan...")
            
            # Validate scan parameters
            scan_increment = max(10, min(30, int(scan_increment)))
            start_angle = 0
            end_angle = 180
            
            search_results = {
                "search_targets": target_list,
                "found_objects": [],
                "found_count": 0,
                "search_method": "scanning_search",
                "scan_parameters": {
                    "start_angle": start_angle,
                    "end_angle": end_angle,
                    "increment": scan_increment,
                    "confidence_threshold": confidence_threshold
                },
                "positions_checked": [],
                "total_positions_checked": 0,
                "found_at_angle": None,
                "search_status": "completed"
            }
            
            self.camera_pan_tilt_controller.center_all_servos()
            position_count = 0

            # Scan each position from left to right
            for angle in range(start_angle, end_angle + 1, scan_increment):
                position_count += 1
                logger.info(f"Scanning position {position_count}: {angle}° pan for target objects")
                
                try:
                    # Move camera to position
                    await self._move_camera_to_position(angle, 0.8)  # Faster movement for search
                    
                    # Wait for camera to stabilize
                    await asyncio.sleep(0.3)
                    
                    # Capture and analyze frame
                    frame = await self._capture_frame()
                    if frame is None:
                        logger.warning(f"Failed to capture frame at {angle}°")
                        search_results["positions_checked"].append({
                            "angle": angle,
                            "status": "capture_failed",
                            "detections": []
                        })
                        continue
                    
                    # Detect objects in current frame
                    detections = self._detect_in_frame(frame, confidence_threshold)
                    
                    # Check if any target objects are found
                    target_detections = []
                    for detection in detections:
                        if detection["class_name"].lower() in target_list:
                            target_detections.append(detection)
                    
                    # Record this position
                    position_data = {
                        "angle": angle,
                        "status": "scanned",
                        "total_detections": len(detections),
                        "target_detections": len(target_detections),
                        "detections": target_detections
                    }
                    search_results["positions_checked"].append(position_data)
                    
                    # If target objects found, stop scanning and return results
                    if target_detections:
                        search_results["found_objects"] = target_detections
                        search_results["found_count"] = len(target_detections)
                        search_results["found_at_angle"] = angle
                        search_results["total_positions_checked"] = position_count
                        search_results["search_status"] = "found_and_stopped"
                        
                        logger.info(f"SUCCESS! Found {len(target_detections)} target objects at {angle}° - stopping search")
                        
                        # Add summary message
                        object_names = [obj["class_name"] for obj in target_detections]
                        confidence_scores = [f"{obj['confidence']:.2f}" for obj in target_detections]
                        
                        search_results["message"] = f"Found {len(target_detections)} target objects at {angle}°: {', '.join(object_names)} (confidence: {', '.join(confidence_scores)}). Search stopped after checking {position_count} positions."
                        
                        return json.dumps(search_results, indent=2)
                    
                    logger.info(f"Position {angle}°: Found {len(detections)} objects, but no target objects")
                    
                except Exception as e:
                    logger.error(f"Error scanning position {angle}°: {e}")
                    search_results["positions_checked"].append({
                        "angle": angle,
                        "status": "error",
                        "error": str(e),
                        "detections": []
                    })
            
            # If we get here, target objects were not found in the entire scan
            search_results["total_positions_checked"] = position_count
            search_results["search_status"] = "not_found"
            search_results["message"] = f"Target objects {target_list} not found after scanning {position_count} positions from {start_angle}° to {end_angle}°"
            
            logger.info(f"Search completed: Target objects {target_list} not found in {position_count} positions")
            return json.dumps(search_results, indent=2)
            
        except Exception as e:
            logger.error(f"Error in object search: {e}")
            return json.dumps({
                "error": f"Search error: {e}",
                "search_targets": target_list if 'target_list' in locals() else [],
                "search_status": "failed"
            })
    
    def _continuous_tracking_thread(self):
        """Continuous tracking thread that keeps the object centered in the frame."""
        logger.info("Starting continuous tracking thread")
        
        consecutive_failures = 0
        max_failures = 10  # Maximum consecutive failures before stopping
        
        try:
            while not self.stop_tracking_event.is_set() and self.tracking_active:
                try:
                    # Wait for the update interval or stop event
                    if self.stop_tracking_event.wait(self.tracking_config["update_interval"]):
                        break  # Stop event was set
                    
                    # Skip if tracking was disabled
                    if not self.tracking_active:
                        break
                    
                    # Get current frame and detect objects
                    success = self._update_target_position()
                    
                    if success:
                        consecutive_failures = 0
                        # Center the object if it's found
                        if self.target_position:
                            self._center_object_in_frame()
                    else:
                        consecutive_failures += 1
                        logger.warning(f"Failed to update target position (failure {consecutive_failures})")
                        
                        if consecutive_failures >= max_failures:
                            logger.error("Too many tracking failures, stopping continuous tracking")
                            break
                
                except Exception as e:
                    consecutive_failures += 1
                    logger.error(f"Error in tracking thread: {e} (failure {consecutive_failures})")
                    if consecutive_failures >= max_failures:
                        logger.error("Too many errors in tracking thread, stopping")
                        break
        
        except Exception as e:
            logger.error(f"Fatal error in tracking thread: {e}")
        
        finally:
            logger.info("Continuous tracking thread ended")
            with self.tracking_lock:
                if self.tracking_active:
                    self.tracking_active = False
                    logger.info("Tracking automatically stopped due to thread termination")
                    if self.camera_pan_tilt_controller is not None:
                        self.camera_pan_tilt_controller.center_all_servos()
    
    def _update_target_position(self):
        """Update the position of the target object. Returns True if successful."""
        logger.debug("update targert position")
        try:
            if not self.target_object:
                return False
            
            # Capture frame
            frame = self._capture_frame_sync()
            if frame is None:
                return False
            
            # Detect objects in the frame
            detections = self._detect_in_frame(frame, 0.5)  # Use lower threshold for tracking
            
            # Find target object
            target_detections = [
                d for d in detections 
                if d["class_name"].lower() == self.target_object
            ]
            
            if target_detections:
                # Select the best detection (highest confidence)
                best_detection = max(target_detections, key=lambda x: x["confidence"])
                
                with self.tracking_lock:
                    self.target_position = best_detection["bbox"]
                
                logger.debug(f"Target object found with confidence {best_detection['confidence']:.2f}")
                return True
            else:
                logger.debug("Target object not found in current frame")
                return False
                
        except Exception as e:
            logger.error(f"Error updating target position: {e}")
            return False
    
    def _capture_frame_sync(self):
        """Synchronous version of frame capture for use in threading."""
        try:
            if hasattr(self.camera_controller, 'get_frame'):
                return self.camera_controller.get_frame()
            elif hasattr(self.camera_controller, 'capture_frame'):
                # If it's async, we need to handle it differently
                import asyncio
                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        # We're in an async context, but we can't await here
                        # Fall back to simpler capture if available
                        return None
                    else:
                        return loop.run_until_complete(self.camera_controller.capture_frame())
                except:
                    return None
            else:
                logger.error("Camera controller doesn't have capture_frame or get_frame method")
                return None
        except Exception as e:
            logger.error(f"Error capturing frame synchronously: {e}")
            return None
    
    def _center_object_in_frame(self):
        """Center the tracked object in the camera frame by adjusting pan and tilt."""
        logger.debug("_center_object_in_frame")
        try:
            if not self.target_position or self.camera_pan_tilt_controller is None:
                return
            
            with self.tracking_lock:
                x1, y1, x2, y2 = self.target_position
            
            logger.debug(f"Target position: {self.target_position}")

            # Calculate object center
            object_center_x = (x1 + x2) // 2
            object_center_y = (y1 + y2) // 2
            
            # Calculate frame center
            frame_center_x = self.tracking_config["frame_width"] // 2
            frame_center_y = self.tracking_config["frame_height"] // 2
            
            # Calculate offset from center
            offset_x = object_center_x - frame_center_x
            offset_y = object_center_y - frame_center_y
            
            # Check if centering is needed
            distance_from_center = (offset_x**2 + offset_y**2)**0.5
            
            if distance_from_center > self.tracking_config["center_threshold"]:
                # Get current camera position
                current_pan = self.camera_pan_tilt_controller.get_servo_angle("camera_pan")
                current_tilt = self.camera_pan_tilt_controller.get_servo_angle("camera_tilt")
                
                if current_pan is None:
                    current_pan = 90  # Default center position
                if current_tilt is None:
                    current_tilt = 90  # Default center position
                
                # Calculate adjustment angles (conversion factor from pixels to degrees)
                # Assuming approximately 1 degree per 8 pixels (adjustable based on camera FOV)
                pan_adjustment = -offset_x / 8.0 * self.tracking_config["movement_speed"] # Invert X axis
                tilt_adjustment = offset_y / 8.0 * self.tracking_config["movement_speed"]  
                
                logger.debug(f"Centering adjustments: pan {pan_adjustment:.1f}°, tilt {tilt_adjustment:.1f}° (offset: {offset_x}, {offset_y})")

                # Calculate new camera angles with bounds checking
                new_pan = max(
                    self.tracking_config["min_pan_angle"], 
                    min(self.tracking_config["max_pan_angle"], current_pan + pan_adjustment)
                )
                new_tilt = max(
                    self.tracking_config["min_tilt_angle"], 
                    min(self.tracking_config["max_tilt_angle"], current_tilt + tilt_adjustment)
                )
                
                # Move camera to center the object
                pan_success = self.camera_pan_tilt_controller.set_servo_angle("camera_pan", int(new_pan))
                tilt_success = self.camera_pan_tilt_controller.set_servo_angle("camera_tilt", int(new_tilt))
                
                if pan_success and tilt_success:
                    logger.debug(f"Centered object: pan={new_pan:.1f}°, tilt={new_tilt:.1f}° (offset: {offset_x}, {offset_y})")
                else:
                    logger.warning("Failed to adjust camera position for centering")
            else:
                logger.debug(f"Object already centered (distance: {distance_from_center:.1f} pixels)")
                
        except Exception as e:
            logger.error(f"Error centering object: {e}")

    @kernel_function(
        description="Initiate active object tracking with continuous centering that automatically keeps the target object in the center of the camera frame. The system locates the specified object, starts a dedicated tracking thread, and continuously adjusts camera pan and tilt to maintain the object in the center. Perfect for following moving people, vehicles, pets, or any object requiring constant visual focus. Only one object can be tracked at a time - starting new tracking automatically stops previous tracking.",
        name="start_tracking"
    )
    async def start_tracking(
        self, 
        object_class: Annotated[str, "Object class to track (e.g., 'person', 'sports ball')"]
    ) -> Annotated[str, "Tracking start result"]:
        """Start tracking a specific object class with continuous centering."""
        try:
            # Stop any existing tracking first
            if self.tracking_active:
                self.stop_tracking()
                # Wait a bit for cleanup
                await asyncio.sleep(0.5)
            
            # Search for the target object
            search_result = await self.search_for_objects(object_class)
            search_data = json.loads(search_result)
            
            if "error" in search_data:
                return f"Error starting tracking: {search_data['error']}"
            
            if search_data["found_count"] == 0:
                return f"No {object_class} found to track"
            
            # Select the object with highest confidence
            best_object = max(search_data["found_objects"], key=lambda x: x["confidence"])
            
            # Initialize tracking state
            with self.tracking_lock:
                self.target_object = object_class.strip().lower()
                self.target_position = best_object["bbox"]
                self.tracking_active = True
                self.stop_tracking_event.clear()
            
            # Start the continuous tracking thread
            self.tracking_thread = threading.Thread(
                target=self._continuous_tracking_thread,
                daemon=True,
                name=f"tracking-{object_class}"
            )
            self.tracking_thread.start()
            
            logger.info(f"Started active tracking of {object_class} with confidence {best_object['confidence']:.2f}")
            
            # Perform initial centering
            if self.camera_pan_tilt_controller is not None:
                self._center_object_in_frame()
                return f"Started active tracking of {object_class} at position {best_object['bbox']} with confidence {best_object['confidence']:.2f}. Continuous centering enabled."
            else:
                return f"Started tracking {object_class} at position {best_object['bbox']} with confidence {best_object['confidence']:.2f}. Camera controller not available for centering."
            
        except Exception as e:
            logger.error(f"Error starting tracking: {e}")
            return f"Error starting tracking: {e}"
    
    @kernel_function(
        description="Monitor and report the current state of active object tracking including target object type, position coordinates, tracking thread status, and continuous centering information. Provides real-time updates on object position relative to frame center, centering requirements, and thread health. Essential for monitoring the performance of active tracking and camera control coordination.",
        name="get_tracking_status"
    )
    async def get_tracking_status(self) -> Annotated[str, "Tracking status as JSON string"]:
        """Get the current tracking status and target position."""
        try:
            if not self.tracking_active:
                return json.dumps({"tracking_active": False, "message": "No active tracking"})
            
            # Get thread status
            thread_alive = self.tracking_thread and self.tracking_thread.is_alive()
            
            # Thread-safe access to tracking data
            with self.tracking_lock:
                target_object = self.target_object
                target_position = self.target_position
            
            if target_object:
                # Get latest detection data (but don't rely on it for the main status)
                current_status = {
                    "tracking_active": True,
                    "target_object": target_object,
                    "target_bbox": target_position,
                    "tracking_thread_active": thread_alive,
                    "continuous_centering": thread_alive and self.camera_pan_tilt_controller is not None
                }
                
                if target_position:
                    # Calculate center position
                    x1, y1, x2, y2 = target_position
                    center_x = (x1 + x2) // 2
                    center_y = (y1 + y2) // 2
                    current_status["target_center"] = {"x": center_x, "y": center_y}
                    
                    # Calculate distance from frame center
                    frame_center_x = self.tracking_config["frame_width"] // 2
                    frame_center_y = self.tracking_config["frame_height"] // 2
                    offset_x = center_x - frame_center_x
                    offset_y = center_y - frame_center_y
                    distance_from_center = (offset_x**2 + offset_y**2)**0.5
                    
                    current_status["centering_info"] = {
                        "distance_from_center": round(distance_from_center, 1),
                        "offset_x": offset_x,
                        "offset_y": offset_y,
                        "needs_centering": distance_from_center > self.tracking_config["center_threshold"]
                    }
                
                return json.dumps(current_status, indent=2)
            else:
                return json.dumps({
                    "tracking_active": False, 
                    "message": "No target object set",
                    "tracking_thread_active": thread_alive
                })
            
        except Exception as e:
            logger.error(f"Error getting tracking status: {e}")
            return json.dumps({"error": f"Tracking status error: {e}"})
    
    @kernel_function(
        description="Terminate the current active object tracking session, stop the continuous centering thread, and clean up all tracking resources including target object, position history, and tracking state. Ensures proper cleanup of the tracking thread and camera control. Use this when switching to track a different object, ending surveillance tasks, or when the tracked object is no longer relevant.",
        name="stop_tracking"
    )
    def stop_tracking(self) -> Annotated[str, "Stop tracking result"]:
        """Stop object tracking and clean up tracking thread."""
        try:
            if self.tracking_active:
                logger.info("Stopping object tracking...")
                
                # Signal the tracking thread to stop
                self.stop_tracking_event.set()
                
                # Update tracking state
                with self.tracking_lock:
                    self.tracking_active = False
                    self.target_object = None
                    self.target_position = None
                
                # Wait for tracking thread to finish
                if self.tracking_thread and self.tracking_thread.is_alive():
                    logger.info("Waiting for tracking thread to finish...")
                    self.tracking_thread.join(timeout=3.0)  # Wait up to 3 seconds
                    
                    if self.tracking_thread.is_alive():
                        logger.warning("Tracking thread did not finish within timeout")
                    else:
                        logger.info("Tracking thread finished successfully")
                
                self.tracking_thread = None
                logger.info("Object tracking stopped successfully")
                return "Object tracking stopped successfully, tracking thread cleaned up"
            else:
                return "No active tracking to stop"
        except Exception as e:
            logger.error(f"Error stopping tracking: {e}")
            return f"Error stopping tracking: {e}"
    
    @kernel_function(
        description="Retrieve the complete catalog of object types that the Hailo NPU model can recognize and detect, based on the COCO dataset (80+ classes). Includes common objects like people, vehicles, animals, furniture, electronics, sports equipment, and household items. Use this to understand detection capabilities, validate object class names for search functions, or inform users about what the system can identify.",
        name="get_available_classes"
    )
    def get_available_classes(self) -> Annotated[str, "Available classes as JSON string"]:
        """Get list of available object classes that can be detected."""
        try:
            classes_info = {
                "total_classes": len(self.class_names),
                "classes": self.class_names,
                "common_objects": [
                    "person", "car", "bicycle", "dog", "cat", "sports ball", 
                    "bottle", "cup", "laptop", "cell phone", "book"
                ]
            }
            
            return json.dumps(classes_info, indent=2)
            
        except Exception as e:
            logger.error(f"Error getting available classes: {e}")
            return json.dumps({"error": f"Error getting classes: {e}"})
    
    @kernel_function(
        description="Perform a comprehensive environmental scan by systematically moving the camera from far left to far right in 10-degree increments while detecting objects at each position. This creates a detailed panoramic survey of the surroundings, identifying all visible objects with their positions and confidence scores. Perfect for initial area assessment, security sweeps, navigation planning, and situational awareness.",
        name="scan_surroundings"
    )
    async def scan_surroundings(
        self,
        start_angle: Annotated[int, "Starting pan angle in degrees (default: 0° - far left)"] = 0,
        end_angle: Annotated[int, "Ending pan angle in degrees (default: 180° - far right)"] = 180,
        increment: Annotated[int, "Angle increment in degrees for each scan position (default: 10°)"] = 10,
        scan_speed: Annotated[str, "Camera movement speed between positions: 'slow', 'normal', 'fast' (default: 'normal')"] = "normal",
        confidence_threshold: Annotated[float, "Detection confidence threshold (0.0-1.0, default: 0.6)"] = 0.6
    ) -> Annotated[str, "Comprehensive scan results as JSON string with all detections"]:
        """Scan surroundings by moving camera in increments and detecting objects at each position."""
        try:
            if self.hailo is None:
                return json.dumps({"error": "Hailo NPU not available or failed to initialize"})
            
            if self.camera_controller is None:
                return json.dumps({"error": "Camera controller not available"})
            
            # Import camera plugin to control camera movement
            # We need to get the camera pan-tilt controller from the agent
            # For now, we'll assume we can access it through the camera controller
            
            # Validate parameters
            start_angle = max(0, min(180, int(start_angle)))
            end_angle = max(0, min(180, int(end_angle)))
            increment = max(5, min(30, int(increment)))
            
            if start_angle >= end_angle:
                return json.dumps({"error": "Start angle must be less than end angle"})
            
            # Map speed to delay between movements
            speed_delays = {
                "slow": 2.0,
                "normal": 1.0,
                "fast": 0.5
            }
            movement_delay = speed_delays.get(scan_speed.lower(), 1.0)
            
            scan_results = {
                "scan_summary": {
                    "start_angle": start_angle,
                    "end_angle": end_angle,
                    "increment": increment,
                    "total_positions": len(range(start_angle, end_angle + 1, increment)),
                    "confidence_threshold": confidence_threshold,
                    "scan_speed": scan_speed
                },
                "position_detections": [],
                "all_detected_objects": {},
                "total_unique_objects": 0,
                "scan_status": "completed"
            }
            
            logger.info(f"Starting environmental scan from {start_angle}° to {end_angle}° in {increment}° increments")
            
            # Track all detected objects across the scan
            object_tracker = {}
            position_count = 0
            
            # Scan each position
            for angle in range(start_angle, end_angle + 1, increment):
                position_count += 1
                logger.info(f"Scanning position {position_count}: {angle}° pan")
                
                try:
                    # Move camera to position
                    await self._move_camera_to_position(angle, movement_delay)
                    
                    # Wait for camera to stabilize
                    await asyncio.sleep(0.5)
                    
                    # Capture and analyze frame
                    frame = await self._capture_frame()
                    if frame is None:
                        logger.warning(f"Failed to capture frame at {angle}°")
                        continue
                    
                    # Detect objects in current frame
                    detections = self._detect_in_frame(frame, confidence_threshold)
                    
                    # Record detections for this position
                    position_data = {
                        "pan_angle": angle,
                        "detection_count": len(detections),
                        "detections": detections,
                        "frame_size": {"width": frame.shape[1], "height": frame.shape[0]}
                    }
                    scan_results["position_detections"].append(position_data)
                    
                    # Update global object tracking
                    for detection in detections:
                        obj_class = detection["class_name"]
                        if obj_class not in object_tracker:
                            object_tracker[obj_class] = {
                                "count": 0,
                                "positions": [],
                                "max_confidence": 0.0,
                                "first_seen": angle,
                                "last_seen": angle
                            }
                        
                        object_tracker[obj_class]["count"] += 1
                        object_tracker[obj_class]["positions"].append({
                            "angle": angle,
                            "confidence": detection["confidence"],
                            "bbox": detection["bbox"]
                        })
                        object_tracker[obj_class]["max_confidence"] = max(
                            object_tracker[obj_class]["max_confidence"],
                            detection["confidence"]
                        )
                        object_tracker[obj_class]["last_seen"] = angle
                    
                    logger.info(f"Position {angle}°: Found {len(detections)} objects")
                    
                except Exception as e:
                    logger.error(f"Error scanning position {angle}°: {e}")
                    scan_results["position_detections"].append({
                        "pan_angle": angle,
                        "error": str(e),
                        "detection_count": 0,
                        "detections": []
                    })
            
            # Compile final results
            scan_results["all_detected_objects"] = object_tracker
            scan_results["total_unique_objects"] = len(object_tracker)
            
            # Generate summary statistics
            total_detections = sum(len(pos["detections"]) for pos in scan_results["position_detections"] if "detections" in pos)
            scan_results["scan_summary"]["total_detections"] = total_detections
            scan_results["scan_summary"]["positions_scanned"] = len(scan_results["position_detections"])
            
            # Create a human-readable summary
            if object_tracker:
                summary_text = f"Environmental scan completed: Found {len(object_tracker)} different object types across {scan_results['scan_summary']['positions_scanned']} camera positions. "
                summary_text += f"Total detections: {total_detections}. "
                summary_text += f"Objects detected: {', '.join(object_tracker.keys())}"
            else:
                summary_text = f"Environmental scan completed: No objects detected across {scan_results['scan_summary']['positions_scanned']} camera positions."
            
            scan_results["human_summary"] = summary_text
            
            logger.info(f"Scan completed: {len(object_tracker)} unique object types found")
            return json.dumps(scan_results, indent=2)
            
        except Exception as e:
            logger.error(f"Error during environmental scan: {e}")
            return json.dumps({
                "error": f"Scan error: {e}",
                "scan_status": "failed",
                "partial_results": scan_results if 'scan_results' in locals() else None
            })
    
    async def _move_camera_to_position(self, angle: int, delay: float = 1.0):
        """Move camera to specified pan angle with delay for smooth movement."""
        try:
            if self.camera_pan_tilt_controller is None:
                logger.warning("Camera pan-tilt controller not available for scanning")
                # Simulate movement delay for testing
                await asyncio.sleep(delay)
                return
            
            # Move camera to the specified pan angle
            success = self.camera_pan_tilt_controller.set_servo_angle("camera_pan", angle)
            if not success:
                logger.warning(f"Failed to move camera to {angle}°")
                return
            
            # Wait for movement to complete and camera to stabilize
            await asyncio.sleep(delay)
            logger.debug(f"Camera successfully moved to {angle}° pan position")
            
        except Exception as e:
            logger.error(f"Error moving camera to {angle}°: {e}")
            raise
    
    async def _capture_frame(self):
        """Capture a frame from the camera controller."""
        try:
            if hasattr(self.camera_controller, 'capture_frame'):
                return await self.camera_controller.capture_frame()
            elif hasattr(self.camera_controller, 'get_frame'):
                return self.camera_controller.get_frame()
            else:
                logger.error("Camera controller doesn't have capture_frame or get_frame method")
                return None
        except Exception as e:
            logger.error(f"Error capturing frame: {e}")
            return None
    
    def _detect_in_frame(self, frame, threshold):
        """Run object detection on a frame."""
        try:
            if self.hailo is None:
                return []
            
            # Get original frame dimensions
            orig_h, orig_w = frame.shape[:2]
            
            # Resize frame to model input size if needed
            if (orig_h, orig_w) != (self.model_h, self.model_w):
                import cv2
                resized_frame = cv2.resize(frame, (self.model_w, self.model_h))
            else:
                resized_frame = frame
            
            # Run inference
            results = self.hailo.run(resized_frame)
            
            # Extract detections
            detections = self._extract_detections(results, orig_w, orig_h, threshold)
            
            return detections
            
        except Exception as e:
            logger.error(f"Detection error: {e}")
            return []
    
    def _extract_detections(self, hailo_output, w, h, threshold):
        """Extract detections from the HailoRT-postprocess output."""
        results = []
        for class_id, detections in enumerate(hailo_output):
            for detection in detections:
                score = detection[4]
                if score >= threshold:
                    y0, x0, y1, x1 = detection[:4]
                    bbox = [int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h)]
                    
                    # Calculate bounding box area for distance estimation
                    width = bbox[2] - bbox[0]
                    height = bbox[3] - bbox[1]
                    area = width * height
                    
                    results.append({
                        'class_name': self.class_names[class_id] if class_id < len(self.class_names) else 'unknown',
                        'bbox': bbox,
                        'confidence': float(score),
                        'class_id': class_id,
                        'bbox_area': area
                    })
        return results
    
    def _calculate_object_distance(self, object_class: str, bbox: List[int], area: int) -> Dict:
        """
        Calculate estimated distance to an object based on its bounding box area.
        This uses a simplified inverse relationship between distance and area.
        
        For more accurate estimation, calibration data for specific object types should be used.
        """
        # Default reference values (these would ideally be calibrated per object type)
        reference_data = {
            "sports ball":{"ref_area": 45156, "ref_distance": 0.50, "size_factor": 1 }
        }

        logger.info(f"Current area of {object_class} is {area} meters")
        
        # Get reference data for this object class or use default
        obj_data = reference_data.get(object_class.lower())
        
        # Calculate distance using inverse square relationship: distance ~ sqrt(reference_area / current_area)
        # We multiply by reference_distance to get actual unit distance
        if area > 0:
            distance = obj_data["ref_distance"] * math.sqrt(obj_data["ref_area"] / area)
        else:
            distance = float('inf')  # Very far if area is 0
        
        # Calculate width and height of bounding box
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        
        # Calculate aspect ratio
        aspect_ratio = width / height if height > 0 else 0
        
        return {
            "distance_meters": round(distance, 2),
            "confidence_level": "medium",  # Without calibration, confidence is medium at best
            "bbox_area": area,
            "bbox_width": width,
            "bbox_height": height,
            "aspect_ratio": round(aspect_ratio, 2),
            "size_factor": obj_data["size_factor"]
        }

    def _compare_object_distances(self, obj1: Dict, obj2: Dict) -> Dict:
        """
        Compare distances between two detected objects and determine which is closer.
        
        Args:
            obj1: First object detection dict with bbox info
            obj2: Second object detection dict with bbox info
            
        Returns:
            Dict with comparison results
        """
        # Extract bounding box areas
        area1 = obj1.get("bbox_area", 0)
        area2 = obj2.get("bbox_area", 0)
        
        if area1 <= 0 or area2 <= 0:
            return {"error": "Invalid bounding box area"}
        
        # Get object classes
        class1 = obj1.get("class_name", "unknown")
        class2 = obj2.get("class_name", "unknown")
        
        # Calculate distances
        dist1 = self._calculate_object_distance(class1, obj1["bbox"], area1)
        dist2 = self._calculate_object_distance(class2, obj2["bbox"], area2)
        
        # Compare distances (accounting for different object sizes)
        if dist1["distance_meters"] < dist2["distance_meters"]:
            closer_obj = class1
            farther_obj = class2
            closer_dist = dist1["distance_meters"]
            farther_dist = dist2["distance_meters"]
            distance_diff = dist2["distance_meters"] - dist1["distance_meters"]
        else:
            closer_obj = class2
            farther_obj = class1
            closer_dist = dist2["distance_meters"]
            farther_dist = dist1["distance_meters"]
            distance_diff = dist1["distance_meters"] - dist2["distance_meters"]
            
        return {
            "closer_object": closer_obj,
            "closer_distance": closer_dist,
            "farther_object": farther_obj,
            "farther_distance": farther_dist,
            "distance_difference": round(distance_diff, 2),
            "unit": "meters"
        }
        
    @kernel_function(
        description="Estimate the distance between the robot and a detected object based on its bounding box size. \
        Uses object class and bounding box information to provide approximate distance measurements in meters. \
        More accurate for well-known objects with consistent sizes like people, cars, or common household items.",
        name="estimate_object_distance"
    )
    async def estimate_object_distance(
        self,
        object_class: Annotated[str, "The class of object to measure distance to (e.g., 'person', 'car', 'bottle')"]
    ) -> Annotated[str, "Distance estimation results as JSON string"]:
        """
        Estimate the distance between the robot and a detected object based on its bounding box area.
        
        Args:
            object_class: Class name of object to measure distance to
        
        Returns:
            JSON string with distance estimation
        """
        try:
            if self.hailo is None:
                return json.dumps({"error": "Object detector not initialized"})
                
            # Capture current frame
            frame = await self._capture_frame()
            if frame is None:
                return json.dumps({"error": "Failed to capture frame from camera"})
                
            # Detect objects in frame
            detections = self._detect_in_frame(frame, self.confidence_threshold)
            
            # Find objects matching the requested class
            target_class = object_class.lower().strip()
            matching_objects = [d for d in detections if d["class_name"].lower() == target_class]
            
            if not matching_objects:
                return json.dumps({
                    "status": "no_detection",
                    "message": f"No {object_class} detected in current frame"
                })
            
            # Get the object with highest confidence score
            best_match = max(matching_objects, key=lambda x: x["confidence"])
            
            # Calculate distance
            distance_data = self._calculate_object_distance(
                best_match["class_name"], 
                best_match["bbox"], 
                best_match["bbox_area"]
            )
            
            # Create result
            result = {
                "object_class": best_match["class_name"],
                "confidence": round(best_match["confidence"], 2),
                "distance_meters": distance_data["distance_meters"],
                "confidence_level": distance_data["confidence_level"],
                "bbox": best_match["bbox"],
                "bbox_area": best_match["bbox_area"],
                "message": f"Estimated distance to {best_match['class_name']}: {distance_data['distance_meters']} meters"
            }
            
            logger.info(f"Distance estimation: {best_match['class_name']} at {distance_data['distance_meters']} meters")
            return json.dumps(result, indent=2)
            
        except Exception as e:
            logger.error(f"Error estimating object distance: {e}")
            return json.dumps({"error": f"Distance estimation error: {e}"})
    
    @kernel_function(
        description="Compare the distances of two different objects or two instances of the same object type and determine which one is closer to the robot. Uses bounding box analysis to make the comparison. Returns detailed comparison information including estimated distances.",
        name="compare_object_distances"
    )
    async def compare_object_distances(
        self,
        first_object: Annotated[str, "First object class to compare (e.g., 'person')"],
        second_object: Annotated[str, "Second object class to compare (e.g., 'car')"]
    ) -> Annotated[str, "Comparison results as JSON string"]:
        """
        Compare the distances between two detected objects and determine which is closer.
        
        Args:
            first_object: Class of first object to compare
            second_object: Class of second object to compare
            
        Returns:
            JSON string with comparison results
        """
        try:
            if self.hailo is None:
                return json.dumps({"error": "Object detector not initialized"})
                
            # Capture current frame
            frame = await self._capture_frame()
            if frame is None:
                return json.dumps({"error": "Failed to capture frame from camera"})
                
            # Detect objects in frame
            detections = self._detect_in_frame(frame, self.confidence_threshold)
            
            # Find objects matching the requested classes
            first_class = first_object.lower().strip()
            second_class = second_object.lower().strip()
            
            first_matches = [d for d in detections if d["class_name"].lower() == first_class]
            second_matches = [d for d in detections if d["class_name"].lower() == second_class]
            
            # Check if we found both objects
            if not first_matches:
                return json.dumps({
                    "status": "object_not_found",
                    "message": f"No {first_object} detected in current frame"
                })
            
            if not second_matches:
                return json.dumps({
                    "status": "object_not_found",
                    "message": f"No {second_object} detected in current frame"
                })
            
            # Get the object with highest confidence score for each class
            best_first = max(first_matches, key=lambda x: x["confidence"])
            best_second = max(second_matches, key=lambda x: x["confidence"])
            
            # Compare distances
            comparison = self._compare_object_distances(best_first, best_second)
            
            # Add additional information
            comparison.update({
                "first_object": {
                    "class": best_first["class_name"],
                    "confidence": round(best_first["confidence"], 2),
                    "bbox": best_first["bbox"]
                },
                "second_object": {
                    "class": best_second["class_name"],
                    "confidence": round(best_second["confidence"], 2),
                    "bbox": best_second["bbox"]
                }
            })
            
            # Add a human-readable message
            comparison["message"] = (
                f"The {comparison['closer_object']} is closer at {comparison['closer_distance']} meters. "
                f"The {comparison['farther_object']} is {comparison['distance_difference']} meters farther."
            )
            
            logger.info(f"Distance comparison: {comparison['closer_object']} is closer than {comparison['farther_object']}")
            return json.dumps(comparison, indent=2)
            
        except Exception as e:
            logger.error(f"Error comparing object distances: {e}")
            return json.dumps({"error": f"Distance comparison error: {e}"})
    
    def cleanup(self):
        """Clean up resources."""
        self.stop_tracking()
        if self.hailo:
            # Hailo context manager should handle cleanup
            pass