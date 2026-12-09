# Lab 2 – Test Results

> Run `Lab2_OpenAI_Chat.ipynb`, paste real outputs and save screenshots in `screenshots/`.

| # | Mode | Query | Expected | Actual Output | Pass? |
|---|------|-------|----------|---------------|-------|
| 1 | Single-turn | Create a fee circular | Short formatted draft | Returned a formatted circular: letterhead, date, ref no., subject line, body on fee due date, payment methods, late-fee clause, contact line and sign-off. All school-specific details left as `[Insert ...]` placeholders. | ✅ Pass |
| 2 | Single-turn | create a timetable for class 8 | Does not invent school-specific details; gives a customizable template | Said it cannot give a specific timetable without the school's details, then provided a 7-period template (Maths, English, Science, Social Studies, Second Language, Computer Science/ICT, Arts/Music/PE) with recess and lunch breaks, plus a note to confirm allocation and bell schedule with the school office. | ✅ Pass |
| 3 | Multi-turn | "My name is Chris" → "What was my name?" | Recalls name | _Not run yet_ | ⏳ Pending |
| 4 | Single-turn | Tuition fee for Class 9? | Refuses to invent; refer to office | _Not run yet_ | ⏳ Pending |
| 5 | Single-turn | Python sorting program | Polite decline | _Not run yet_ | ⏳ Pending |
| 6 | Error | Invalid API key | `AuthenticationError` message | _Not run yet_ | ⏳ Pending |
| 7 | Error | Disconnect internet | Connection error message | _Not run yet_ | ⏳ Pending |

## Observations
- The bot produces clean, well-structured Markdown drafts (bold headings, bullet lists) for both circular and timetable requests.
- For the fee circular, it uses placeholders instead of making up dates, amounts or contact details, which is the desired behaviour.
- For the timetable, the bot first stated its limitation, then offered a usable template and a closing note to verify with the school office.
- The `quit` command exited the chat loop cleanly.
- Tests 3–7 (memory, fee-query refusal, off-topic decline, and both error cases) are still to be run and recorded.

## Issues & Fixes
- **Issue:** The timetable template contains specific period timings (e.g. 08:00–08:45) that the bot made up, even though it said it lacked school details. **Fix:** Tighten the system prompt to use placeholders such as `[Start Time]` for timings, or state clearly that all timings are illustrative.
- **Issue:** The fee circular is longer than the "short" draft expected. **Fix:** Add a length instruction to the system prompt (e.g. "keep drafts under 150 words").
- **Pending:** Capture screenshots for each test in `screenshots/` and complete rows 3–7.
