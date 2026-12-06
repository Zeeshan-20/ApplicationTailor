import sys
sys.path.insert(0, "src")
from agent import tailor, decide

posting = """Werkstudent (m/w/d) Data & AI, BMW, Erfurt.
You will help build data pipelines with Python and SQL and test LLM features.
Requirements: Python, SQL. Nice to have: Docker, Kubernetes. 15 hours per week."""

result, config = tailor(posting, "bmw")

while "__interrupt__" in result:
    print(result["__interrupt__"][0].value)
    if input("\nApprove saving? (y/n): ") == "y":
        result = decide(config, True)
    else:
        result = decide(config, False, input("What should change? "))

print(result["messages"][-1].content)
