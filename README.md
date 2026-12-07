# Application Tailor

An AI agent that writes a cover letter for a job posting using only facts from your own profile. It checks the letter for invented claims and asks for your approval before it saves anything.

Cover-letter tools tend to invent skills, projects and experience. This project is designed around that problem. The agent writes the letter but is not allowed to make things up, and you make the final decision.

<img width="1792" height="1033" alt="applicatioTailor" src="https://github.com/user-attachments/assets/7bed1fa0-59b6-4ccf-8fd6-856c077e5a35" />


## How it works

```
You: company + job posting
  -> Writer (LLM agent) drafts a letter from profile.md
  -> check_letter     plain code: skills / years not in the profile, leftover [placeholders]
  -> evaluate_letter  second LLM: compares every statement with the profile and the posting
  -> (revise if a check fails)
  -> PAUSE: you read the draft and click Approve
  -> finalize_letter  checks once more, then saves letters/<company>.md
```

Three layers check the letter, and each one catches different problems:

| Layer | What it is | What it catches |
|---|---|---|
| Code check (`src/checks.py`) | A word list of technologies plus a pattern for "N years" | Skills or years of experience that are not in your profile. It gives the same answer every time. |
| LLM reviewer (`evaluate_letter`) | A second model with structured output (Pydantic) | Paraphrased or vague claims that the word list cannot see |
| Human approval | `HumanInTheLoopMiddleware` on the save tool | Anything the first two layers miss. The agent cannot save a file until you click. |

## Tech stack

Python 3.12, LangChain `create_agent` (tools, memory with `MemorySaver`, middleware), LangGraph, OpenAI, Pydantic, Gradio, LangSmith (optional tracing), `uv`.

## Setup

You need Python 3.12+, [uv](https://docs.astral.sh/uv/) and an OpenAI API key.

```bash
git clone https://github.com/Zeeshan-20/ApplicationTailor.git
cd ApplicationTailor
uv sync
cp .env.example .env                 # then put your OpenAI key into .env
cp profile.example.md profile.md     # then write your own facts into profile.md
source .venv/bin/activate
uv run python app.py
```

Open the address that Gradio prints (usually http://127.0.0.1:7860).

## Usage

1. Fill in `profile.md` with your real facts: education, skills, and projects with what they did and a measured result. The letter can only use what is in this file.
2. Start the app, enter the company name and paste the full job posting.
3. Click **Write letter**. It takes about one to two minutes because the agent makes several model calls.
4. Read the draft. **Approve and save** writes `letters/<company>.md`. **Reject and revise** sends your note back to the writer, who tries again.

The letter is written in the language of the posting (English or German). The app reads `profile.md` when it starts, so restart it after you change your profile.

## Project structure

```
app.py            Gradio page: inputs, draft, approve / reject buttons
src/agent.py      The writer agent, its rules, the approval pause (tailor, decide)
src/tools.py      Tools: check_letter, evaluate_letter, finalize_letter
src/checks.py     Plain-Python check for invented skills and years
src/state.py      EvaluatorOutput: the fixed answer format of the reviewer
profile.example.md  Template for your own profile.md
```

## Privacy

- `profile.md`, `letters/` and `.env` are listed in `.gitignore`, so they never leave your computer through Git.
- Your profile and the posting are sent to OpenAI, which writes and reviews the letter.
- If you turn on LangSmith tracing (`LANGSMITH_TRACING=true` in `.env`), LangSmith stores every prompt on its servers, including your profile and letters. Use a fake profile during development, and set tracing to `false` for real applications.
