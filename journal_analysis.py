from typing import TypedDict, Annotated, Literal
from config import get_llm


# ddefine the structure of journal analysis
class JournalAnalysis(TypedDict):
    summary: Annotated[str, "A short summary of the journal entry"]
    mood_score: Annotated[int, "Mood score between 1 and 10"]
    mood: Annotated[str, "Main mood of the user"]
    emotions: Annotated[list[str], "Emotions detected in the entry"]
    key_themes: Annotated[list[str], "Important topics discussed"]
    sentiment: Annotated[
        Literal["positive", "negative", "neutral", "mixed"],
        "Overall sentiment of the journal entry"
    ]


# Analyze the journal entry using the LLM
def analyze_entry(text: str) -> JournalAnalysis:

    llm = get_llm()

    # Tell the LLM to return the defined structure
    structured_llm = llm.with_structured_output(JournalAnalysis)

    # Give instructions for analyzing journal entries
    prompt = f"""
    Analyze the following journal entry carefully.

    1. Write a short summary.
    2. Give a mood score between 1 and 10.
       1 means extremely negative mood.
       10 means extremely positive mood.
    3. Identify the main mood.
    4. Detect the emotions.
    5. Identify the key themes.
    6. Classify the overall sentiment as positive,
       negative, neutral, or mixed.

    Journal Entry:
    {text}
    """

    # Generate structured analysis
    result = structured_llm.invoke(prompt)

    return result
