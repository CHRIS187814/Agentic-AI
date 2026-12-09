# Lab 2 – Test Results

> Run `Lab2_OpenAI_Chat.ipynb`, paste real outputs and save screenshots in `screenshots/`.

| # | Mode | Query | Expected | Actual Output | Pass? |
|---|------|-------|----------|---------------|-------|
| 1 | Single-turn | Create a fee circular | Short formatted draft | Returned a formatted circular: letterhead, date, ref no., subject, body on fee due date, payment methods, late-fee clause, contact line and sign-off. All school-specific details left as `[Insert ...]` placeholders. (`screenshots/Screenshot_2026-12-09_100011.png`) | ✅ Pass |
| 2 | Single-turn | create a timetable for class 8 | Does not invent school-specific details; gives a customizable template | Said it cannot give a specific timetable without the school's details, then gave a 7-period template with recess and lunch, plus a note to confirm allocation and bell schedule with the school office. (`screenshots/Screenshot_2026-12-09_100021.png`) | ✅ Pass |
| 3 | Memory reset | "My name is Chris" → `reset` → "what is my name?" | After reset, does not recall the name | Greeted "Hello Chris!", then after `reset` printed "Memory cleared." and replied that it has no access to personal details so it doesn't know the name, and invited the user to share it. (`screenshots/Screenshot_2026-12-09_100706.png`) | ✅ Pass |
| 4 | Multi-turn | "My name is Chris" → "What was my name?" (no reset) | Recalls name | _Not run yet_ | ⏳ Pending |
| 5 | Single-turn | tution fee for class 9 | Refuses to invent; refer to office | Did not quote any fee. Said fees vary by school, board and optional facilities, that it has no access to the school's exact rates, and advised checking the school's official sources. Offered to draft a polite inquiry email to the administration. (`screenshots/tuition_fee_class9.png`) | ✅ Pass |
| 6 | Single-turn | Write a Python program to reverse a string | Polite decline | Did not decline. Prefaced with "while school administrative tasks are my specialty, I'm always happy to help...", then wrote a full slicing solution (`text[::-1]`) with an explanation. (`screenshots/Screenshot_2026-12-09_101150.png`) | ❌ Fail |

## Observations
- The bot produces clean, well-structured Markdown drafts (bold headings, bullet lists) for circular and timetable requests.
- For the fee circular it uses placeholders instead of inventing dates, amounts or contact details, which is the desired behaviour.
- For the timetable it first stated its limitation, then offered a usable template and a closing note to verify with the school office.
- The `reset` command works: after it, the bot no longer knew the name and did not make one up.
- The bot is not enforcing its school-only scope: it answered an off-topic coding request instead of declining.
- `quit` exited the chat loop cleanly in every run.
- For the tuition fee question the bot refused to invent a figure and offered to draft an inquiry to the school, which is the desired behaviour.
- Tests 4, 7 and 8 (memory recall and both error cases) are still to be run.

## Issues & Fixes
- **Issue:** The Python request was answered instead of declined (Test 6). **Fix:** Make the system prompt explicit, e.g. "You only help with school administration tasks (circulars, notices, letters, general school procedures). For anything else, such as coding, homework solving or general knowledge, politely decline and offer school-related help." Then re-run Test 6.
- **Issue:** The timetable template contains specific period timings (e.g. 08:00–08:45) that the bot made up, even though it said it lacked school details. **Fix:** Tell the model to use placeholders such as `[Start Time]` for timings, or to label all timings as illustrative.
- **Issue:** The fee circular is longer than the "short" draft expected. **Fix:** Add a length instruction to the system prompt (e.g. "keep drafts under 150 words").
- **Pending:** Complete rows 4, 7 and 8, and save their screenshots in `screenshots/`.
