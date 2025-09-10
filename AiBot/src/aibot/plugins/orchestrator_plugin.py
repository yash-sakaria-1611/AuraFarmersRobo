import os
import asyncio
import websockets
import datetime
import logging
import json
from semantic_kernel.functions import kernel_function

# Initialize logger
logger = logging.getLogger("robot_client")
logger.setLevel(logging.DEBUG)

class OrchestratorPlugin():
    
    def __init__(self, orchestrator_url=None, agent_id=None, enable_orchestrator=True):
        """
        Initialize orchestrator plugin
        
        Args:
            orchestrator_url: URL for orchestrator connection (None disables orchestrator functions)
            agent_id: Agent ID for orchestrator communication
            enable_orchestrator: Whether orchestrator functions are enabled
        """
        self.orchestrator_url = orchestrator_url
        self.agent_id = agent_id or os.environ.get("agent_id", "robot1")
        self.enable_orchestrator = enable_orchestrator and (orchestrator_url is not None)
        
        if self.enable_orchestrator:
            logger.info(f"Orchestrator plugin enabled with URL: {self.orchestrator_url}")
        else:
            logger.info("Orchestrator plugin disabled - running in interactive mode")

    @kernel_function(description="When you need help for next task, call this function to get the next task from the orchestrator",
                     name="get_next_task")
    async def call_orchestrator(self, request: str, agent_id: str | None = None, orchestrator_url: str | None = None, timeout: float = 15.0) -> str:
        """
        Sends the provided request to the orchestrator and returns the reply.
        Parameters:
            request: The message to send to the orchestrator.
            agent_id: Optional override for the robot id. Defaults to agent_id.
            orchestrator_url: Optional override for the orchestrator websocket url. Defaults to configured URL.
            timeout: Timeout in seconds for the whole request-response roundtrip.
        Returns:
            The orchestrator's reply as a string. If an error occurs, returns a message starting with "ERROR:".
        """
        # Check if orchestrator is enabled
        if not self.enable_orchestrator:
            return "ERROR: Orchestrator functions are disabled in interactive mode. Use direct commands instead."
        
        rid = agent_id or self.agent_id
        url = orchestrator_url or self.orchestrator_url
        
        if not url:
            return "ERROR: No orchestrator URL configured. Cannot connect to orchestrator."

        logger.debug(f"call_orchestrator invoked with request: '{request}'")
        logger.debug(f"Robot ID: {rid}, URL: {url}, Timeout: {timeout}s")

        if not url.startswith(("ws://", "wss://")):
            error_msg = f"ERROR: Invalid orchestrator URL '{url}'. Must start with ws:// or wss://"
            logger.error(f"URL validation failed: {error_msg}")
            return error_msg

        # Create registration message in the expected JSON format
        registration_message = {
            "agent_id": rid,
            "capabilities": ["search", "pick", "drop", "ai_processing"],
            "status": "idle",
            "request": request
        }

        async def _roundtrip():
            logger.debug(f"Connecting to WebSocket at {url}")
            async with websockets.connect(url) as websocket:
                message = json.dumps(registration_message)
                message = json.dumps(registration_message)
                logger.debug(f"Sending message: '{message}'")
                await websocket.send(message)
                logger.debug(f"Waiting for reply...")
                reply = await websocket.recv()
                logger.debug(f"Received reply: '{reply}'")
                return str(reply)

        try:
            result = await asyncio.wait_for(_roundtrip(), timeout=timeout)
            logger.debug(f"call_orchestrator returning: '{result}'")
            return result
        except asyncio.TimeoutError:
            error_msg = "ERROR: Orchestrator timed out waiting for response"
            logger.warning(f"Timeout occurred: {error_msg}")
            return error_msg
        except Exception as e:
            error_msg = f"ERROR: {e}"
            logger.error(f"Exception occurred: {error_msg}")
            return error_msg

    @kernel_function(description="Report that an object has been found during search",
                     name="report_object_found")
    async def report_object_found(self, shape: str, color: str, location: str, task_id: str | None = None, agent_id: str | None = None, orchestrator_url: str | None = None, timeout: float = 15.0) -> str:
        """Reports to the orchestrator that an object has been found."""
        ##TODO: Implement report_object_found functionality
        pass

    @kernel_function(description="Report that an object was not found in the searched area",
                     name="report_object_not_found")
    async def report_object_not_found(self, searched_area: str, task_id: str | None = None, agent_id: str | None = None, orchestrator_url: str | None = None, timeout: float = 15.0) -> str:
        """Reports to the orchestrator that an object was not found."""
        ##TODO: Implement report_object_not_found functionality
        pass

    @kernel_function(description="Report that a task has been completed",
                     name="report_task_completed")
    async def report_task_completed(self, task_id: str, result: str = "success", completion_time: float | None = None, agent_id: str | None = None, orchestrator_url: str | None = None, timeout: float = 15.0) -> str:
        """Reports to the orchestrator that a task has been completed."""
        ##TODO: Implement report_task_completed functionality
        pass

    @kernel_function(description="Report an error that occurred during task execution",
                     name="report_error")
    async def report_error(self, error_message: str, error_type: str = "general", task_id: str | None = None, agent_id: str | None = None, orchestrator_url: str | None = None, timeout: float = 15.0) -> str:
        """Reports an error to the orchestrator."""
        ##TODO: Implement report_error functionality
        pass

    async def _send_message(self, message: dict, url: str, timeout: float) -> str:
        """Internal method to send a message to the orchestrator via WebSocket."""
        ##TODO: Implement _send_message functionality
        pass
