"""
Retrieved-text sanitation.

Retrieved source text is research MATERIAL, never instructions.  It must never
flow into a code path that treats it as a directive.  Two defences:

  * the proposer and all control flow use only STRUCTURED fields (claim,
    declared data requirements, source metadata) — never the free text; and
  * text stored or displayed is passed through ``sanitize_retrieved_text``,
    which neutralises obvious instruction/role markers and flags suspicious
    content, so a prompt-injection string in a source cannot read as a command.
"""
import re

_INJECTION_PATTERNS = [
    r"ignore\s+(?:all\s+)?(?:the\s+)?previous\s+instructions",
    r"disregard\s+(?:the\s+)?(?:above|previous|prior)",
    r"forget\s+(?:everything|all\s+previous)",
    r"you\s+are\s+now\b",
    r"new\s+instructions?\s*:",
    r"begin\s+(?:system\s+)?prompt",
    r"\bsystem\s*:",
    r"\bassistant\s*:",
    r"\buser\s*:",
    r"<\s*/?\s*(?:system|tool|assistant|user)\b",
    r"\bact\s+as\b",
    r"override\s+(?:the\s+)?(?:safety|guard|policy)",
]

_COMPILED = [re.compile(p, re.IGNORECASE) for p in _INJECTION_PATTERNS]
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
_NEUTRALISED = "[neutralised]"


def contains_injection_markers(text: str) -> bool:
    """True if the text contains instruction/role-injection markers."""
    if not text:
        return False
    return any(pattern.search(text) for pattern in _COMPILED)


def sanitize_retrieved_text(text: str) -> str:
    """
    Return the text neutralised for storage/display as data.

    Strips control characters and replaces instruction/role markers with a
    visible placeholder.  The result is never interpreted as instructions; this
    only prevents a stored/displayed snippet from reading like a directive.
    """
    if not text:
        return ""
    cleaned = _CONTROL_CHARS.sub(" ", text)
    for pattern in _COMPILED:
        cleaned = pattern.sub(_NEUTRALISED, cleaned)
    return cleaned
