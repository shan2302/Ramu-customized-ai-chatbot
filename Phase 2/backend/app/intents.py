"""Pattern-based question intent recognition for the offline Phase 2 chatbot."""

import re

INTENT_PATTERNS = {
    "why": (
        r"\bwhy\b",
        r"\bhow did you (?:get|reach|derive|prove)\b",
        r"\bshow (?:the )?proof\b",
    ),
    "comparison": (
        r"\bcompare\b",
        r"\bdifference(?:s)? between\b",
        r"\bvs\.?\b",
        r"\bversus\b",
    ),
    "rule_question": (
        r"\beligib(?:le|ility)\b",
        r"\bcan (?:i|we|a student|[a-z]+)\b",
        r"\bpass(?:es|ed)?\b",
        r"\bprepared\b",
        r"\bprerequisite(?:s)?\b",
        r"\bready for\b",
    ),
    "module_query": (
        r"\bmodule(?:\s*\d+|s)?\b",
        r"\bunit(?:\s*\d+|s)?\b",
        r"\btopics? in\b",
        r"\bsyllabus of\b",
    ),
    "experiment_query": (
        r"\bexperiment(?:\s*\d+|s)?\b",
        r"\bpractical(?:\s*experiments?|\s*components?|s)?\b",
        r"\blab(?:\s*programs?|\s*experiments?|s)?\b",
        r"\b(?:programming\s+)?assignments?\b",
        r"\bchallenge\s+labs?\b",
    ),
    "objectives_outcomes": (
        r"\bobjectives?\b",
        r"\boutcomes?\b",
        r"\btextbooks?\b",
        r"\breferences?\b",
        r"\bresources?\b",
    ),
    "syllabus_list": (
        r"\b(?:subjects?|courses?)\b.*\b(?:5th|fifth|6th|sixth|semester|sem)\b",
        r"\b(?:5th|fifth|6th|sixth)\s*sem(?:ester)?\b.*\b(?:subjects?|courses?|syllabus|list)\b",
        r"\blist\b.*\b(?:subjects?|courses?|semester|electives?|ipcc|labs?)\b",
        r"\b(?:ipcc|open\s+electives?|professional\s+electives?|electives?|lab\s+courses?|theory\s+courses?|practical\s+courses?)\b",
    ),
    "fact_question": (
        r"\bwho\b",
        r"\bwhen\b",
        r"\bwhere\b",
        r"\bwhich\b",
        r"\bhow many\b",
        r"\bwhat type\b",
        r"\bcourse type\b",
        r"\bcourse code\b",
        r"\bwhat sem(?:ester)?\b",
        r"\bsemester\b",
    ),
    "definition": (
        r"\bwhat is\b",
        r"\bwhat are\b",
        r"\bhow (?:does|do|it)\b",
        r"\bhow\b.*\bworks?\b",
        r"\bdefine\b",
        r"\bexplain\b",
        r"\bmeaning of\b",
        r"\btell me about\b",
        r"\bdescribe\b",
    ),
}

_SYMBOLIC_RE = re.compile(r"^\s*([a-zA-Z_][a-zA-Z0-9_]*)\s*\((.*)\)\s*$")
_RULE_PREDICATES = {
    "prepared",
    "exam_eligible",
    "can_take_sixth_sem_course",
    "next_semester_course",
    "requires_practical_assessment",
}


def recognize_intent(text: str) -> str:
    """Return the matching question intent for symbolic or natural-language queries."""
    stripped = text.strip()
    symbolic_match = _SYMBOLIC_RE.match(stripped)
    if symbolic_match:
        predicate = symbolic_match.group(1).casefold()
        return "rule_question" if predicate in _RULE_PREDICATES else "fact_question"

    lowered = stripped.casefold()
    for intent, patterns in INTENT_PATTERNS.items():
        if any(re.search(pattern, lowered) for pattern in patterns):
            return intent
    return "unknown"
