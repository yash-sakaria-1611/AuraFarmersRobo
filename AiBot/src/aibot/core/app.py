#!/usr/bin/env python3
"""
AI Bot Control Application
Main application entry point for the Azure OpenAI powered robot control.
Enhanced with orchestrator communication.
"""

import asyncio
import logging
import sys
import uuid
from typing import Optional

from .config import ConfigManager
from .colored_logging import setup_colored_logging, setup_module_specific_logging, create_system_logger
from .colored_logging import setup_colored_logging, setup_module_specific_logging, create_system_logger
from ..agents.aibot_agent import AIBotAgent
from ..communication.orchestrator_client import OrchestratorClient


def setup_logging(config_manager: ConfigManager) -> None:
    """Set up colored logging configuration."""
    """Set up colored logging configuration."""
    config = config_manager.get_config()
    
    # Set up colored logging for the entire application
    setup_colored_logging(config.log_level, use_colors=True)
    
    # Set up module-specific colored logging
    setup_module_specific_logging(config.log_level)
    
    # Set up colored logging for the entire application
    setup_colored_logging(config.log_level, use_colors=True)
    
    # Set up module-specific colored logging
    setup_module_specific_logging(config.log_level)


class BotControlApp:
    """Main bot control application with orchestrator communication."""
    
    def __init__(self, config_manager: Optional[ConfigManager] = None):
        """Initialize the bot control application."""
        self.config_manager = config_manager or ConfigManager()
        self.agent: Optional[AIBotAgent] = None
        self.orchestrator_client: Optional[OrchestratorClient] = None
        self.logger = create_system_logger(__name__)  # Use colored system logger
        self.logger = create_system_logger(__name__)  # Use colored system logger
        self.agent_id = f"rpi_bot_{uuid.uuid4().hex[:8]}"
        self.is_interactive_mode = True
        
        # Set up logging
        setup_logging(self.config_manager)
        
    async def initialize(self) -> bool:
        """Initialize the application."""
        try:
            # Validate configuration
            if not self.config_manager.validate_config():
                self.logger.error("Configuration validation failed")
                return False
            
            config = self.config_manager.get_config()
            
            # Creating the agent
            self.agent = AIBotAgent(
                azure_openai_api_key=config.azure_openai_api_key,
                azure_openai_endpoint=config.azure_openai_endpoint,
                azure_openai_api_version=config.azure_openai_api_version,
                azure_openai_deployment_name=config.azure_openai_deployment_name
            )
            
            # Initialize the agent with all configurations
            if not await self.agent.initialize(
                motor_config=config.motor_config,
                camera_servo_config=config.camera_servo_config,
                arm_gripper_servo_config=config.arm_gripper_servo_config,
                servo_min_pulse=config.servo_min_pulse,
                servo_max_pulse=config.servo_max_pulse,
                servo_min_angle=config.servo_min_angle,
                servo_max_angle=config.servo_max_angle,
                servo_movement_limits=config.servo_movement_limits,
                pca9685_address=config.pca9685_address,
                pca9685_frequency=config.pca9685_frequency
            ):
                self.logger.error("Failed to initialize agent")
                return False
            
            # Initialize orchestrator client if URL is provided
            self.logger.info(f"Checking orchestrator URL: {config.orchestrator_url}")
            if config.orchestrator_url:
                self.logger.info(f"Creating orchestrator client for URL: {config.orchestrator_url}")
                self.orchestrator_client = OrchestratorClient(
                    orchestrator_url=config.orchestrator_url,
                    agent_id=config.agent_id or self.agent_id,
                    max_reconnect_attempts=config.max_reconnect_attempts,
                    reconnect_delay=config.reconnect_delay,
                    ping_interval=config.websocket_ping_interval,
                    ping_timeout=config.websocket_ping_timeout,
                    close_timeout=config.websocket_close_timeout
                )
                
                # Register message handlers
                self.setup_orchestrator_handlers()
                
                # Connect to orchestrator
                self.logger.info("Attempting to connect to orchestrator...")
                if await self.orchestrator_client.connect():
                    self.logger.info("Connected to orchestrator")
                    self.is_interactive_mode = False  # Disable interactive mode when connected to orchestrator
                else:
                    self.logger.warning("Failed to connect to orchestrator, running in standalone mode")
            else:
                self.logger.info("No orchestrator URL configured, running in interactive mode")
            
            self.logger.info("Application initialized successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to initialize application: {e}")
            return False
    
    def print_welcome(self) -> None:
        """Print welcome message and usage instructions."""
        config = self.config_manager.get_config()
        
        print("🤖 AiBot - Intelligent Robot Control Agent")
        print("=" * 50)
        
        if config.orchestrator_url:
            print(f"🌐 Orchestrator Mode: {config.orchestrator_url}")
            print(f"🆔 Agent ID: {config.agent_id or self.agent_id}")
        else:
            print("💻 Interactive Mode")
            print("Commands you can try:")
            
            print("🚗 Movement Commands:")
            print("- 'move forward' or 'go ahead'")
            print("- 'move backward' or 'go back'")
            print("- 'turn left' or 'turn right'")
            print("- 'strafe left' or 'strafe right'")
            print("- 'stop robot' or 'stop moving'")
            print("- 'movement status' or 'are you moving?'")
            
            print("ℹ️  Other:")
            print("- 'help' for more information")
            print("- 'quit' or 'exit' to stop")
        
        print("=" * 50)
    
    async def run_interactive_loop(self) -> None:
        """Run the interactive command loop."""
        print("✅ Agent initialized successfully!")
        print("\nType your commands below:")
        
        while True:
            try:
                user_input = input("\n🔹 You: ").strip()
                
                if user_input.lower() in ['quit', 'exit', 'q', 'bye']:
                    print("👋 Goodbye!")
                    break
                
                if user_input.lower() in ['help', 'h']:
                    self.print_help()
                    continue
                
                if not user_input:
                    continue
                
                print("🤔 Processing...")
                response = await self.agent.process_command(user_input)
                print(f"🤖 Agent: {response}")
                
            except KeyboardInterrupt:
                print("\n👋 Goodbye!")
                break
            except Exception as e:
                self.logger.error(f"Error in interactive loop: {e}")
                print(f"❌ Error: {e}")
    
    def print_help(self) -> None:
        """Print help information."""
        help_text = """
        🔧 LED Control Commands:
        • "turn on the LED" - Turn the LED on
        • "turn off the LED" - Turn the LED off
        • "LED status" - Check current LED status
        • "switch on the light" - Alternative turn on command
        • "switch off the light" - Alternative turn off command
        
        🚗 Movement Commands (1 second duration each):
        • "move forward" or "go ahead" - Move forward
        • "move backward" or "go back" - Move backward  
        • "turn left" - Turn left
        • "turn right" - Turn right
        • "strafe left" - Move sideways left (mecanum wheels)
        • "strafe right" - Move sideways right (mecanum wheels)
        • "stop robot" or "stop moving" - Stop all movement
        • "movement status" - Check if robot is moving
        
        💬 Other Commands:
        • "help" - Show this help message
        • "quit" or "exit" - Exit the application

        🎯 Tips:
        • Use natural language - the AI understands various phrasings
        • Movement commands automatically stop after 1 second for safety
        • The AI will respond conversationally for other topics
        """
        print(help_text)
    
    async def run(self) -> None:
        """Run the main application."""
        self.print_welcome()
        
        try:
            if not await self.initialize():
                print("❌ Failed to initialize agent. Please check Azure OpenAI configuration:")
                print("   - AZURE_OPENAI_API_KEY is set")
                print("   - AZURE_OPENAI_ENDPOINT is set") 
                print("   - AZURE_OPENAI_DEPLOYMENT_NAME is correct")
                return
            
            # Start periodic status updates if connected to orchestrator
            if self.orchestrator_client and self.orchestrator_client.is_connected:
                asyncio.create_task(self.send_periodic_status())
                print("🌐 Connected to orchestrator - running in orchestrator mode")
                print("   Agent will respond to orchestrator commands")
                
                # In orchestrator mode, just wait for commands
                await self.run_orchestrator_mode()
            else:
                # Run in interactive mode
                await self.run_interactive_loop()
            
        finally:
            await self.cleanup()
    
    async def run_orchestrator_mode(self):
        """Run in orchestrator mode - wait for commands."""
        print("🔄 Agent is running and listening for orchestrator commands...")
        print("   Press Ctrl+C to stop")
        
        try:
            # Keep the application running while connected to orchestrator
            while (self.orchestrator_client and 
                   self.orchestrator_client.is_connected and
                   self.orchestrator_client.should_reconnect):
                await asyncio.sleep(1)
                
        except KeyboardInterrupt:
            print("\n👋 Shutting down agent...")
        except Exception as e:
            self.logger.error(f"Error in orchestrator mode: {e}")
            print(f"❌ Error in orchestrator mode: {e}")
    
    async def cleanup(self) -> None:
        """Clean up application resources."""
        self.logger.info("Starting application cleanup...")
        
        # Disconnect from orchestrator
        if self.orchestrator_client:
            await self.orchestrator_client.disconnect()
        
        # Clean up agent
        if self.agent:
            self.agent.cleanup()
        
        self.logger.info("Application cleanup completed")
    
    def setup_orchestrator_handlers(self):
        """Setup message handlers for orchestrator communication."""
        if not self.orchestrator_client:
            return
        
        self.orchestrator_client.register_handler("welcome", self.handle_orchestrator_welcome)
        self.orchestrator_client.register_handler("command", self.handle_orchestrator_command)
        self.orchestrator_client.register_handler("manual_command", self.handle_orchestrator_manual_command)
        self.orchestrator_client.register_handler("query", self.handle_orchestrator_query)
        self.logger.info("Orchestrator message handlers registered")
    
    async def handle_orchestrator_welcome(self, message: dict):
        """Handle welcome message from orchestrator."""
        try:
            self.logger.info(f"Received welcome message: {message}")
            if self.orchestrator_client:
                await self.orchestrator_client.send_status_update("Agent initialized and ready")
        except Exception as e:
            self.logger.error(f"Error handling welcome message: {e}")
    
    async def handle_orchestrator_command(self, data: dict):
        """Handle command from orchestrator."""
        try:
            self.logger.info(f"Received command data: {data}")
            
            # Initialize variables
            action = None
            target = {}
            request_id = None
            command = None
            
            # Extract command information from the data structure
            # Support both old payload format and new direct format
            if "payload" in data:
                # Old format with payload wrapper
                request_id = data.get("payload", {}).get("request_id")
                command = data.get("payload", {}).get("command")
            else:
                # New format - direct fields
                request_id = data.get("task_id") or data.get("request_id")
                
                # Build command from action and target
                action = data.get("action")
                target = data.get("target", {})
                
                if action == "search" and target:
                    shape = target.get("shape", "")
                    color = target.get("color", "")
                    description = target.get("description", "")
                    
                    if description:
                        command = f"search for {description}"
                    elif shape and color:
                        command = f"Search for a {color} {shape}"
                    elif shape:
                        command = f"Search for a {shape}"
                    elif color:
                        command = f"Search for something {color}"
                    else:
                        command = "Search for objects"
                else:
                    # Fallback - try to construct command from available data
                    command = data.get("command") or (f"Execute {action}" if action else None)
            
            self.logger.info(f"Received command from orchestrator: {command}")
            
            # Process command through agent
            if self.agent and command:
                # Add task context to the command if it's from orchestrator
                if action and target and request_id:
                    enhanced_command = f"{command} [Task ID: {request_id}]"
                    response = await self.agent.process_command(enhanced_command)
                else:
                    response = await self.agent.process_command(command)
                
                # Get LED status for response data (if available)
                led_status = "unknown"
                if hasattr(self.agent, 'led_controller') and self.agent.led_controller:
                    led_status = self.agent.led_controller.get_status()
                
                # Send response back to orchestrator
                if self.orchestrator_client:
                    await self.orchestrator_client.send_command_response(
                        request_id=request_id,
                        success=True,
                        response=response,
                        data={
                            "led_status": led_status,
                            "agent_id": self.agent_id,
                            "task_id": request_id,
                            "action_completed": action if action else "command"
                        }
                    )
            else:
                error_msg = "Agent not initialized" if not self.agent else "No valid command found"
                self.logger.error(error_msg)
                if self.orchestrator_client:
                    await self.orchestrator_client.send_command_response(
                        request_id=request_id,
                        success=False,
                        error=error_msg
                    )
                
        except Exception as e:
            self.logger.error(f"Error processing command: {e}")
            # Try to get request_id for error response
            try:
                if request_id is None:
                    if "payload" in data:
                        request_id = data.get("payload", {}).get("request_id")
                    else:
                        request_id = data.get("task_id") or data.get("request_id")
            except:
                pass
                
            if self.orchestrator_client:
                await self.orchestrator_client.send_command_response(
                    request_id=request_id,
                    success=False,
                    error=str(e)
                )
    
    async def handle_orchestrator_manual_command(self, data: dict):
        """Handle manual command from orchestrator."""
        try:
            self.logger.info(f"Received manual command data: {data}")
            
            # Extract command information - manual commands may have different structure
            request_id = data.get("request_id") or data.get("task_id") or data.get("id")
            command = data.get("command") or data.get("text") or data.get("message")
            
            if not command:
                self.logger.warning(f"Manual command received without valid command text: {data}")
                if self.orchestrator_client and request_id:
                    await self.orchestrator_client.send_command_response(
                        request_id=request_id,
                        success=False,
                        error="No valid command text found in manual command"
                    )
                return
            
            self.logger.info(f"Processing manual command: {command}")
            
            # Process command through agent
            if self.agent:
                # Add manual command context
                enhanced_command = f"{command} [Manual Command: {request_id or 'no-id'}]"
                response = await self.agent.process_command(enhanced_command)
                
                # Get LED status for response data (if available)
                led_status = "unknown"
                if hasattr(self.agent, 'led_controller') and self.agent.led_controller:
                    led_status = self.agent.led_controller.get_status()
                
                # Send response back to orchestrator
                if self.orchestrator_client and request_id:
                    await self.orchestrator_client.send_command_response(
                        request_id=request_id,
                        success=True,
                        response=response,
                        data={
                            "led_status": led_status,
                            "agent_id": self.agent_id,
                            "command_type": "manual",
                            "original_command": command
                        }
                    )
                elif self.orchestrator_client:
                    # Send status update if no request_id
                    await self.orchestrator_client.send_status_update(
                        led_status=led_status,
                        additional_data={
                            "last_manual_command": command,
                            "response": response
                        }
                    )
            else:
                error_msg = "Agent not initialized"
                self.logger.error(error_msg)
                if self.orchestrator_client and request_id:
                    await self.orchestrator_client.send_command_response(
                        request_id=request_id,
                        success=False,
                        error=error_msg
                    )
                
        except Exception as e:
            self.logger.error(f"Error processing manual command: {e}")
            # Try to get request_id for error response
            request_id = None
            try:
                request_id = data.get("request_id") or data.get("task_id") or data.get("id")
            except:
                pass
                
            if self.orchestrator_client and request_id:
                await self.orchestrator_client.send_command_response(
                    request_id=request_id,
                    success=False,
                    error=str(e)
                )
    
    async def handle_orchestrator_query(self, data: dict):
        """Handle query from orchestrator."""
        try:
            request_id = data.get("payload", {}).get("request_id")
            query_type = data.get("payload", {}).get("query_type")
            
            response_data = {}
            
            if query_type == "status":
                # Get LED status
                led_status = "unknown"
                if self.agent and hasattr(self.agent, 'led_controller') and self.agent.led_controller:
                    led_status = self.agent.led_controller.get_status()
                
                response_data = {
                    "led_status": led_status,
                    "agent_status": "active",
                    "capabilities": ["led_control", "movement_control", "status_monitoring", "natural_language_processing"],
                    "agent_id": self.agent_id
                }
            elif query_type == "capabilities":
                response_data = {
                    "capabilities": ["led_control", "movement_control", "status_monitoring", "natural_language_processing"],
                    "agent_type": "rpi_bot_controller",
                    "version": "1.0.0"
                }
            elif query_type == "stats":
                stats = self.orchestrator_client.get_stats() if self.orchestrator_client else {}
                response_data = {
                    "connection_stats": stats,
                    "agent_id": self.agent_id
                }
            
            if self.orchestrator_client:
                await self.orchestrator_client.send_command_response(
                    request_id=request_id,
                    success=True,
                    data=response_data
                )
                
        except Exception as e:
            self.logger.error(f"Error handling orchestrator query: {e}")
            if self.orchestrator_client:
                await self.orchestrator_client.send_command_response(
                    request_id=request_id,
                    success=False,
                    error=str(e)
                )
    
    async def send_periodic_status(self):
        """Send periodic status updates to orchestrator."""
        while self.orchestrator_client and self.orchestrator_client.is_connected:
            try:
                led_status = "unknown"
                additional_data = {}
                
                if self.agent and hasattr(self.agent, 'led_controller') and self.agent.led_controller:
                    led_status = self.agent.led_controller.get_status()
                
                # Add system information
                additional_data = {
                    "agent_id": self.agent_id,
                    "mode": "orchestrator" if not self.is_interactive_mode else "interactive",
                    "timestamp": asyncio.get_event_loop().time()
                }
                
                await self.orchestrator_client.send_status_update(led_status, additional_data)
                await asyncio.sleep(60)  # Send status every 60 seconds
                
            except Exception as e:
                self.logger.error(f"Error sending periodic status: {e}")
                await asyncio.sleep(60)

async def main() -> None:
    """Main entry point."""
    app = BotControlApp()
    await app.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n👋 Program terminated by user")
    except Exception as e:
        logging.error(f"Fatal error: {e}")
        sys.exit(1)
