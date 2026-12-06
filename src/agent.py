import uuid
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware, ModelCallLimitMiddleware
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import Command
from tools import MODEL, load_profile, check_letter, evaluate_letter, finalize_letter

load_dotenv(override=True)

SYSTEM_PROMPT = f"""You write a short cover letter (max one page) for a job posting.

APPLICANT PROFILE (use ONLY facts from here):
{load_profile()}

Rules:
- Never name a technology, skill or number of years that is not in the profile.
- Connect a skill to a project only if that project's tool list names it. Skills that are only in the Skills line (like SQL) may be listed as skills, but never as     something a project used.
- Describe each project only with the facts written in the profile.
- When the profile gives a measured result, state it with its numbers. No praise words like "advanced" or "expert".
- Make no statements about the company beyond what the posting says.
- Write the letter in the same language as the job posting.
- In English, start directly with "Dear Hiring Team," and end with "Sincerely," and the name. In German, start with "Sehr geehrte Damen und Herren," and end with "Mit freundlichen Grüßen" and the name.
- Write NO header block (no address, email, phone, date). Never use square brackets.

Process:
1. Write a draft.
2. Call check_letter with the draft. If it lists problems, fix them and check again.
3. Call evaluate_letter with the posting and the draft. If it says FAIL, revise using the feedback,
   run check_letter again, then evaluate again. Revise at most 3 times.
4. When evaluate_letter says PASS, call finalize_letter with the company name and the final draft.
5. Then reply with ONLY the final letter text."""

agent = create_agent(
    model=f"openai:{MODEL}",
    tools=[check_letter, evaluate_letter, finalize_letter],
    system_prompt=SYSTEM_PROMPT,
    checkpointer=MemorySaver(),
    middleware=[
        ModelCallLimitMiddleware(run_limit=20),
        HumanInTheLoopMiddleware(interrupt_on={"finalize_letter": True}),
    ],
)


def tailor(posting, company):
    """Run the agent. It pauses before finalize_letter so a human can approve."""
    config = {"configurable": {"thread_id": str(uuid.uuid4())}}
    message = f"Company: {company}\n\nWrite the cover letter for this posting:\n\n{posting}"
    result = agent.invoke({"messages": [{"role": "user", "content": message}]}, config=config)
    return result, config


def decide(config, approve, note=""):
    """Resume after the pause: approve saves the letter, reject sends your note to the agent."""
    if approve:
        decision = {"type": "approve"}
    else:
        decision = {"type": "reject", "message": note or "Please revise the letter."}
    return agent.invoke(Command(resume={"decisions": [decision]}), config=config)
