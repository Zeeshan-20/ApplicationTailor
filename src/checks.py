import re

# Technologies the checker knows about. Add more as you see fit.
KNOWN_TECH = {
    "python", "sql", "java", "javascript", "typescript", "c++", "c#", "rust", "kotlin",
    "swift", "php", "scala", "html", "css", "react", "angular", "vue", "node.js",
    "django", "flask", "fastapi", "spring", "docker", "kubernetes", "terraform",
    "ansible", "jenkins", "git", "linux", "aws", "azure", "gcp", "mongodb",
    "postgresql", "mysql", "sqlite", "redis", "kafka", "spark", "hadoop", "airflow",
    "tableau", "power bi", "tensorflow", "pytorch", "keras", "scikit-learn", "pandas",
    "numpy", "langchain", "langgraph", "openai", "hugging face", "rag", "mcp",
}


def mentions(text: str, term: str) -> bool:
    """ it will return true if term apper in text as a whole word ignoring captial or small |||||||||| java matches "java" but not javascript """
    pattern = rf"(?<![\w+#]){re.escape(term)}(?![\w+#])"
    # print(pattern)
    #print(re.search(pattern, text, re.IGNORECASE) is not None)
    return re.search(pattern, text, re.IGNORECASE) is not None


def find_invented_claims(letter: str, profile_text: str) -> list[str]:
    """Return a list of claims in the letter that the profile does not support."""
    errors = []

    for term in sorted(KNOWN_TECH):
        if mentions(letter, term) and not mentions(profile_text, term):
            errors.append(f"Skill not in your profile: {term}")

    numbers = set(re.findall(r"(\d+)\+?\s+(?:years?|jahre?n?)\b", letter, re.IGNORECASE))
    for number in sorted(numbers):
        in_profile = re.search(
            rf"\b{number}\+?\s+(?:years?|jahre?n?)\b", profile_text, re.IGNORECASE
        )
        if not in_profile:
            errors.append(f"Experience claim not in your profile: {number} years")

    return errors

