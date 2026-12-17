import os
import json
from google.adk.agents.callback_context import CallbackContext
from google.adk.agents.context import Context
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.events import Event

from authenticated_httpx import create_authenticated_client
from google.adk.workflow import Workflow, START
from google.adk.events.event_actions import EventActions

# --- Callbacks ---
def create_save_output_callback(key: str):
    """Creates a callback to save the agent's final response to session state."""
    def callback(callback_context: CallbackContext, **kwargs) -> None:
        ctx = callback_context
        # Find the last event from this agent that has content
        for event in reversed(ctx.session.events):
            if event.author == ctx.agent_name and event.content and event.content.parts:
                text = event.content.parts[0].text
                if text:
                    # Try to parse as JSON if it looks like it, for judge_feedback
                    if key == "judge_feedback" and text.strip().startswith("{"):
                        try:
                            ctx.state[key] = json.loads(text)
                        except json.JSONDecodeError:
                            ctx.state[key] = text
                    else:
                        ctx.state[key] = text
                    print(f"[{ctx.agent_name}] Saved output to state['{key}']")
                    return
    return callback

# --- Remote Agents ---

# TODO: Define connections to remote agents
# Connect to Researcher, Judge, and Content Builder using RemoteA2aAgent.
# Remember to use the environment variables for URLs (or localhost defaults).

# --- Feedback Router ---

# TODO: Define check_judge_feedback
# This function node should check ctx.state.get("judge_feedback") and track iterations.
# Return Event(route="pass", ...) when status is "pass" (or max iterations reached),
# otherwise return Event(route="retry", ...).

# --- Orchestration ---

# TODO: Define the Root Agent (Workflow)
# Use Workflow with edges connecting START -> researcher -> judge -> check_judge_feedback,
# routing "retry" back to researcher and "pass" to content_builder.

# ... existing code ...

# Connect to the Researcher (Localhost port 8001)
researcher_url = os.environ.get("RESEARCHER_AGENT_CARD_URL", "http://localhost:8001/a2a/agent/.well-known/agent-card.json")
researcher = RemoteA2aAgent(
    name="researcher",
    agent_card=researcher_url,
    description="Gathers information using Google Search.",
    # IMPORTANT: Save the output to state for the Judge to see
    after_agent_callback=create_save_output_callback("research_findings"),
    # IMPORTANT: Use authenticated client for communication
    httpx_client=create_authenticated_client(researcher_url)
)

# Connect to the Judge (Localhost port 8002)
judge_url = os.environ.get("JUDGE_AGENT_CARD_URL", "http://localhost:8002/a2a/agent/.well-known/agent-card.json")
judge = RemoteA2aAgent(
    name="judge",
    agent_card=judge_url,
    description="Evaluates research.",
    after_agent_callback=create_save_output_callback("judge_feedback"),
    httpx_client=create_authenticated_client(judge_url)
)

# Content Builder (Localhost port 8003)
content_builder_url = os.environ.get("CONTENT_BUILDER_AGENT_CARD_URL", "http://localhost:8003/a2a/agent/.well-known/agent-card.json")
content_builder = RemoteA2aAgent(
    name="content_builder",
    agent_card=content_builder_url,
    description="Builds the course.",
    httpx_client=create_authenticated_client(content_builder_url)
)



# --- Feedback Router ---

MAX_ITERATIONS = 3
def check_judge_feedback(ctx: Context, node_input=None) -> Event:
    """
    Check Judge feedback and decide whether to retry research
    or proceed to content generation.
    """
    iteration = ctx.state.get("research_iterations", 0) + 1
    ctx.state["research_iterations"] = iteration

    feedback = ctx.state.get("judge_feedback", {})

    if isinstance(feedback, str):
        try:
            feedback = json.loads(feedback)
        except json.JSONDecodeError:
            feedback = {}

    status = (
        feedback.get("status", "").lower()
        if isinstance(feedback, dict)
        else ""
    )

    print(f"[Router] Iteration: {iteration}")
    print(f"[Router] Judge status: {status}")

    if status == "pass" or iteration >= MAX_ITERATIONS:
        print("[Router] Proceeding to Content Builder")
        route = "pass"
    else:
        print("[Router] Sending task back to Researcher")
        route = "retry"

    return Event(
        actions=EventActions(route=route)
    )
# --- Orchestration ---

root_agent = Workflow(
    name="course_creation_workflow",
    edges=[
        (
            START,
            researcher,
            judge,
            check_judge_feedback,
            {
                "retry": researcher,
                "pass": content_builder
            }
        )
    ]
)
