# Learning Reflection

## 1. Why did you select this particular application?
Cricket is a domain I find interesting and its data fits a pipeline well: raw scorecards are messy, and the useful output (averages, strike rates, roles) needs several steps. It is also different from the usual student-marks example.

## 2. What is the role of Semantic Kernel in your application?
Semantic Kernel is the orchestrator. My Python functions are registered as plugins (`@kernel_function` + `kernel.add_plugin`) and every call goes through `kernel.invoke`. This gives each function a name and description, a uniform way to call it, and a clear point to add validation and error handling. No language model is used.

## 3. What functions did you develop, and how are they connected?
Five functions: `load_data`, `validate_and_clean`, `calculate_player_stats`, `classify_players`, `generate_report`. Each returns a JSON payload that the next function takes as input, so the output of one becomes the input of the next.

## 4. How does the service wrapper manage function execution?
`BattingAnalysisService` creates the kernel, registers the plugins, validates inputs, runs functions one at a time or as a chain, times each step, saves intermediate outputs, and converts failures into a `WorkflowError` that names the failing step.

## 5. How does function chaining improve data processing and automation?
The whole workflow runs from one command, in the right order, with the same result every time. Steps stay small and reusable, can be tested alone, and the intermediate files make it easy to see where a problem occurred.

## 6. What challenges did you encounter, and how did you resolve them?
Passing data between functions: Semantic Kernel functions work best with simple values like strings, so I passed each step's output as a JSON string and parsed it in the next step.
Dirty data: the CSV had missing values, text like "abc", negative runs, duplicates and impossible boundary counts. I solved it by cleaning in a fixed order and recording how many rows each rule dropped.
Async code: kernel.invoke is asynchronous, so it needs async/await and asyncio.run().
Finding the failing step: Semantic Kernel wraps the original error in a generic one. I fixed it by reading exc.__cause__ and raising a WorkflowError that names the step.
Steps run in the wrong order: if a function gets the wrong input, it fails confusingly. Each function now checks its input and tells you which step to run first.
Average when a player is never out: dividing by zero dismissals breaks the average. I divide by max(dismissals, 1).
Ranking players with very few innings: a batter with 2 innings can look "best". I added a minimum of 5 innings before assigning a role.
Installing semantic-kernel: this could be a Python version problem (it needs 3.10+) or a virtual environment issue. Mention it only if it happened to you.
## 7. How would you extend your application to solve a more complex data science problem?
- Add a prediction function (regression for next-season runs) as another plugin in the chain.
- Use a local LLM through Ollama to write natural-language scouting reports.
- Connect the wrapper to the Lab 3 FastAPI service so the chain can be triggered over HTTP.
- Add data from real scorecards and visualisation steps.
