"""
Voice agent entrypoint.

This file does three things: configure logging, load settings, start the agent.
All business logic lives in voice/, tools/, and analytics/.
"""
import logging

from livekit.agents import Agent, AgentSession, JobContext, AgentServer, function_tool, RunContext
from livekit.plugins import deepgram, openai, elevenlabs, silero

from config.settings import load_settings
from voice.routing import resolve_route
from tools.charger_lookup import get_charger_status, validate_evse_uid
from analytics.metrics import ConversationMetrics

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(name)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)

settings = load_settings()

server = AgentServer()


@function_tool
async def lookup_charger(context: RunContext, evse_uid: str) -> dict:
    """Look up the current status of an EV charger by its EVSE UID."""
    return await get_charger_status(
        evse_uid=evse_uid,
        api_url=settings.charger_api_url,
        api_key=settings.charger_api_key,
    )


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    # Route the call based on SIP metadata
    sip_trunk = ctx.room.name  # simplified — real impl reads SIP headers
    route = resolve_route(
        trunk_id=settings.sip_trunk_production,
        demo_mode=settings.demo_mode,
    )

    logger.info(
        "Call routed",
        extra={
            "scenario": route.scenario,
            "operator": route.operator_name,
            "language": route.language,
        },
    )

    # Start conversation metrics
    metrics = ConversationMetrics()
    metrics.start_session()

    # Build the voice agent session
    session = AgentSession(
        vad=silero.VAD.load(),
        stt=deepgram.STT(model="nova-3", language=route.language),
        llm=openai.LLM(model="gpt-4.1-mini"),
        tts=elevenlabs.TTS(voice="voice-id"),
    )

    agent = Agent(
        instructions=f"You are a helpful EV charging support agent for {route.operator_name}.",
        tools=[lookup_charger],
    )

    await session.start(agent=agent, room=ctx.room)
    await session.generate_reply(instructions="Greet the caller and ask how you can help.")


if __name__ == "__main__":
    from livekit.agents import cli

    cli.run_app(server)
