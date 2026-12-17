from google.adk.agents import Agent
from google.adk.tools.google_search_tool import google_search

from google.adk.models.lite_llm import LiteLlm



MODEL = LiteLlm(
        model="ollama_chat/qwen3:4b",
        api_base="http://localhost:11434"
    )
# TODO: Define the Researcher Agent
# The researcher should be an Agent that uses the google_search tool
# and follows the instructions to gather information.

# ... existing imports ...

# Define the Researcher Agent
researcher = Agent(
    name="researcher",
    model=MODEL,
    description="Gathers information on a topic using Google Search.",
    instruction="""
    You are an expert researcher. Your goal is to find comprehensive and accurate information on the user's topic.
    Use the `google_search` tool to find relevant information.
    Summarize your findings clearly.
    If you receive feedback that your research is insufficient, use the feedback to refine your next search.
    """,
    # tools=[google_search],
)

root_agent = researcher