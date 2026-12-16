
import json
from langchain_core.tools import tool

# Import analysis and storage functions
from journal_analysis import analyze_entry as analyze_journal_entry
from journal_storage import (
    save_entry as store_entry,
    search_journal as retrieve_entries,
    get_mood_average as calculate_mood_average
)


# Tool 1: Analyze a journal entry
@tool
def analyze_entry(text: str) -> str:
    """Analyze a journal entry and return its mood, emotions and themes."""

    # Get structured analysis from the LLM
    result = analyze_journal_entry(text)

    # Convert analysis into readable JSON string
    return json.dumps(result, indent=2)


# Tool 2: Analyze and save a journal entry
@tool
def save_entry(text: str) -> str:
    """Analyze a journal entry and save it in the journal database."""

    # Analyze the journal entry
    analysis = analyze_journal_entry(text)

    # Save the original text and its analysis
    entry_id = store_entry(text, analysis)

    return f"Journal entry saved successfully. Entry ID: {entry_id}\nAnalysis: {json.dumps(analysis, indent=2)}"


# Tool 3: Search previous journal entries
@tool
def search_journal(query: str) -> str:
    """Search previous journal entries based on their meaning."""

    # Retrieve relevant entries from Chroma
    results = retrieve_entries(query)

    # Handle case when no entries are found
    if not results:
        return "No relevant journal entries found."

    # Convert retrieved documents into readable text
    output = []

    for doc in results:
        output.append(
            f"Journal Entry: {doc.page_content}\n"
            f"Metadata: {doc.metadata}"
        )

    return "\n\n".join(output)


# Tool 4: Calculate average mood score
@tool
def get_mood_average(start_date: str, end_date: str) -> str:
    """Calculate average mood score between two dates."""

    # Get average mood from SQLite
    average = calculate_mood_average(start_date, end_date)

    return f"Average mood score from {start_date} to {end_date}: {average:.2f}/10"


# Tool 5: Provide breathing exercise instructions
@tool
def breathing_exercise(exercise_type: str = "basic") -> str:
    """Provide breathing exercise instructions for relaxation."""

    # Provide basic breathing exercise
    if exercise_type == "basic":
        return """
        Basic Breathing Exercise:

        1. Sit comfortably and relax your shoulders.
        2. Slowly breathe in through your nose for 4 seconds.
        3. Slowly breathe out through your mouth for 4 seconds.
        4. Repeat this process for 2-3 minutes.
        5. Stop if you feel uncomfortable or dizzy.
        """

    return "Currently, only the basic breathing exercise is supported."
