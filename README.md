# GenAI-Lab-Experiments  <!-- rename to the repo name given in Classroom -->

Hands-on experiments in custom GPT design and OpenAI API/GEMINI integration, using a **school-office assistant ("SchoolDesk Assistant")** as the real-world application.

## Repository Structure
```
├── Lab1_Custom_GPT/
│   ├── gpt_configuration.md            # persona, objectives, instructions, constraints
│   ├── test_prompts_and_evaluation.md  # 7 test prompts, v1→v2 refinement
│   └── screenshots/
├── Lab2_OpenAI_API/
│   ├── Lab2_OpenAI_Chat.ipynb          # Colab notebook
│   ├── chatbot.py                      # runnable script
│   ├── test_results.md
│   ├── requirements.txt
│   ├── .env.example
│   └── screenshots/
├── .gitignore
└── README.md
```

## Lab 1 – Custom GPT
**Objective:** Build a GPT with a defined persona, rules and output format; test with ≥5 prompts; refine.
**Steps:** ChatGPT → Explore GPTs → Create → paste fields from `gpt_configuration.md` → test with prompts in `test_prompts_and_evaluation.md` → refine → retest → add screenshots.

## Lab 2 – OpenAI API with Python
**Objective:** Chat assistant with single-turn, multi-turn memory, secure credentials and error handling.
**Run in Colab:** upload the notebook → add `OPENAI_API_KEY` in 🔑 Secrets → Run all.
**Run locally:**
```bash
pip install -r Lab2_OpenAI_API/requirements.txt
export OPENAI_API_KEY="your-key"        # Windows: set OPENAI_API_KEY=your-key
python Lab2_OpenAI_API/chatbot.py
```
> 🔒 API keys are never committed (`.gitignore` excludes `.env`).

## Learning Outcomes
- Designing personas, constraints and output formats for custom assistants
- Iterative prompt refinement based on test evidence
- Chat Completions roles, conversational memory (sliding window)
- Secure credential handling and exception handling in LLM apps

## Submission Checklist
- [ ] Repo named as instructed; faculty added as collaborator (email from Classroom)
- [ ] Screenshots added to both `screenshots/` folders
- [ ] Observed results filled in
- [ ] No API keys in any commit; regular commits made
- [ ] Repo link submitted on Google Classroom
