#!/usr/bin/env python3
"""
Prompt Agent Module
Agent that takes a command as input and asks Azure AI to determine the command type.
"""

import json
import logging
import asyncio
from typing import Optional, Dict, Any
from enum import Enum

import semantic_kernel as sk
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.contents import ChatHistory
from semantic_kernel.connectors.ai.prompt_execution_settings import PromptExecutionSettings

logger = logging.getLogger(__name__)

class CommandType(Enum):
    """Enumeration of supported command types."""
    TRACK_FIND_OBJECT = "track_find_object"
    DROP_OBJECT = "drop_object"
    UNKNOWN = "unknown"

class PromptAgent:
    """Agent that analyzes commands and determines their type using Azure AI."""
    
    def __init__(self, **config):
        """Initialize the Prompt Agent."""
        self.config = config
        self.kernel: Optional[sk.Kernel] = None
        self.agent: Optional[ChatCompletionAgent] = None
        self.chat_history = ChatHistory()
        
    async def initialize(self) -> bool:
        """Initialize the agent with Azure OpenAI configuration."""
        try:
            # Initialize Semantic Kernel
            self.kernel = sk.Kernel()
            
            # Azure OpenAI configuration
            chat_completion = AzureChatCompletion(
                deployment_name=self.config.get("azure_openai_deployment_name", "gpt-4o-mini"),
                endpoint=self.config.get("azure_openai_endpoint"),
                api_key=self.config.get("azure_openai_api_key"),
                api_version=self.config.get("azure_openai_api_version", "2024-02-15-preview"),
                service_id="azure_chat"
            )
            
            logger.info(f"Prompt Agent initialized with Azure OpenAI deployment: {self.config.get('azure_openai_deployment_name')}")
            
            self.kernel.add_service(chat_completion)
            
            # Create the ChatCompletionAgent for command type analysis
            self.agent = ChatCompletionAgent(
                kernel=self.kernel,
                name="CommandTypeAnalyzer",
                instructions="""
                You are a specialized AI assistant that analyzes robot commands and provides detailed execution instructions.
                Your primary task is to classify orchestrator commands and generate comprehensive task instructions for a Raspberry Pi 5-based robot.

                ROBOT CAPABILITIES:
                - 4-wheel mecanum drive system for omnidirectional movement
                - Pan-tilt camera system with servo control
                - RPI camera for capturing images and video
                - HC-SR04 ultrasonic sensor for distance measurement
                - MPU6050 gyroscope/accelerometer for orientation
                - Object detection using Hailo NPU with YOLO models
                - Object manipulation/dropping mechanism

                COMMAND TYPES TO IDENTIFY:
                1. TRACK_FIND_OBJECT: Commands related to finding, searching, tracking, or following objects
                   - Examples: "Search for Red ball", "Find a person", "Track the car", "Look for bottle"
                   - Keywords: search, find, track, follow, look, locate, detect, identify, see, watch, observe

                2. DROP_OBJECT: Commands related to dropping, releasing, or placing objects
                   - Examples: "Drop the ball", "Release the item", "Place object down", "Let go of item"
                   - Keywords: drop, release, place, put, let go, set down, unload, discharge

                3. UNKNOWN: Commands that don't fit into above categories or are unclear

                RESPONSE FORMAT:
                You must respond with a JSON object containing:
                {
                    "command_type": "one of the enum values above",
                    "confidence": "float between 0.0 and 1.0",
                    "reasoning": "brief explanation of why this type was chosen",
                    "target_object": "the specific object mentioned in the command",
                    "agent_instructions": "detailed step-by-step instructions for the robot agent",
                    "safety_considerations": ["list", "of", "safety", "measures"],
                    "complexity": "simple|moderate|complex"
                }

                INSTRUCTION GENERATION GUIDELINES:
                For TRACK_FIND_OBJECT commands, generate detailed instructions like:
                "Your task is to track [object]. If you do not find [object] then move forward 30cm and start tracking [object] again. Keep doing this until you are able to track the [object]. Detect obstacles before and after every movement. If you encounter an obstacle, move back 20cm to avoid bumping into it, then rotate right 90 degrees and continue tracking [object]."

                For DROP_OBJECT commands, generate instructions like:
                "Your task is to drop the [object]. First, ensure you have a secure grip on the [object]. Check the drop zone is clear of obstacles. Position yourself over the target location. Activate the release mechanism to drop the [object] safely. Confirm the [object] has been released successfully."

                SAFETY PROTOCOLS:
                - Always include obstacle detection before movement
                - Include backup procedures for obstacle avoidance
                - Specify safe distances for movement and rotation
                - Include confirmation steps for object manipulation

                ANALYSIS GUIDELINES:
                - Extract the specific object name from the command
                - Generate comprehensive, executable instructions
                - Include error handling and retry logic
                - Consider safety at every step
                - Provide clear, actionable steps

                Remember: Generate precise, executable instructions that the robot control system can follow step-by-step.
                """,
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize Prompt Agent: {e}")
            return False
    
    async def analyze_command(self, command: str) -> Dict[str, Any]:
        """
        Analyze a command and determine its type using Azure AI.
        
        Args:
            command: The user command to analyze
            
        Returns:
            Dictionary containing command analysis results
        """
        try:
            if not self.agent:
                return {
                    "error": "Agent not initialized. Please call initialize() first.",
                    "command_type": CommandType.UNKNOWN.value,
                    "confidence": 0.0
                }
            
            # Create analysis prompt
            analysis_prompt = f"""
            Analyze the following orchestrator command and generate detailed execution instructions:
            
            Orchestrator Command: "{command}"
            
            Please classify this command and provide comprehensive agent instructions according to the guidelines.
            Focus on generating step-by-step executable instructions that include safety protocols and error handling.
            """
            
            # Add user message to chat history
            self.chat_history.add_user_message(analysis_prompt)
            
            response_parts = []
            async for message in self.agent.invoke(self.chat_history, kernel=self.kernel):
                response_parts.append(str(message))
            
            # Combine all response parts
            response = "\n".join(response_parts) if response_parts else "No response received"
            
            # Add agent response to history for context
            self.chat_history.add_assistant_message(response)
            
            # Parse JSON response
            try:
                # Extract JSON from response (in case there's additional text)
                import re
                json_match = re.search(r'\{.*\}', response, re.DOTALL)
                if json_match:
                    json_str = json_match.group()
                    analysis_result = json.loads(json_str)
                else:
                    # Try parsing the entire response as JSON
                    analysis_result = json.loads(response)
                
                # Validate required fields
                required_fields = ["command_type", "confidence", "reasoning", "agent_instructions"]
                for field in required_fields:
                    if field not in analysis_result:
                        raise ValueError(f"Missing required field: {field}")
                
                # Add original command for reference
                analysis_result["original_command"] = command
                analysis_result["timestamp"] = asyncio.get_event_loop().time()
                
                # Log the analysis with target object if available
                target_object = analysis_result.get("target_object", "unknown")
                logger.info(f"Command analyzed: '{command}' -> Type: {analysis_result['command_type']}, Target: {target_object}, Confidence: {analysis_result['confidence']}")
                
                return analysis_result
                
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Failed to parse agent response as JSON: {e}")
                logger.error(f"Raw response: {response}")
                
                # Return fallback analysis
                return {
                    "original_command": command,
                    "command_type": CommandType.UNKNOWN.value,
                    "confidence": 0.0,
                    "reasoning": f"Failed to parse AI response: {str(e)}",
                    "error": f"JSON parsing error: {str(e)}",
                    "raw_response": response,
                    "timestamp": asyncio.get_event_loop().time()
                }
                
        except Exception as e:
            logger.error(f"Error analyzing command '{command}': {e}")
            return {
                "original_command": command,
                "command_type": CommandType.UNKNOWN.value,
                "confidence": 0.0,
                "reasoning": "Error occurred during analysis",
                "error": str(e),
                "timestamp": asyncio.get_event_loop().time()
            }
    
    async def batch_analyze_commands(self, commands: list) -> Dict[str, Dict[str, Any]]:
        """
        Analyze multiple commands in batch.
        
        Args:
            commands: List of commands to analyze
            
        Returns:
            Dictionary mapping commands to their analysis results
        """
        results = {}
        
        for command in commands:
            try:
                analysis = await self.analyze_command(command)
                results[command] = analysis
                
                # Small delay between requests to avoid rate limiting
                await asyncio.sleep(0.1)
                
            except Exception as e:
                logger.error(f"Error analyzing command '{command}' in batch: {e}")
                results[command] = {
                    "original_command": command,
                    "command_type": CommandType.UNKNOWN.value,
                    "confidence": 0.0,
                    "reasoning": "Batch analysis error",
                    "error": str(e),
                    "timestamp": asyncio.get_event_loop().time()
                }
        
        return results
    
    async def get_command_analysis(self, command: str) -> Dict[str, Any]:
        """
        Get simplified command analysis returning object and command type for known commands.
        
        Args:
            command: The orchestrator command to analyze
            
        Returns:
            Dictionary containing object and command type for known commands
        """
        try:
            analysis = await self.analyze_command(command)
            
            if "error" in analysis:
                return {
                    "success": False,
                    "error": analysis.get('error', 'Unknown error')
                }
            
            command_type = analysis.get("command_type", CommandType.UNKNOWN.value)
            target_object = analysis.get("target_object", "unknown")
            
            # Normalize command type - handle both enum names and values
            if command_type == "TRACK_FIND_OBJECT" or command_type == CommandType.TRACK_FIND_OBJECT.value:
                command_type = CommandType.TRACK_FIND_OBJECT.value
            elif command_type == "DROP_OBJECT" or command_type == CommandType.DROP_OBJECT.value:
                command_type = CommandType.DROP_OBJECT.value
            elif command_type == "UNKNOWN" or command_type == CommandType.UNKNOWN.value:
                command_type = CommandType.UNKNOWN.value
            
            # If command is of known type, return object and command type
            if command_type != CommandType.UNKNOWN.value:
                result = {
                    "success": True,
                    "command_type": command_type,
                    "target_object": target_object,
                    "confidence": analysis.get("confidence", 0.0)
                }
                
                # Generate specific prompt for track/find object commands
                if command_type == CommandType.TRACK_FIND_OBJECT.value:
                    result["agent_prompt"] = f"Your task is to Track the {target_object} and Move towards the {target_object} with 25% speed and align your self to {target_object} before and after every movements. move towards {target_object} until {target_object} is approach at 25cm from bot. Keep you movements small to 20cm at any time and precise. And do not stop until the {target_object} is at 25 cm from you. Keep processing all the next steps until desired state is reached. There is no obstacle between you and {target_object}."
                
                # Generate specific prompt for drop object commands
                elif command_type == CommandType.DROP_OBJECT.value:
                    result["agent_prompt"] = f"Your task is to drop the {target_object}. First, ensure you have a secure grip on the {target_object}. Check the drop zone is clear of obstacles within 50cm radius. Position yourself over the target drop location with precision. Move slowly at 10% speed when approaching the drop zone. Activate the release mechanism to drop the {target_object} safely. Confirm the {target_object} has been released successfully by checking gripper status. Move back 30cm after successful drop to avoid interference with the dropped {target_object}."
                
                return result
            else:
                return {
                    "success": True,
                    "command_type": CommandType.UNKNOWN.value,
                    "target_object": "unknown",
                    "confidence": 0.0,
                    "reason": "Command type not recognized",
                    "agent_prompt": command  # Return the same command for unknown types
                }
                
        except Exception as e:
            logger.error(f"Error analyzing command '{command}': {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def get_object_and_type(self, command: str) -> tuple:
        """
        Get object and command type for known commands.
        
        Args:
            command: The orchestrator command to analyze
            
        Returns:
            Tuple of (target_object, command_type) or (None, None) if unknown/error
        """
        try:
            result = await self.get_command_analysis(command)
            
            if result.get("success", False):
                return (result.get("target_object"), result.get("command_type"))
            else:
                return (None, None)
                
        except Exception as e:
            logger.error(f"Error getting object and type for '{command}': {e}")
            return (None, None)
    
    async def get_track_prompt(self, command: str) -> str:
        """
        Get the specific tracking prompt for track/find object commands.
        
        Args:
            command: The orchestrator command to analyze
            
        Returns:
            String containing the tracking prompt with extracted object, or error message
        """
        try:
            result = await self.get_command_analysis(command)
            
            if result.get("success", False) and result.get("command_type") == CommandType.TRACK_FIND_OBJECT.value:
                return result.get("agent_prompt", "")
            elif result.get("success", False):
                return f"Command is not a track/find object type. Type: {result.get('command_type')}"
            else:
                # Return the same command for unknown types
                return result.get("agent_prompt", command)
                
        except Exception as e:
            logger.error(f"Error getting track prompt for '{command}': {e}")
            return f"Error: {str(e)}"
    
    def get_command_type_info(self, command_type: str) -> Dict[str, Any]:
        """
        Get detailed information about a command type.
        
        Args:
            command_type: The command type to get information about
            
        Returns:
            Dictionary with command type information
        """
        command_info = {
            CommandType.TRACK_FIND_OBJECT.value: {
                "description": "Object tracking, finding, and detection commands with comprehensive navigation",
                "capabilities": ["object detection", "tracking", "searching", "following", "obstacle avoidance", "systematic search patterns"],
                "examples": ["Search for Red ball", "Find a person", "Track the car", "Look for bottle"],
                "hardware": ["RPI camera", "Hailo NPU", "pan-tilt servos", "ultrasonic sensor", "mecanum wheels"],
                "safety_protocols": ["obstacle detection", "collision avoidance", "systematic movement patterns"]
            },
            CommandType.DROP_OBJECT.value: {
                "description": "Object dropping, releasing, and placement commands with safety checks",
                "capabilities": ["object release", "dropping", "placement", "grip verification", "drop zone clearing"],
                "examples": ["Drop the ball", "Release the item", "Place object down", "Let go of item"],
                "hardware": ["manipulation mechanism", "gripper", "release actuator", "position sensors"],
                "safety_protocols": ["grip verification", "drop zone checking", "controlled release"]
            },
            CommandType.UNKNOWN.value: {
                "description": "Unrecognized or ambiguous commands",
                "capabilities": ["requires clarification", "may need rephrasing"],
                "examples": ["unclear instructions", "unsupported operations"],
                "hardware": ["N/A"],
                "safety_protocols": ["request clarification"]
            }
        }
        
        return command_info.get(command_type, {
            "description": "Unknown command type",
            "capabilities": [],
            "examples": [],
            "hardware": []
        })
    
    def get_supported_command_types(self) -> Dict[str, str]:
        """
        Get all supported command types and their descriptions.
        
        Returns:
            Dictionary mapping command types to descriptions
        """
        return {cmd_type.value: self.get_command_type_info(cmd_type.value)["description"] 
                for cmd_type in CommandType}
    
    def cleanup(self):
        """Clean up resources."""
        if self.chat_history:
            self.chat_history.clear()
        logger.info("Prompt Agent cleaned up")