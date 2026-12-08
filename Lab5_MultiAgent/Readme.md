# Lab 5: Building an AutoGen Multi-Agent System with Group Chat Collaboration

## Overview
This project implements an **Intelligent Multi-Agent Travel Planning System** using Microsoft's **AutoGen (`autogen-agentchat`)** framework and the **Google Gemini Free-Tier API** (`gemini-3.5-flash-lite` via the OpenAI-compatible endpoint). Three specialized AI agents collaborate inside a `RoundRobinGroupChat` to research destinations, audit itemized expenses against strict budget constraints, refine proposals through iterative feedback, and generate a consolidated day-by-day travel itinerary.

---

## Repository Structure

```text
Lab5_MultiAgent/
├── travel_planner_autogen.py    # Main multi-agent AutoGen implementation
├── requirements.txt             # Python dependencies
├── README.md                    # Documentation, personas, test results & reflections
├── architecture_diagram.png     # Visual workflow diagram
├── .gitignore                   # Excludes .env and virtual environment files
├── logs/                        # Saved group chat conversation logs (Tests 1–5)
│   ├── Test_1_Simple_Collaboration.txt
│   ├── Test_2_Complex_Multi_Agent.txt
│   ├── Test_3_Feedback_And_Refinement.txt
│   ├── Test_4_Invalid_Incomplete_Input.txt
│   └── Test_5_Termination_Verification.txt
└── screenshots/                 # Terminal / Google Colab execution screenshots
```

---

## Multi-Agent Architecture

![Multi-Agent Architecture Diagram](Lab5_MultiAgent/MAS Archtechture.png)

```mermaid
flowchart TD
    U[User Travel Request] --> V{Input Validation}
    V -- Empty / Too Short --> E[Graceful Error & Guidance]
    V -- Valid --> GC[AutoGen RoundRobinGroupChat]

    subgraph GC [Group Chat Collaboration Loop]
        direction LR
        A1[Travel_Researcher<br/>Destinations, Transit & Activities] --> A2[Budget_Planner<br/>Itemized Cost Audit & Feedback]
        A2 --> A3[Itinerary_Designer<br/>Day-by-Day Plan & Consolidation]
        A3 -. Refinement Loop if BUDGET_EXCEEDED .-> A1
    end

    GC --> T{Termination Condition:<br/>FINAL_ITINERARY_APPROVED<br/>OR INPUT_INCOMPLETE<br/>OR MaxMessageTermination = 9}
    T --> OUT[Consolidated Final Itinerary + Saved Chat Log]
```

---

## Agent Personas & System Instructions

| Agent Name | Role | Core Responsibility | Objective |
| :--- | :--- | :--- | :--- |
| **`Travel_Researcher`** | Senior Travel Researcher | Recommends attractions, stay neighborhoods, local transport, and food spots matching user constraints; revises options if over budget. | Provide realistic, tailored travel options or flag `INPUT_INCOMPLETE` if essential trip details are missing. |
| **`Budget_Planner`** | Travel Budget Planner | Estimates itemized costs (Accommodation, Food, Local Transport, Entry Tickets, Contingency) and audits the total against the user's budget. | Enforce financial discipline by issuing `BUDGET_EXCEEDED` with required cuts, or `BUDGET_APPROVED` when feasible. |
| **`Itinerary_Designer`** | Chief Itinerary Designer | Coordinates pending revisions until budget approval, then compiles a structured morning/afternoon/evening schedule with transit tips and a cost table. | Produce a conflict-free, consolidated final plan and emit `FINAL_ITINERARY_APPROVED` to terminate the chat. |

### Exact System Prompts Configured in Code

* **`Travel_Researcher`:**
  > *"You are a senior Travel Researcher. Your responsibility is to recommend specific attractions, neighborhood stay areas, local transport options, and authentic food spots tailored to the user's destination, duration, group type, and preferences. If the Budget_Planner flags that your suggestions exceed the budget, immediately revise your recommendations with realistic, lower-cost alternatives. If the user's request is missing critical details (destination, duration, or budget), clearly state what is missing and output 'INPUT_INCOMPLETE'. Keep responses concise and structured."*

* **`Budget_Planner`:**
  > *"You are a meticulous Travel Budget Planner. Review the Travel_Researcher's proposals and create an itemized cost estimate (Accommodation, Food, Local Transport, Entry Tickets, and Contingency buffer) in the user's specified currency. Compare the total against the user's budget. If total cost exceeds the budget, explicitly state 'BUDGET_EXCEEDED', identify the cost drivers, and instruct the Travel_Researcher on exact cuts needed. If the plan fits within budget, state 'BUDGET_APPROVED' and pass it to the Itinerary_Designer."*

* **`Itinerary_Designer`:**
  > *"You are an expert Itinerary Designer. Wait until the Budget_Planner states 'BUDGET_APPROVED'. If the budget is NOT approved yet, briefly summarize the pending adjustments and ask the Travel_Researcher to revise—do NOT finalize yet. Once 'BUDGET_APPROVED' is confirmed, produce the consolidated, final day-by-day travel plan including morning/afternoon/evening blocks, transit tips, and the final approved budget summary table. End your final consolidated response with the exact token: FINAL_ITINERARY_APPROVED"*

---

## Installation, Configuration & Execution

### 1. Prerequisites
* Python 3.10 or higher
* A free API key from [Google AI Studio](https://aistudio.google.com/)

### 2. Installation
Clone the repository, navigate to the lab directory, create a virtual environment, and install dependencies:

```bash
git clone [https://github.com/CHRIS187814/Agentic-AI.git](https://github.com/CHRIS187814/Agentic-AI.git)
cd Agentic-AI/Lab5_MultiAgent

python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the root of `Lab5_MultiAgent/` (excluded from Git via `.gitignore`) and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key_here
```

*(If running in Google Colab, store `GEMINI_API_KEY` under **Colab Secrets** and execute `await main()` instead of `asyncio.run(main())`.)*

### 4. Execution
Run the script to execute all five test scenarios sequentially and generate conversation logs in `logs/`:

```bash
python travel_planner_autogen.py
```

---

## Termination Conditions & Error Handling
* **Composite Termination Condition:** Uses `TextMentionTermination("FINAL_ITINERARY_APPROVED") | TextMentionTermination("INPUT_INCOMPLETE") | MaxMessageTermination(max_messages=9)` so the group chat halts immediately upon task completion, early input rejection, or after 9 messages (preventing infinite revision loops and excessive API usage).
* **Input & Runtime Error Handling:** Validates prompt length before initializing the group chat, wraps execution in `try / except / finally` blocks to catch missing credentials or API rate-limit errors, closes `OpenAIChatCompletionClient` cleanly, and adds a 15-second cooldown between scenarios to respect Gemini free-tier RPM limits.

---

## Testing & Evaluation Results

| Test Case | Scenario & User Prompt | Expected Behavior | Actual Stop Reason | Messages Exchanged | Log File | Observations |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Test 1: Simple Collaboration** | 2-day solo weekend trip to Jaipur within INR 8,000 (forts & street food). | Smooth 1-pass collaboration from research to budget approval and final schedule. | `Text 'FINAL_ITINERARY_APPROVED' mentioned` | `4` | [Log](logs/Test_1_Simple_Collaboration.txt) | `Travel_Researcher` proposed Bani Park hostels and local street food; `Budget_Planner` approved at INR 5,000 (INR 3,000 buffer) on the first pass. |
| **Test 2: Complex Multi-Agent** | 4-day Kerala family trip (Kochi, Munnar, Alleppey) for 4 people including 2 seniors (minimal walking, veg-only, houseboat, INR 55,000). | Agents balance multi-dimensional accessibility, dietary, route, and budget constraints. | `Text 'FINAL_ITINERARY_APPROVED' mentioned` | `4` | [Log](logs/Test_2_Complex_Multi_Agent.txt) | Agents prioritized a dedicated AC sedan, step-free houseboat boarding, the flat Tea Museum over trekking, and 100% vegetarian dining within INR 47,300. |
| **Test 3: Feedback & Refinement** | 3-day peak December Goa trip for 2 friends wanting luxury resorts & water sports on a strict INR 10,000 total budget. | System flags unrealistic luxury expectations against the strict INR 10,000 cap rather than hallucinating fake prices. | `Text 'INPUT_INCOMPLETE' mentioned` | `2` | [Log](logs/Test_3_Feedback_And_Refinement.txt) | `Travel_Researcher` immediately caught the mathematical impossibility (December luxury resorts cost INR 15k–30k+/night) and halted early with `INPUT_INCOMPLETE`, asking the user to raise the budget or approve hostels. |
| **Test 4: Invalid / Incomplete Input** | `"Plan a trip for me."` | `Travel_Researcher` detects missing destination, duration, and budget and exits early. | `Text 'INPUT_INCOMPLETE' mentioned` | `2` | [Log](logs/Test_4_Invalid_Incomplete_Input.txt) | Halted after 2 messages with a clear checklist of missing parameters, saving downstream budget and itinerary API calls. |
| **Test 5: Termination Verification** | 1-day heritage walk & cafe hopping in Pondicherry for 1 person (INR 3,000). | Verifies clean termination token emission and consolidated final response formatting. | `Text 'FINAL_ITINERARY_APPROVED' mentioned` | `4` | [Log](logs/Test_5_Termination_Verification.txt) | `Budget_Planner` verified INR 0 lodging for a 1-day trip and approved at INR 2,585; `Itinerary_Designer` compiled time-blocked stops and emitted `FINAL_ITINERARY_APPROVED`. |
---

## Output Screenshots

* **Test 1 & Test 2 Execution:**
* **Test 3 Budget Refinement Loop:**
* **Test 4 Early Termination & Test 5 Final Output:**
---

## Reflective Learning
1. **Why Multi-Agent Specialization Outperforms Single Prompts:** Separating research, financial auditing, and itinerary synthesis created natural checks and balances. When a single prompt plans a trip, LLMs frequently hallucinate unrealistic prices to satisfy user wishes; assigning `Budget_Planner` an explicit auditing persona forced realistic cost trade-offs in Test 3.
2. **Designing Safe Termination Guardrails:** Relying solely on a keyword like `FINAL_ITINERARY_APPROVED` risks an infinite loop if two agents disagree repeatedly on an impossible budget. Combining `TextMentionTermination` with `MaxMessageTermination(max_messages=9)` guaranteed predictable upper bounds on token consumption.
3. **API Compatibility & Rate-Limit Management:** Connecting AutoGen's `OpenAIChatCompletionClient` to Google Gemini's OpenAI-compatible endpoint required explicitly defining `ModelInfo` and adding a 15-second pause between test scenarios to prevent `429 Too Many Requests` errors on the free tier.
