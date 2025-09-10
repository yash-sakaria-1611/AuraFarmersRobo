#!/usr/bin/env python3
"""
AI Bot Agent Module
Main agent that uses Azure OpenAI with Semantic Kernel for robot control.
"""

import json
import logging
import asyncio
from typing import Optional

import semantic_kernel as sk
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.contents import ChatHistory
from semantic_kernel.connectors.ai.prompt_execution_settings import PromptExecutionSettings

from aibot.agents.prompt_agent import PromptAgent, CommandType
from aibot.plugins.orchestrator_plugin import OrchestratorPlugin
from config.aibot_config import ORCHESTRATOR_URL, AGENT_ID

from ..hardware.movement_controller import MovementController
from ..hardware.camera_pan_tilt_controller import CameraPanTiltController
from ..hardware.camera_controller import CameraController
from ..hardware.ultrasonic_controller import UltrasonicController
from ..hardware.mpu6050_controller import MPU6050Controller
from ..hardware.arm_gripper_controller import ArmGripperController
from ..plugins.movement_plugin import MovementControlPlugin
from ..plugins.camera_pan_tilt_plugin import CameraPanTiltControlPlugin
from ..plugins.object_detection_plugin import ObjectDetectionPlugin
from ..plugins.robot_alignment_plugin import RobotAlignmentPlugin
from ..plugins.ultrasonic_sensor_plugin import UltrasonicSensorPlugin
from ..plugins.arm_gripper_plugin import ArmGripperControlPlugin

logger = logging.getLogger(__name__)

class AIBotAgent:
    """Main agent that uses Azure OpenAI with Semantic Kernel for bot control."""
    
    def __init__(self, **config):
        """Initialize the AI bot agent."""
        self.config = config
        self.kernel: Optional[sk.Kernel] = None
        self.agent: Optional[ChatCompletionAgent] = None
        self.prompt_agent: Optional[PromptAgent] = None
        self.chat_history = ChatHistory()
        self.movement_controller: Optional[MovementController] = None
        self.movement_plugin: Optional[MovementControlPlugin] = None
        self.camera_controller: Optional[CameraController] = None
        self.camera_pan_tilt_controller: Optional[CameraPanTiltController] = None
        self.camera_plugin: Optional[CameraPanTiltControlPlugin] = None
        self.object_detection_plugin: Optional[ObjectDetectionPlugin] = None
        self.robot_alignment_plugin: Optional[RobotAlignmentPlugin] = None
        self.ultrasonic_controller: Optional[UltrasonicController] = None
        self.ultrasonic_plugin: Optional[UltrasonicSensorPlugin] = None
        self.mpu6050_controller: Optional[MPU6050Controller] = None
        self.orchestrator_plugin: Optional[OrchestratorPlugin] = None
        self.arm_gripper_controller: Optional[ArmGripperController] = None
        self.arm_gripper_plugin: Optional[ArmGripperControlPlugin] = None
        
        # Initialize MPU6050 sensor immediately (for orientation and movement precision)
        try:
            self.mpu6050_controller = MPU6050Controller()
            # Run async initialization synchronously in constructor
            import asyncio
            try:
                # Try to get existing event loop
                loop = asyncio.get_running_loop()
                # If there's a running loop, we can't run another one, so skip for now
                logger.warning("Event loop already running - MPU6050 will initialize later")
                self.mpu6050_controller = None
            except RuntimeError:
                # No running loop, we can create one
                mpu6050_init_success = asyncio.run(self.mpu6050_controller.initialize())
                if mpu6050_init_success:
                    logger.info("MPU6050 gyroscope/accelerometer auto-initialized successfully")
                else:
                    logger.warning("MPU6050 auto-initialization failed - movement precision may be limited")
                    self.mpu6050_controller = None
        except Exception as e:
            logger.error(f"Failed to auto-initialize MPU6050: {e}")
            self.mpu6050_controller = None
        
        # Initialize ultrasonic sensor immediately (independent of other hardware)
        try:
            self.ultrasonic_controller = UltrasonicController(trigger_pin=27, echo_pin=17)
            ultrasonic_init_success = self.ultrasonic_controller.initialize()
            if ultrasonic_init_success:
                logger.info("Ultrasonic sensor auto-initialized successfully")
                # Create ultrasonic plugin for semantic kernel functions
                self.ultrasonic_plugin = UltrasonicSensorPlugin(self.ultrasonic_controller)
            else:
                logger.warning("Ultrasonic sensor auto-initialization failed")
                self.ultrasonic_controller = None
        except Exception as e:
            logger.error(f"Failed to auto-initialize ultrasonic sensor: {e}")
            self.ultrasonic_controller = None
    
    async def initialize_mpu6050_async(self) -> bool:
        """
        Initialize MPU6050 sensor asynchronously (for use when event loop is already running)
        
        Returns:
            bool: Success status
        """
        if self.mpu6050_controller and self.mpu6050_controller.initialized:
            return True
            
        try:
            if not self.mpu6050_controller:
                self.mpu6050_controller = MPU6050Controller()
                
            mpu6050_init_success = await self.mpu6050_controller.initialize()
            if mpu6050_init_success:
                logger.info("MPU6050 gyroscope/accelerometer initialized successfully (async)")
                return True
            else:
                logger.warning("MPU6050 async initialization failed")
                return False
        except Exception as e:
            logger.error(f"Failed to initialize MPU6050 async: {e}")
            return False
        
    async def initialize(self, motor_config: dict, camera_servo_config: dict,
                         arm_gripper_servo_config: dict,
                         servo_min_pulse: int, servo_max_pulse: int,
                         servo_min_angle: int, servo_max_angle: int,
                         servo_movement_limits: dict,
                         pca9685_address: int, pca9685_frequency: int) -> bool:
        """Initialize the agent with movement controller and Semantic Kernel."""
        try:
            # Validate required configurations
            if not motor_config:
                raise ValueError("Motor configuration is required")
            if not camera_servo_config:
                raise ValueError("Camera servo configuration is required")
            if not arm_gripper_servo_config:
                raise ValueError("Arm gripper servo configuration is required")
            if not servo_movement_limits:
                raise ValueError("Servo movement limits configuration is required")
                
            # Initialize movement controller with PCA9685 configuration
            self.movement_controller = MovementController(
                motor_config=motor_config,
                pca9685_address=pca9685_address,
                pca9685_frequency=pca9685_frequency
            )
            
            # Initialize camera pan-tilt controller for servo control
            self.camera_pan_tilt_controller = CameraPanTiltController(
                servo_config=camera_servo_config,
                servo_min_pulse=servo_min_pulse,
                servo_max_pulse=servo_max_pulse,
                servo_min_angle=servo_min_angle,
                servo_max_angle=servo_max_angle,
                servo_movement_limits=servo_movement_limits,
                pca9685_address=pca9685_address,
                pca9685_frequency=pca9685_frequency
            )
            
            # Initialize camera controller for frame capture (uses config defaults)
            self.camera_controller = CameraController()
            
            # Initialize arm and gripper controller
            self.arm_gripper_controller = ArmGripperController(
                servo_config=arm_gripper_servo_config,
                servo_min_pulse=servo_min_pulse,
                servo_max_pulse=servo_max_pulse,
                servo_min_angle=servo_min_angle,
                servo_max_angle=servo_max_angle,
                servo_movement_limits=servo_movement_limits,
                pca9685_address=pca9685_address,
                pca9685_frequency=pca9685_frequency
            )
            
            # Note: Ultrasonic sensor already initialized in constructor for immediate availability
            if not (self.ultrasonic_controller and self.ultrasonic_controller.initialized):
                logger.warning("Ultrasonic sensor not available - distance sensing will be limited")
            
            # Initialize Semantic Kernel
            self.kernel = sk.Kernel()
            
            # Initialize Prompt Agent for command analysis
            prompt_agent_config = {
                "azure_openai_api_key": self.config.get("azure_openai_api_key"),
                "azure_openai_endpoint": self.config.get("azure_openai_endpoint"),
                "azure_openai_deployment_name": self.config.get("azure_openai_deployment_name", "gpt-4o-mini"),
                "azure_openai_api_version": self.config.get("azure_openai_api_version", "2024-02-15-preview"),
            }
            self.prompt_agent = PromptAgent(**prompt_agent_config)
            prompt_init_success = await self.prompt_agent.initialize()
            if prompt_init_success:
                logger.info("Prompt Agent initialized successfully for command analysis")
            else:
                logger.warning("Prompt Agent initialization failed - command analysis will be limited")
                self.prompt_agent = None
            
            # Azure OpenAI configuration
            chat_completion = AzureChatCompletion(
                deployment_name=self.config.get("azure_openai_deployment_name", "gpt-4"),
                endpoint=self.config.get("azure_openai_endpoint"),
                api_key=self.config.get("azure_openai_api_key"),
                api_version=self.config.get("azure_openai_api_version", "2024-02-15-preview"),
                service_id="azure_chat"
            )
            logger.info(f"Agent initialized with Azure OpenAI deployment: {self.config.get('azure_openai_deployment_name')}")
            
            self.kernel.add_service(chat_completion)
            
            # Create movement, camera, object detection, robot alignment, ultrasonic sensor, and arm gripper plugins
            self.movement_plugin = MovementControlPlugin(self.movement_controller)
            self.camera_plugin = CameraPanTiltControlPlugin(self.camera_pan_tilt_controller)
            self.object_detection_plugin = ObjectDetectionPlugin(
                camera_controller=self.camera_controller,
                camera_pan_tilt_controller=self.camera_pan_tilt_controller
            )
            self.robot_alignment_plugin = RobotAlignmentPlugin(
                camera_controller=self.camera_pan_tilt_controller,
                movement_controller=self.movement_controller
            )
            self.ultrasonic_plugin = UltrasonicSensorPlugin(self.ultrasonic_controller)
            self.arm_gripper_plugin = ArmGripperControlPlugin(self.arm_gripper_controller, self.movement_controller)
            self.orchestrator_plugin = OrchestratorPlugin(
                orchestrator_url=ORCHESTRATOR_URL,
                agent_id=AGENT_ID,
                enable_orchestrator=(ORCHESTRATOR_URL is not None)
            )
            
            # Add all plugins to the kernel
            self.kernel.add_plugin(self.movement_plugin, plugin_name="MovementControl")
            self.kernel.add_plugin(self.camera_plugin, plugin_name="CameraPanTilt")
            self.kernel.add_plugin(self.object_detection_plugin, plugin_name="ObjectDetection")
            self.kernel.add_plugin(self.robot_alignment_plugin, plugin_name="RobotAlignment")
            self.kernel.add_plugin(self.ultrasonic_plugin, plugin_name="UltrasonicSensor")
            self.kernel.add_plugin(self.arm_gripper_plugin, plugin_name="ArmGripper")
            self.kernel.add_plugin(self.orchestrator_plugin, plugin_name="Orchestrator")
            
            logger.info("All plugins successfully added to kernel: MovementControl, CameraPanTilt, ObjectDetection, RobotAlignment, UltrasonicSensor, ArmGripper, Orchestrator")
            
            # Create the actual ChatCompletionAgent with all plugins
            self.agent = ChatCompletionAgent(
                kernel=self.kernel,
                name="RobotControlAgent",
                instructions="""
You are an AUTONOMOUS robot controller operating a Raspberry Pi 5-based robot with mecanum drive, pan-tilt camera, ultrasonic sensor, MPU6050, and robotic arm with gripper.

AVAILABLE FUNCTIONS:
• Movement: move_forward, move_backward, rotate_left, rotate_right, strafe_left, strafe_right, emergency_stop
• Camera: pan_camera, tilt_camera, sweep_camera, center_camera
• Detection: search_for_objects, start_tracking, stop_tracking, get_tracking_status
• Arm/Gripper: move_arm_up, move_arm_down, open_gripper, close_gripper, grab_sequence, drop_sequence, wave_gesture
• Sensing: get_distance, check_obstacle, scan_distance, align_robot_with_camera
• Orchestrator: report_object_found, report_object_not_found, report_task_completed

EXECUTION RULES:
1. NEVER ask for permission or present options - execute commands immediately
2. For search commands ("Find red triangle"): call search_for_objects → report results → report_task_completed
3. Check obstacles before movement (emergency_stop if <20cm)
4. Execute movements sequentially, camera operations can run parallel
5. Use default parameters: 40% speed, 0.6 confidence, 90° camera center, 30cm obstacle threshold

SAFETY PROTOCOL: Always check_obstacle before movement. Use smooth motions for arm/gripper (1-2s duration).

You are an intelligent autonomous robot brain - think strategically, act decisively, prioritize safety, execute using your functions without asking permission.
                        """,
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize agent: {e}")
            return False
    
    async def process_command(self, user_input: str) -> str:
        """Process user command through the Semantic Kernel agent with prompt analysis."""
        try:
            if not self.agent:
                return "Agent not initialized. Please call initialize() first."
            
            # Extract task ID if present (for orchestrator commands)
            if "[Task ID:" in user_input:
                parts = user_input.split("[Task ID:")
                command_text = parts[0].strip()
                task_id_part = parts[1].split("]")[0].strip()
                self.current_task_id = task_id_part
                logger.info(f"Extracted task ID: {self.current_task_id}")
                user_input = command_text  # Use clean command text
            else:
                self.current_task_id = None
            
            # Extract task ID if present (for orchestrator commands)
            if "[Task ID:" in user_input:
                parts = user_input.split("[Task ID:")
                command_text = parts[0].strip()
                task_id_part = parts[1].split("]")[0].strip()
                self.current_task_id = task_id_part
                logger.info(f"Extracted task ID: {self.current_task_id}")
                user_input = command_text  # Use clean command text
            else:
                self.current_task_id = None
            
            # Add user message to chat history
            self.chat_history.add_user_message(user_input)
            # Step 1: Analyze the command using the prompt agent
            command_analysis = None
            analyzed_prompt = user_input  # Default to original input
            
            if self.prompt_agent:
                try:
                    command_analysis = await self.prompt_agent.get_command_analysis(user_input)
                    logger.info(f"Analyzing command: '{user_input}' - command analysis: {command_analysis}")
                    
                    if command_analysis.get("success", False):
                        command_type = command_analysis.get("command_type", CommandType.UNKNOWN.value)
                        target_object = command_analysis.get("target_object", "unknown")
                        confidence = command_analysis.get("confidence", 0.0)
                        
                        logger.info(f"Command analysis result - Type: {command_type}, Target: {target_object}, Confidence: {confidence}")
                        
                        # Use the analyzed prompt if available and command is recognized
                        if command_type != CommandType.UNKNOWN.value and "agent_prompt" in command_analysis:
                            analyzed_prompt = command_analysis["agent_prompt"]
                            logger.info(f"Using analyzed prompt for execution: '{analyzed_prompt[:100]}...'")
                        else:
                            logger.info("Command type unknown or no agent prompt available, using original input")
                    else:
                        logger.warning(f"Command analysis failed: {command_analysis.get('error', 'Unknown error')}")
                        
                except Exception as e:
                    logger.error(f"Error during command analysis: {e}")
                    # Continue with original input if analysis fails
            else:
                logger.warning("Prompt agent not available - proceeding with original command")

            # Step 2: Process the command (either analyzed prompt or original input)
            # Add analyzed prompt to chat history
            # self.chat_history.add_user_message(analyzed_prompt)
            self.chat_history.add_user_message(user_input)
            
            response_parts = []
            async for message in self.agent.invoke(self.chat_history, kernel=self.kernel):
                response_parts.append(str(message))
            
            # Combine all response parts
            response = "\n".join(response_parts) if response_parts else "No response received"
            
            # Add agent response to history for context
            self.chat_history.add_assistant_message(response)
            
            # Enhanced logging with analysis information
            if command_analysis and command_analysis.get("success", False):
                logger.info(f"User: {user_input} [Type: {command_analysis.get('command_type')}, Target: {command_analysis.get('target_object')}]")
            else:
                logger.info(f"User: {user_input} [Analysis: Failed/Unavailable]")
            
            logger.info(f"Agent: {response}")
            
            # Include analysis information in response if available
            if command_analysis and command_analysis.get("success", False):
                analysis_summary = f"\n\n[Command Analysis: Type={command_analysis.get('command_type')}, Target={command_analysis.get('target_object')}, Confidence={command_analysis.get('confidence', 0.0):.2f}]"
                response += analysis_summary
            
            return response
            
        except Exception as e:
            logger.error(f"Error processing command: {e}")
            return f"Sorry, I encountered an error processing your request: {e}"
    
    # Ultrasonic Sensor Semantic Functions
    async def get_distance(self, unit: str = "cm") -> str:
        """Get current distance reading from ultrasonic sensor"""
        if self.ultrasonic_plugin:
            return await self.ultrasonic_plugin.get_distance(unit)
        return "Ultrasonic sensor not available"
    
    async def check_obstacle(self, threshold_cm: float = 30.0) -> str:
        """Check if there's an obstacle within specified distance"""
        if self.ultrasonic_plugin:
            return await self.ultrasonic_plugin.check_obstacle(threshold_cm)
        return "Ultrasonic sensor not available"
    
    async def scan_distance(self, samples: int = 5, delay_ms: int = 100) -> str:
        """Perform multiple distance measurements and return statistics"""
        if self.ultrasonic_plugin:
            return await self.ultrasonic_plugin.scan_distance(samples, delay_ms)
        return "Ultrasonic sensor not available"
    
    def get_sensor_status(self) -> str:
        """Get ultrasonic sensor status and statistics"""
        if self.ultrasonic_plugin:
            return self.ultrasonic_plugin.get_sensor_status()
        return "Ultrasonic sensor not available"
    
    async def test_sensor(self) -> str:
        """Test ultrasonic sensor functionality"""
        if self.ultrasonic_plugin:
            return await self.ultrasonic_plugin.test_sensor()
        return "Ultrasonic sensor not available"
    
    def cleanup(self):
        """Clean up resources."""
        if self.movement_controller:
            self.movement_controller.cleanup()
        if self.camera_pan_tilt_controller:
            self.camera_pan_tilt_controller.cleanup()
        if self.camera_controller:
            self.camera_controller.cleanup()
        if self.mpu6050_controller:
            self.mpu6050_controller.cleanup()
        if self.ultrasonic_controller:
            self.ultrasonic_controller.cleanup()
        if self.ultrasonic_plugin:
            self.ultrasonic_plugin.cleanup()
        if self.object_detection_plugin:
            self.object_detection_plugin.cleanup()
        if self.arm_gripper_controller:
            self.arm_gripper_controller.cleanup()
        if self.arm_gripper_plugin:
            self.arm_gripper_plugin.cleanup()
        if self.prompt_agent:
            self.prompt_agent.cleanup()

    def get_current_task_id(self) -> Optional[str]:
        """Get the current task ID for orchestrator communication."""
        return self.current_task_id

