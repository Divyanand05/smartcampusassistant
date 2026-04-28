"""
Multi-Agent System
Defines specialized agents that collaborate to handle student queries.
Each agent has a defined role, capability set, and reasoning loop.
"""

from observability import setup_logger, traced
from rag_engine import retrieve, augment_response
import data_store
import uuid

logger = setup_logger("campus.agents")


# ---------------------------------------------------------------------------
# Base Agent
# ---------------------------------------------------------------------------

class BaseAgent:
    """Abstract base for all campus agents."""

    name: str = "BaseAgent"
    description: str = ""

    def can_handle(self, query: str) -> bool:
        raise NotImplementedError

    def handle(self, query: str, student_id: str) -> str:
        raise NotImplementedError

    def __repr__(self):
        return f"<Agent:{self.name}>"


# ---------------------------------------------------------------------------
# Specialized Agents
# ---------------------------------------------------------------------------

class ScheduleAgent(BaseAgent):
    """Handles class schedule and timetable queries."""

    name = "ScheduleAgent"
    description = "Retrieves student class schedules and timetable information."
    KEYWORDS = ["class", "schedule", "timetable", "lecture", "next class", "where is my"]

    def can_handle(self, query: str) -> bool:
        q = query.lower()
        return any(kw in q for kw in self.KEYWORDS)

    @traced("ScheduleAgent.handle")
    def handle(self, query: str, student_id: str) -> str:
        logger.info(f"ScheduleAgent handling query for {student_id}")
        classes = data_store.get_schedule(student_id)
        if not classes:
            return "No upcoming classes found for your student ID."
        c = classes[0]
        answer = f"Your next class is {c.subject} ({c.code}) at {c.time} in {c.room} with {c.faculty}."
        return augment_response(query, answer)


class RoomBookingAgent(BaseAgent):
    """Handles room reservation requests."""

    name = "RoomBookingAgent"
    description = "Books and manages campus room reservations."
    KEYWORDS = ["book", "reserve", "room", "lab", "hall"]

    def can_handle(self, query: str) -> bool:
        q = query.lower()
        return any(kw in q for kw in self.KEYWORDS)

    @traced("RoomBookingAgent.handle")
    def handle(self, query: str, student_id: str) -> str:
        logger.info(f"RoomBookingAgent handling booking for {student_id}")
        bid = f"BK-{uuid.uuid4().hex[:4].upper()}"
        # Extract room hint from query if present
        rooms = data_store.get_rooms()
        room_id = "LAB_101"
        for rid in rooms:
            if rid.lower() in query.lower():
                room_id = rid
                break
        answer = f"Booking confirmed! ID: {bid}. Room: {room_id} is reserved for you."
        return augment_response(query, answer)


class KnowledgeAgent(BaseAgent):
    """Answers general campus knowledge questions using RAG."""

    name = "KnowledgeAgent"
    description = "Answers general campus FAQs using the knowledge base (RAG)."

    def can_handle(self, query: str) -> bool:
        # This agent is the fallback — it always tries RAG
        docs = retrieve(query, top_k=1, threshold=0.05)
        return len(docs) > 0

    @traced("KnowledgeAgent.handle")
    def handle(self, query: str, student_id: str) -> str:
        logger.info(f"KnowledgeAgent handling RAG query for {student_id}")
        docs = retrieve(query, top_k=2)
        if docs:
            context = " ".join(d["text"] for d in docs)
            return f"Based on campus information: {context}"
        return "I don't have specific information on that. Please contact the campus helpdesk."


class GreetingAgent(BaseAgent):
    """Handles greetings and small talk."""

    name = "GreetingAgent"
    description = "Handles greetings and conversational openers."
    GREETINGS = {"hi", "hello", "hey", "bye", "goodbye", "thanks", "thank you"}

    def can_handle(self, query: str) -> bool:
        return query.lower().strip() in self.GREETINGS

    def handle(self, query: str, student_id: str) -> str:
        q = query.lower().strip()
        if q in {"bye", "goodbye"}:
            return "Goodbye! Have a great day on campus."
        if q in {"thanks", "thank you"}:
            return "You're welcome! Let me know if you need anything else."
        return "Hello! I'm your Smart Campus Assistant. Ask me about your schedule, room bookings, or campus facilities."


# ---------------------------------------------------------------------------
# Orchestrator Agent (Multi-Agent Router)
# ---------------------------------------------------------------------------

class OrchestratorAgent:
    """
    Routes queries to the appropriate specialized agent.
    Implements a simple agentic reasoning loop:
      1. Receive query
      2. Evaluate each agent's capability
      3. Delegate to best-fit agent
      4. Return response
    """

    def __init__(self):
        self.agents: list[BaseAgent] = [
            GreetingAgent(),
            ScheduleAgent(),
            RoomBookingAgent(),
            KnowledgeAgent(),
        ]
        self.logger = setup_logger("campus.orchestrator")

    @traced("Orchestrator.route")
    def route(self, query: str, student_id: str) -> tuple[str, str]:
        """
        Route query to the best agent.
        Returns (response, agent_name).
        """
        self.logger.info(f"Routing query: '{query[:60]}' for student {student_id}")

        for agent in self.agents:
            if agent.can_handle(query):
                self.logger.info(f"Delegating to {agent.name}")
                response = agent.handle(query, student_id)
                return response, agent.name

        # Final fallback
        self.logger.warning(f"No agent matched query: '{query[:60]}'")
        return "I'm not sure how to help with that. Try asking about your schedule, room bookings, or campus facilities.", "Fallback"


# Singleton orchestrator
orchestrator = OrchestratorAgent()
