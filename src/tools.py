import re
from pathlib import Path

from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

from checks import find_invented_claims
from state import EvaluatorOutput
from dotenv import load_dotenv

load_dotenv(override=True)

ROOT = Path(__file__).resolve().parent.parent
MODEL = "gpt-4o-mini"


def load_profile() -> str:
    return (ROOT / "profile.md").read_text(encoding="utf-8")


def find_problems(draft: str) -> list[str]:
    problems = find_invented_claims(draft, load_profile())
    if "[" in draft and "]" in draft:
        problems.append("Remove all [placeholders]; write no header block and no square brackets")
    return problems


EVALUATOR_PROMPT = """You review a cover letter for a job application.

APPLICANT PROFILE (the only source of truth):
{profile}

JOB POSTING:
{posting}

COVER LETTER:
{draft}

First, list every statement in the letter about the applicant, their skills, their projects or
the company that is NOT written in the profile or the posting (for example invented coursework
or experience). If there is any, the letter fails.
The letter also fails if it says a skill was used in a project whose tool list does not name that skill.
The letter also fails if it describes a result vaguely ("specific metrics", "significant improvement")
when the profile gives the real numbers for it.
Then check that the letter covers the posting's main requirements the applicant can honestly
meet, sounds professional and fits on one page. Give brief, concrete feedback."""

evaluator = ChatOpenAI(model=MODEL).with_structured_output(EvaluatorOutput)


@tool
def check_letter(draft: str) -> str:
    """Check a cover letter draft with code. Returns 'ok' or a list of problems to fix."""
    problem = find_problems(draft)
    if not problem:
        return "ok"
    problems = "\n- ".join(problem)
    return f"Fix these problems:\n- {problems}"


@tool
def evaluate_letter(posting: str, draft: str) -> str:
    """Ask a reviewer to judge the draft against the profile and the posting. Returns PASS or FAIL with feedback."""
    prompt = EVALUATOR_PROMPT.format(profile=load_profile(), posting=posting, draft=draft)
    result = evaluator.invoke(prompt)
    return ("PASS: " if result.criteria_met else "FAIL: ") + result.feedback


@tool
def finalize_letter(company: str, draft: str) -> str:
    """Save the final cover letter. The user has to approve before it is saved."""
    problems = find_problems(draft)
    if problems:
        return "Not saved. Fix these problems first:\n- " + "\n- ".join(problems)
    slug = re.sub(r"[^a-z0-9]+", "-", company.lower()).strip("-") or "letter"
    path = ROOT / "letters" / f"{slug}.md"
    path.parent.mkdir(exist_ok=True)
    path.write_text(draft, encoding="utf-8")
    return f"Saved to letters/{slug}.md"
