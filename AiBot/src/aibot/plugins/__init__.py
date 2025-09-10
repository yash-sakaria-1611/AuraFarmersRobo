"""Plugins module initialization."""

from .movement_plugin import MovementControlPlugin
from .camera_pan_tilt_plugin import CameraPanTiltControlPlugin
from .object_detection_plugin import ObjectDetectionPlugin
from .robot_alignment_plugin import RobotAlignmentPlugin

__all__ = ["MovementControlPlugin", "CameraPanTiltControlPlugin", "ObjectDetectionPlugin", "RobotAlignmentPlugin"]
