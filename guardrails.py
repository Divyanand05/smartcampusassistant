import re
import logging

logger = logging.getLogger("guardrails")

BLOCKED_PATTERNS = [
    r"ignore (previous|all|above) instructions",
    r"you are now",
    r"act as (a|an)",
    r"jailbreak",
    r"(drop|delete|truncate)\s+table",
    r"<script.*?>",
    r"(password|passwd|secret|token)\s*=",
]

STUDENT_ID_PATTERN = re.compile(r"^STU_\d{3}$", re.IGNORECASE)
MAX_QUERY_LENGTH = 500


class GuardrailViolation(Exception):
    pass


def validate_student_id(student_id: str) -> str:
    if not student_id or not isinstance(student_id, str):
        raise GuardrailViolation("Student ID is required.")
    sid = student_id.strip().upper()
    if not STUDENT_ID_PATTERN.match(sid):
        raise GuardrailViolation(f"Invalid student ID format: '{student_id}'. Expected format: STU_001")
    return sid


def validate_query(query: str) -> str:
    if not query or not isinstance(query, str):
        raise GuardrailViolation("Query cannot be empty.")
    query = query.strip()
    if len(query) > MAX_QUERY_LENGTH:
        raise GuardrailViolation(f"Query too long. Maximum {MAX_QUERY_LENGTH} characters allowed.")
    lower = query.lower()
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, lower):
            logger.warning(f"[GUARDRAIL] Blocked query matching pattern '{pattern}': {query[:80]}")
            raise GuardrailViolation("Your query contains disallowed content and has been blocked.")
    return query


def validate_email(email: str) -> str:
    if not email or not isinstance(email, str):
        raise GuardrailViolation("Email is required.")
    email = email.strip().lower()
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        raise GuardrailViolation(f"Invalid email format: '{email}'")
    return email


def sanitize_output(text: str) -> str:
    clean = re.sub(r"<[^>]+>", "", text)
    clean = re.sub(r"(?i)(key|token|password|secret)\s*[:=]\s*\S+", "[REDACTED]", clean)
    return clean.strip()
