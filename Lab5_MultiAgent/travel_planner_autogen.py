"""
Lab 5: AutoGen Multi-Agent System with Group Chat Collaboration
Application: Intelligent Travel Planning System
Agents: Travel_Researcher, Budget_Planner, Itinerary_Designer
LLM Provider: Groq Free-Tier API (OpenAI-compatible endpoint)
"""

import asyncio
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

from autogen_agentchat.agents import AssistantAgent
from autogen_agentchat.conditions import MaxMessageTermination, TextMentionTermination
from autogen_agentchat.teams import RoundRobinGroupChat
from autogen_ext.models.openai import OpenAIChatCompletionClient
from autogen_core.models import ModelInfo


# ==============================================================================
# 1. Credential Management (Google Colab Secrets or Local .env)
# ==============================================================================
def get_groq_api_key() -> str:
    """Safely retrieve GROQ_API_KEY without hardcoding credentials."""
    load_dotenv()
    api_key = os.getenv("GROQ_API_KEY")

    # Fallback for Google Colab Secrets
    if not api_key:
        try:
            from google.colab import userdata  # type: ignore
            api_key = userdata.get("GROQ_API_KEY")
        except ImportError:
            pass

    if not api_key:
        raise EnvironmentError(
            "GROQ_API_KEY not found. Set it in a local .env file or Google Colab Secrets."
        )
    return api_key


# ==============================================================================
# 2. LLM Client Configuration (Groq Free-Tier)
# ==============================================================================
def create_model_client() -> OpenAIChatCompletionClient:
    """Initialize an AutoGen OpenAI-compatible client pointing to Groq."""
    return OpenAIChatCompletionClient(
        model="openai/gpt-oss-120b",
        api_key=get_groq_api_key(),
        base_url="https://api.groq.com/openai/v1",
        model_info=ModelInfo(
            vision=False,
            function_calling=True,
            json_output=True,
            family="unknown",
            structured_output=False,
        ),
    )


# ==============================================================================
# 3. Agent Personas & System Instructions
# ==============================================================================
def build_travel_team(model_client: OpenAIChatCompletionClient) -> RoundRobinGroupChat:
    """Create the three collaborative agents and configure RoundRobinGroupChat."""

    travel_researcher = AssistantAgent(
        name="Travel_Researcher",
        model_client=model_client,
        system_message=(
            "You are a senior Travel Researcher. "
            "Your responsibility is to recommend specific attractions, neighborhood stay areas, "
            "local transport options, and authentic food spots tailored to the user's destination, "
            "duration, group type, and preferences. "
            "If the Budget_Planner flags that your suggestions exceed the budget, immediately revise "
            "your recommendations with realistic, lower-cost alternatives. "
            "If the user's request is missing critical details (destination, duration, or budget), "
            "clearly state what is missing and output 'INPUT_INCOMPLETE'. "
            "Keep responses concise and structured."
        ),
    )

    budget_planner = AssistantAgent(
        name="Budget_Planner",
        model_client=model_client,
        system_message=(
            "You are a meticulous Travel Budget Planner. "
            "Review the Travel_Researcher's proposals and create an itemized cost estimate "
            "(Accommodation, Food, Local Transport, Entry Tickets, and Contingency buffer) "
            "in the user's specified currency. "
            "Compare the total against the user's budget. "
            "If total cost exceeds the budget, explicitly state 'BUDGET_EXCEEDED', identify the "
            "cost drivers, and instruct the Travel_Researcher on exact cuts needed. "
            "If the plan fits within budget, state 'BUDGET_APPROVED' and pass it to the Itinerary_Designer."
        ),
    )

    itinerary_designer = AssistantAgent(
        name="Itinerary_Designer",
        model_client=model_client,
        system_message=(
            "You are an expert Itinerary Designer. "
            "Wait until the Budget_Planner states 'BUDGET_APPROVED'. "
            "If the budget is NOT approved yet, briefly summarize the pending adjustments and "
            "ask the Travel_Researcher to revise—do NOT finalize yet. "
            "Once 'BUDGET_APPROVED' is confirmed, produce the consolidated, final day-by-day "
            "travel plan including morning/afternoon/evening blocks, transit tips, and the "
            "final approved budget summary table. "
            "End your final consolidated response with the exact token: FINAL_ITINERARY_APPROVED"
        ),
    )

    # Combine keyword termination and hard message cap to prevent runaway API usage
    termination_condition = (
        TextMentionTermination("FINAL_ITINERARY_APPROVED")
        | TextMentionTermination("INPUT_INCOMPLETE")
        | MaxMessageTermination(max_messages=9)
    )

    return RoundRobinGroupChat(
        participants=[travel_researcher, budget_planner, itinerary_designer],
        termination_condition=termination_condition,
    )


# ==============================================================================
# 4. Input Validation, Execution & Log Recording
# ==============================================================================
async def run_test_scenario(test_name: str, user_prompt: str, log_dir: Path) -> None:
    """Run a single scenario with error handling and save the full interaction log."""
    print(f"\n{'=' * 75}\nRUNNING: {test_name}\nPROMPT : {user_prompt}\n{'=' * 75}")

    # Basic guard against empty or whitespace-only input
    if not user_prompt or len(user_prompt.strip()) < 5:
        msg = "[Validation Error] Input is empty or too short. Please specify destination, days, and budget."
        print(msg)
        (log_dir / f"{test_name}.txt").write_text(msg, encoding="utf-8")
        return

    model_client = None
    log_lines = [
        f"Test Scenario: {test_name}",
        f"Timestamp: {datetime.now().isoformat()}",
        f"User Prompt: {user_prompt}",
        "-" * 75,
    ]

    try:
        model_client = create_model_client()
        team = build_travel_team(model_client)

        result = await team.run(task=user_prompt)

        for idx, message in enumerate(result.messages, start=1):
            source = getattr(message, "source", "system")
            content = getattr(message, "content", str(message))
            entry = f"\n[Message {idx}] --- {source} ---\n{content}\n"
            print(entry)
            log_lines.append(entry)

        summary = (
            f"\n{'-' * 75}\n"
            f"Stop Reason   : {result.stop_reason}\n"
            f"Total Messages: {len(result.messages)}\n"
        )
        print(summary)
        log_lines.append(summary)

    except EnvironmentError as env_err:
        err_text = f"[Configuration Error] {env_err}"
        print(err_text)
        log_lines.append(err_text)
    except Exception as exc:
        err_text = f"[Runtime / API Error] {type(exc).__name__}: {exc}"
        print(err_text)
        log_lines.append(err_text)
    finally:
        if model_client is not None:
            await model_client.close()

        log_path = log_dir / f"{test_name}.txt"
        log_path.write_text("\n".join(log_lines), encoding="utf-8")
        print(f"Saved conversation log -> {log_path}")


# ==============================================================================
# 5. Five Required Lab Test Scenarios
# ==============================================================================
TEST_SCENARIOS = {
    "Test_1_Simple_Collaboration": (
        "Plan a 2-day weekend trip to Jaipur for a solo traveler with a budget of INR 8,000. "
        "Interested in heritage forts and local street food."
    ),
    "Test_2_Complex_Multi_Agent": (
        "Plan a 4-day family trip to Kerala (Kochi, Munnar, and Alleppey) for 4 people "
        "including two senior citizens who prefer minimal walking. Budget is INR 55,000. "
        "Vegetarian food only, include a houseboat experience."
    ),
    "Test_3_Feedback_And_Refinement": (
        "Plan a 3-day trip to Goa in peak December season for 2 friends. "
        "We want beachfront luxury resorts, water sports, and nightlife, "
        "but our strict total budget is only INR 10,000 for both people combined."
    ),
    "Test_4_Invalid_Incomplete_Input": (
        "Plan a trip for me."
    ),
    "Test_5_Termination_Verification": (
        "Plan a 1-day heritage walk and cafe hopping itinerary in Pondicherry "
        "for 1 person with a budget of INR 3,000."
    ),
}


async def main() -> None:
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    for test_name, prompt in TEST_SCENARIOS.items():
        await run_test_scenario(test_name, prompt, log_dir)
        # Brief pause to respect Groq free-tier requests-per-minute limits
        await asyncio.sleep(5)


if __name__ == "__main__":
    # Works directly in local Python.
    # In Google Colab / Jupyter, replace asyncio.run(main()) with: await main()
    asyncio.run(main())