# Lab 4: Batting Performance Analysis with Semantic Kernel Function Chains

**Student name:** <Chris Abraham Blessan>
**Registration number:** <24215207>
**Course:** B.Sc. Data Science, Third Year

## 1. Problem Statement and Objectives

Analysing cricket batting data involves several repeated steps: loading the scorecards, cleaning bad records, computing statistics, classifying each batter's role and writing a report. Doing this by hand for every new file is slow and error-prone.

This project automates it as a **function chain** orchestrated by **Microsoft Semantic Kernel**.

Objectives:
- Write reusable native Python functions and register them as Semantic Kernel plugins.
- Build a service wrapper that runs single functions or the whole chain.
- Chain five functions so each output becomes the next input.
- Validate inputs, handle errors, and display intermediate and final results.

No LLM, API key or paid service is used.

## 2. Dataset Description

`data/batting_innings.csv`: 225 rows, one per innings, for 10 **fictional** players.

| Column | Meaning |
|---|---|
| player | Batter name |
| match_id | Match identifier |
| runs, balls | Runs scored, balls faced |
| fours, sixes | Number of 4s and 6s |
| dismissed | 1 = out, 0 = not out |

The data is **simulated** by `data/generate_data.py` (fixed seed). Dirty rows are injected on purpose (missing values, text such as "abc", negative runs, zero balls, impossible boundary counts and duplicates) so the cleaning step has real work to do.

## 3. Installation and Execution

Requires Python 3.10 or newer.

```bash
cd Lab04-SemanticKernel-FunctionChains
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python main.py                   # run the full chain
python main.py errors            # error-handling demo
python main.py compare           # manual calls vs kernel chain
python main.py single --function DataPlugin.load_data
python main.py single --function DataPlugin.validate_and_clean --input outputs/01_load_data.json
python -m unittest discover tests -v
```

Intermediate and final results are saved in `outputs/`.

## 4. Functions (Semantic Kernel plugins)

Each function is a method decorated with `@kernel_function`, inside a plugin class registered with `kernel.add_plugin(...)`.

| # | Plugin.function | What it does |
|---|---|---|
| 1 | `DataPlugin.load_data` | Checks the file, reads the CSV, returns raw rows as JSON |
| 2 | `DataPlugin.validate_and_clean` | Fixes types; drops missing/non-numeric rows, duplicates, invalid values and impossible boundary counts; adds a cleaning report |
| 3 | `AnalysisPlugin.calculate_player_stats` | Per player: innings, runs, average, strike rate, boundary % |
| 4 | `AnalysisPlugin.classify_players` | Assigns a role: Elite Aggressor, Power Hitter, Anchor, Consistent Contributor, Developing, Insufficient data |
| 5 | `ReportPlugin.generate_report` | Builds the text report with highlights and role counts |

## 5. Function Chain Architecture

```mermaid
flowchart LR
    A[CSV file path] --> B[load_data]
    B -->|JSON payload| C[validate_and_clean]
    C -->|JSON payload + cleaning report| D[calculate_player_stats]
    D -->|JSON payload| E[classify_players]
    E -->|JSON payload| F[generate_report]
    F --> G[Text report]
```

Data flows as a JSON string: `{"stage": ..., "records": [...], "meta": {...}}`. Each step reads the previous payload, adds its own results and passes it on. `meta` carries information such as the cleaning report forward to the final report.

## 6. Service Wrapper (`service_wrapper.py`)

`BattingAnalysisService`:
- Creates the `Kernel` and registers the three plugins.
- `run_function(plugin, function, value)` runs one function through `kernel.invoke`, with input validation.
- `run_chain(file_path)` runs all five steps in order, passes each output to the next, times each step and saves outputs to `outputs/`.
- Converts any failure into a `WorkflowError` that names the step and the reason.
- `run_manual(file_path)` calls the same functions directly (no kernel) for comparison.

## 7. Sample Inputs and Outputs

Command: `python main.py`

```
[2/5] DataPlugin.validate_and_clean  (0.009s)  saved: outputs/02_validate_and_clean.json
...
BATTING PERFORMANCE REPORT
Rows loaded      : 225
Rows after clean : 209
  dropped (missing_or_non_numeric): 6
  dropped (duplicate_innings): 3
  dropped (invalid_values): 5
  dropped (impossible_boundaries): 2

Player          Inn  Runs    Avg      SR  Role
Arjun Mehta      23  1054  52.70  132.08  Anchor
Vikram Rao       24  1012  56.22  118.78  Anchor
Rohan Iyer       21   749  44.06  148.02  Elite Aggressor
...
```

Error handling (`python main.py errors`):
```
handled  File does not exist  -> [DataPlugin.load_data] FileNotFoundError: File not found: data/nothing.csv
handled  Input is not JSON    -> [DataPlugin.validate_and_clean] ValueError: Input is not valid JSON ...
handled  Steps run out of order -> [AnalysisPlugin.classify_players] ValueError: Records lack 'innings'. Run calculate_player_stats first.
```

## 8. Testing Results and Learning Outcomes

- 7 unit tests in `tests/test_workflow.py` cover the full chain, cleaning, chain vs manual output, invalid inputs and role rules.
- The kernel chain gives exactly the same final report as calling the functions manually; the wrapper adds validation, timing, logging and saved intermediate files.
- Learned how Semantic Kernel registers plain Python functions as plugins, why steps pass simple string payloads, and how a wrapper turns separate functions into a reliable, repeatable workflow.

## 9. Repository Structure

```
main.py              Command-line entry point
service_wrapper.py   Semantic Kernel service wrapper
plugins/             DataPlugin, AnalysisPlugin, ReportPlugin
tests/               Unit tests
data/                batting_innings.csv + generate_data.py
outputs/             Intermediate and final results
screenshots/         Execution screenshots
reflection.md        Learning reflection
```

## 10. Possible Extensions
- Expose the wrapper through the Lab 3 FastAPI app.
- Add a local LLM (Ollama) function to write the report text.
- Add a prediction step (e.g. next-season runs).
