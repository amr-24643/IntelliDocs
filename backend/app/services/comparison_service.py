from app.services.gemini_service import GeminiError, generate_json


def compare_documents(first_text: str, second_text: str) -> dict:
    def sample(text: str) -> str:
        words = text.split()
        return " ".join(words[:22000])

    prompt = f"""
Compare the two documents using ONLY their supplied text.
Do not invent similarities or differences. Mark uncertainty if a statement is not explicit.
Return valid JSON with exactly these keys:
- overview
- similarities (array)
- differences (array)
- changed_information (array)
- missing_or_additional (array)
- important_changes (array)
- conclusion

DOCUMENT 1:
{sample(first_text)}

DOCUMENT 2:
{sample(second_text)}
"""
    result = generate_json(prompt)
    required = {
        "overview", "similarities", "differences", "changed_information",
        "missing_or_additional", "important_changes", "conclusion",
    }
    if (
        not isinstance(result, dict)
        or not required.issubset(result)
        or not isinstance(result["overview"], str)
        or not isinstance(result["conclusion"], str)
        or any(
            not isinstance(result[key], list)
            or any(not isinstance(item, str) for item in result[key])
            for key in (
                "similarities",
                "differences",
                "changed_information",
                "missing_or_additional",
                "important_changes",
            )
        )
    ):
        raise GeminiError("Gemini returned an invalid comparison structure")
    return result
