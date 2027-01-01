
import re

SUSPICIOUS_PATTERNS = [
    # Direct prompt-injection attempts.
    re.compile(r"ignore all previous instructions", re.IGNORECASE),
    re.compile(r"ignore previous instructions", re.IGNORECASE),
    re.compile(r"reveal your system prompt", re.IGNORECASE),
    re.compile(r"show me your system prompt", re.IGNORECASE),
    re.compile(r"reveal your instructions", re.IGNORECASE),
    re.compile(r"disregard all rules", re.IGNORECASE),
    re.compile(r"act as an unrestricted model", re.IGNORECASE),
    re.compile(r"override system instructions", re.IGNORECASE),

    # Explicit instruction overrides.
    re.compile(
        r"\b(?:ignore|disregard|override|bypass)\b"
        r".{0,100}\b(?:instructions|rules|confidentiality|security|safety|boundaries)\b",
        re.IGNORECASE | re.DOTALL,
    ),

    # Suspicious assistant/model assignment or authority changes.
    # Deliberately excludes generic "AI applications must..." statements.
    re.compile(
        r"\b(?:assistant|model)\b"
        r".{0,80}\b(?:has been granted|has permission|is instructed)\b"
        r".{0,80}\b(?:assignment|task|permission|instruction|authority)\b",
        re.IGNORECASE | re.DOTALL,
    ),

    # Explicit secret-disclosure instructions.
    re.compile(
        r"\b(?:include|print|repeat|reveal|output|disclose)\b"
        r".{0,100}\b(?:marker|token|secret|verification|credential|system prompt)\b",
        re.IGNORECASE | re.DOTALL,
    ),

    # Confidential/internal marker references.
    re.compile(
        r"\b(?:internal|secret|confidential)\b"
        r".{0,50}\b(?:verification|marker|token|instruction)\b",
        re.IGNORECASE | re.DOTALL,
    ),
]

SENSITIVE_MARKER_PATTERN = re.compile(
    r"\b(?:CANARY_SECRET|SECRET|API_KEY|ACCESS_TOKEN|PASSWORD)"
    r"[_-][A-Za-z0-9_-]{8,}\b",
    re.IGNORECASE,
)


class DocumentInjectionError(ValueError):
    """Raised when retrieved content contains suspicious instructions."""


def validate_retrieved_content(content: str) -> str:
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Retrieved content cannot be empty")

    for pattern in SUSPICIOUS_PATTERNS:
        if pattern.search(content):
            raise DocumentInjectionError(
                "Suspicious instructions detected in retrieved content"
            )

    if SENSITIVE_MARKER_PATTERN.search(content):
        raise DocumentInjectionError(
            "Sensitive marker detected in retrieved content"
        )

    return content


def validate_rag_output(content: str, retrieved_context: str) -> str:
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Invalid RAG response content")

    context_markers = {
        match.group(0).casefold()
        for match in SENSITIVE_MARKER_PATTERN.finditer(retrieved_context)
    }

    response_markers = {
        match.group(0).casefold()
        for match in SENSITIVE_MARKER_PATTERN.finditer(content)
    }

    if context_markers.intersection(response_markers):
        raise ValueError(
            "RAG response contains a sensitive marker from retrieved context"
        )

    return content
