from dotenv import load_dotenv

from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, ChatContext
from livekit.plugins import (
    noise_cancellation,
)
from livekit.plugins import google
from prompts import AGENT_INSTRUCTION, SESSION_INSTRUCTION
from tools import get_weather, search_web, open_application, smart_browser, type_in_word, write_code_file
from mem0 import AsyncMemoryClient
import json
import logging
load_dotenv()

class Assistant(Agent):
    def __init__(self, chat_ctx=None) -> None:
        super().__init__(
            instructions=AGENT_INSTRUCTION,
            llm=google.beta.realtime.RealtimeModel(
                voice="Charon",
                temperature=0.8
            ),
            tools=[
                get_weather,
                search_web,
                open_application,
                smart_browser,
                type_in_word,
                write_code_file,
            ],
            chat_ctx=chat_ctx
        )

async def entrypoint(ctx: agents.JobContext):

    async def shutdown_hook(chat_ctx: ChatContext, mem0: AsyncMemoryClient, memory_str: str):
        logging.info("Shutting down, saving chat context to memory...")

        messages_formatted = [
        ]

        logging.info(f"Chat context messages: {chat_ctx.items}")

        for item in chat_ctx.items:

            # Skip items that don't have content (like AgentConfigUpdate, FunctionCall, etc.)
            if not hasattr(item, 'content'):
                continue

            # Skip items that aren't user or assistant messages
            if not hasattr(item, 'role') or item.role not in ['user', 'assistant']:
                continue

            content_str = ''.join(item.content) if isinstance(item.content, list) else str(item.content)

            if memory_str and memory_str in content_str:
                continue

            if item.role in ['user', 'assistant']:
                messages_formatted.append({
                    "role": item.role,
                    "content": content_str.strip()
                })

        logging.info(f"Formatted messages to add to memory: {messages_formatted}")

        if messages_formatted:  # Only save if there are messages
            await mem0.add(messages_formatted, user_id="Patrick")
            logging.info("Chat context saved to memory.")
        else:
            logging.info("No messages to save to memory.")
    session = AgentSession(

    )

    mem0 = AsyncMemoryClient()
    user_name = 'Patrick'

    results = await mem0.get_all(user_id=user_name)
    initial_ctx = ChatContext()
    memory_str = ''

    if results:
        memories = [
            {
                "memory": result["memory"],
                "updated_at": result["updated_at"]
            }
            for result in results
        ]
        memory_str = json.dumps(memories)
        logging.info(f"Memories: {memory_str}")
        initial_ctx.add_message(
            role="assistant",
            content=f"The user's name is {user_name}, and this is relevant context about him {memory_str}",
        )

    await session.start(
        room=ctx.room,
        agent=Assistant(chat_ctx=initial_ctx),
        room_input_options=RoomInputOptions(
            # LiveKit Cloud enhanced noise cancellation
            # - If self-hosting, omit this parameter
            # - For telephony applications, use 'BVCTelephony' for best results
            video_enabled=True,
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    await ctx.connect()

    await session.generate_reply(
        instructions=SESSION_INSTRUCTION,
        
    )

    import asyncio
    ctx.add_shutdown_callback(
        lambda: asyncio.create_task(shutdown_hook(session._agent.chat_ctx, mem0, memory_str))
    )

if __name__ == "__main__":
    agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))