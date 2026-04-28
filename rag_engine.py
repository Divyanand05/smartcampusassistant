"""
RAG Engine - Retrieval-Augmented Generation
Provides a simple vector-like knowledge base using TF-IDF cosine similarity
to retrieve relevant campus knowledge before generating responses.
"""

import math
import re
from typing import List, Tuple

# --- Campus Knowledge Base (documents to retrieve from) ---
KNOWLEDGE_BASE = [
    {"id": "kb_001", "topic": "library", "text": "The campus library is open Monday to Saturday from 8 AM to 9 PM. It has over 50,000 books and digital resources. Located in Block A, Ground Floor."},
    {"id": "kb_002", "topic": "cafeteria", "text": "The cafeteria is open from 7 AM to 8 PM daily. It serves breakfast, lunch, and dinner. Located near the main gate in Block B."},
    {"id": "kb_003", "topic": "wifi", "text": "Campus WiFi SSID is CampusNet. Students can connect using their student ID as username and their date of birth as password."},
    {"id": "kb_004", "topic": "exam", "text": "Exam schedules are posted on the student portal 3 weeks before exams. Mid-terms are in Week 8 and finals are in Week 16."},
    {"id": "kb_005", "topic": "fees", "text": "Tuition fees are due on the 1st of each semester. Late payment incurs a 5% penalty. Pay via the student portal or at the finance office in Admin Block."},
    {"id": "kb_006", "topic": "sports", "text": "The sports complex includes a gym, swimming pool, and basketball courts. Open daily from 6 AM to 10 PM. Students need to show their ID card."},
    {"id": "kb_007", "topic": "health", "text": "The campus health center is open 24/7 for emergencies. Regular consultations are from 9 AM to 5 PM. Located in Block C near the hostel."},
    {"id": "kb_008", "topic": "parking", "text": "Student parking is available in Lot D and Lot E. A parking sticker is required and can be obtained from the security office."},
    {"id": "kb_009", "topic": "hostel", "text": "On-campus hostels are available for outstation students. Apply through the student portal before the semester starts. Hostel warden contact: warden@campus.edu."},
    {"id": "kb_010", "topic": "placement", "text": "The placement cell assists students with internships and job placements. Located in Block F. Contact placement@campus.edu for appointments."},
]


def _tokenize(text: str) -> List[str]:
    """Lowercase and split text into tokens."""
    return re.findall(r'\b\w+\b', text.lower())


def _tf(tokens: List[str]) -> dict:
    """Compute term frequency."""
    freq = {}
    for t in tokens:
        freq[t] = freq.get(t, 0) + 1
    total = len(tokens) or 1
    return {t: c / total for t, c in freq.items()}


def _cosine_similarity(vec_a: dict, vec_b: dict) -> float:
    """Compute cosine similarity between two TF vectors."""
    common = set(vec_a) & set(vec_b)
    if not common:
        return 0.0
    dot = sum(vec_a[t] * vec_b[t] for t in common)
    mag_a = math.sqrt(sum(v ** 2 for v in vec_a.values()))
    mag_b = math.sqrt(sum(v ** 2 for v in vec_b.values()))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def retrieve(query: str, top_k: int = 2, threshold: float = 0.05) -> List[dict]:
    """
    Retrieve the most relevant knowledge base entries for a given query.
    Returns a list of matched documents above the similarity threshold.
    """
    query_vec = _tf(_tokenize(query))
    scored: List[Tuple[float, dict]] = []

    for doc in KNOWLEDGE_BASE:
        doc_vec = _tf(_tokenize(doc["text"]))
        score = _cosine_similarity(query_vec, doc_vec)
        if score >= threshold:
            scored.append((score, doc))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [doc for _, doc in scored[:top_k]]


def augment_response(query: str, base_answer: str) -> str:
    """
    Augment a base answer with retrieved knowledge context.
    If relevant docs are found, prepend the retrieved context.
    """
    docs = retrieve(query)
    if not docs:
        return base_answer

    context = " | ".join(d["text"] for d in docs)
    return f"{base_answer}\n\n[Campus Info] {context}"
