import sys
import os


sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../")))


import datetime
from AiBot.src.aibot.plugins.robot_task_plugin import RobotTasksPlugin
from AiBot.src.aibot.plugins.task_extraction_instructions import TASK_EXTRACTION_INSTRUCTIONS

from semantic_kernel.kernel import Kernel
from semantic_kernel.agents import ChatCompletionAgent
from semantic_kernel.contents import AuthorRole, ChatMessageContent
from semantic_kernel.contents.chat_history import ChatHistory
from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
from semantic_kernel.contents import AuthorRole, ChatMessageContent

import logging
import asyncio

logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

class TaskExtraction:
    def __init__(self, task_description: str):
        self.task_description = task_description

    async def extract_tasks(self):
        kernel = Kernel()
        service_id = "orchestrator_plugin_service"
        kernel.add_plugin(RobotTasksPlugin(), plugin_name="RobotTaskPlugin")

        deployment_name = "gpt-5-mini"
        endpoint = ""
        api_key = ""
        chat_completion_service = AzureChatCompletion(
            service_id=service_id,
            deployment_name=deployment_name,
            endpoint=endpoint,
            api_key=api_key,
        )
        kernel.add_service(chat_completion_service)
        agent = ChatCompletionAgent(
            kernel=kernel,
            name="OrchestratorAgent",
            instructions=TASK_EXTRACTION_INSTRUCTIONS
        )

        history = ChatHistory()

        now_iso = datetime.datetime.now(datetime.UTC).isoformat()
        history.add_message(ChatMessageContent(role=AuthorRole.USER, content="User Input: "+self.task_description, timestamp=now_iso))
        response_text = ""
        try:
            logger.debug(f"Extracting the tasks")
            async for response in agent.invoke(messages=str(history)):
                response_text = response.content if isinstance(response.content, str) else str(response.content)
                logger.debug(f"Agent response: '{response_text}'")
        except Exception as agent_error:
            logger.error(f"Error during agent invocation: {agent_error}")
            response_text = f"Error processing request: {agent_error}"



if __name__ == "__main__":
    task_description = """
        To open the vault of light and lore,
        Drop four shapes in order — no less, no more.
        The first is red and sharp with pride,
        The second is blue and smooth and wide.
        The third is green with corners four,
        The last is yellow, pointed like before.
        Place them all at the altar's floor.
        """

    extractor = TaskExtraction(task_description)
    asyncio.run(extractor.extract_tasks())