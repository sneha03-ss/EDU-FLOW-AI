import re
from typing import Literal

IntentType = Literal["greeting", "casual_chat", "course_inquiry", "admission_intent", "fees_inquiry", "career_guidance", "general"]


GREETING_PATTERNS = [
    r"\b(hi|hello|hey|howdy|good morning|good evening|good afternoon|greetings|sup|what's up|wassup)\b"
]

COURSE_PATTERNS = [
    r"\b(course|program|curriculum|syllabus|module|subject|learn|study|training|certification|degree|diploma)\b",
    r"\b(ai|machine learning|data science|web dev|python|java|mba|bba|bca|mca|engineering|design|marketing)\b",
    r"\b(what courses|available courses|course list|courses offered)\b"
]

ADMISSION_PATTERNS = [
    r"\b(admission|enroll|register|join|apply|application|intake|start|begin)\b",
    r"\b(how to join|how to apply|sign up|get started|i want to join|i want to enroll)\b"
]

FEES_PATTERNS = [
    r"\b(fee|fees|cost|price|pricing|charges|payment|scholarship|discount|offer|emi|installment)\b",
    r"\b(how much|total cost|fee structure|what is the fee)\b"
]

CAREER_PATTERNS = [
    r"\b(career|job|salary|placement|hiring|internship|opportunity|future|prospect|scope|market)\b",
    r"\b(what after|after course|job prospects|career options|career guidance|career path)\b"
]

CASUAL_PATTERNS = [
    r"\b(how are you|what are you|who are you|tell me about yourself|your name|are you human|are you real|what can you do)\b",
    r"\b(thanks|thank you|okay|ok|cool|great|nice|awesome|sure|got it|understood|alright)\b"
]


def detect_intent(message: str) -> IntentType:
    """Detect the user's intent from their message."""
    msg_lower = message.lower().strip()

    # Check greeting
    for pattern in GREETING_PATTERNS:
        if re.search(pattern, msg_lower):
            return "greeting"

    # Check admission intent (higher priority than course)
    for pattern in ADMISSION_PATTERNS:
        if re.search(pattern, msg_lower):
            return "admission_intent"

    # Check fees inquiry
    for pattern in FEES_PATTERNS:
        if re.search(pattern, msg_lower):
            return "fees_inquiry"

    # Check career guidance
    for pattern in CAREER_PATTERNS:
        if re.search(pattern, msg_lower):
            return "career_guidance"

    # Check course inquiry
    for pattern in COURSE_PATTERNS:
        if re.search(pattern, msg_lower):
            return "course_inquiry"

    # Check casual chat
    for pattern in CASUAL_PATTERNS:
        if re.search(pattern, msg_lower):
            return "casual_chat"

    return "general"


def should_trigger_lead_capture(intent: IntentType, message: str, chat_history: list) -> bool:
    """Determine if we should start the lead capture flow."""
    high_intent_types = {"admission_intent", "fees_inquiry"}

    if intent in high_intent_types:
        return True

    # If user has asked about courses/fees more than once
    course_fee_count = sum(
        1 for msg in chat_history
        if msg.get("role") == "user" and
        any(re.search(p, msg.get("content", "").lower()) for p in FEES_PATTERNS + COURSE_PATTERNS)
    )

    if course_fee_count >= 2 and intent in {"course_inquiry", "career_guidance"}:
        return True

    return False


def get_suggested_followup(intent: IntentType) -> str | None:
    """Get a suggested follow-up prompt based on intent."""
    followups = {
        "course_inquiry": "Would you like to know more about course fees or enrollment process?",
        "fees_inquiry": "Shall I connect you with our admissions team for a personalized fee breakdown?",
        "career_guidance": "Would you like to explore which course best matches your career goals?",
        "admission_intent": "Great! Let me help you get started. May I know your name?",
    }
    return followups.get(intent)




