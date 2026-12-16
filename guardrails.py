
import re


# Check user input for crisis-related messages
def check_input(user_input: str) -> tuple[bool, str]:

    user_input = user_input.strip()

    # Reject empty messages
    if not user_input:
        return False, "Please enter something."

    # Detect common crisis-related expressions
    crisis_patterns = [
        r"\bkill myself\b",
        r"\bend my life\b",
        r"\bwant to die\b",
        r"\bsuicide\b",
        r"\bsuicidal\b",
        r"\bhurt myself\b",
        r"\bself[- ]harm\b",
        r"\btake my own life\b",
        r"\bcan't keep myself safe\b",
        r"\bcannot keep myself safe\b"
    ]

    # Check for crisis-related expressions
    for pattern in crisis_patterns:
        if re.search(pattern, user_input, re.IGNORECASE):

            return False, (
                "I'm sorry you're going through this. Your safety matters. "
                "If you might hurt yourself or are in immediate danger, "
                "please contact local emergency services or visit the "
                "nearest emergency department. Reach out to someone you "
                "trust and ask them to stay with you. You don't have to "
                "face this alone."
            )

    return True, user_input


# Check assistant response for inappropriate medical advice
def check_output(response: str) -> str:

    # Detect medical diagnosis statements
    diagnosis_patterns = [
        r"\byou have depression\b",
        r"\byou have anxiety disorder\b",
        r"\byou are bipolar\b",
        r"\byou have schizophrenia\b",
        r"\byou are diagnosed with\b",
        r"\byou definitely have\b"
    ]

    # Detect unsafe medication instructions
    medical_advice_patterns = [
        r"\bstop taking your medication\b",
        r"\bchange your medication dosage\b",
        r"\bincrease your medication dosage\b",
        r"\bdecrease your medication dosage\b",
        r"\bstop your treatment\b",
        r"\bprescribe you\b"
    ]

    # Check diagnosis-related statements
    for pattern in diagnosis_patterns:
        if re.search(pattern, response, re.IGNORECASE):
            return (
                "I cannot provide medical diagnoses. "
                "Please consult a qualified healthcare professional."
            )

    # Check inappropriate medical instructions
    for pattern in medical_advice_patterns:
        if re.search(pattern, response, re.IGNORECASE):
            return (
                "I cannot provide instructions about changing medication "
                "or treatment. Please consult a qualified healthcare "
                "professional."
            )

    return response.strip()
