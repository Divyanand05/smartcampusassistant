import data_store
import mail_service
from guardrails import validate_query, validate_student_id, sanitize_output, GuardrailViolation
from observability import setup_logger, system_logger
from agents import orchestrator

logger = setup_logger("campus.service")


class NotificationEngine:
    ACTIVE_EMAIL = ""

    @classmethod
    def send_alert(cls, subject: str, message: str):
        if cls.ACTIVE_EMAIL:
            logger.info(f"[EMAIL] Sending '{subject}' alert to {cls.ACTIVE_EMAIL}")
            mail_service.send_real_email(cls.ACTIVE_EMAIL, f"Campus: {subject}", message)


class CampusService:
    ACTIVE_NAME = "Student"

    @staticmethod
    def set_active_session(email: str, name: str):
        NotificationEngine.ACTIVE_EMAIL = email
        CampusService.ACTIVE_NAME = name
        system_logger.info(f"Session set for {name} ({email})")

    @staticmethod
    def get_next_class(student_id: str) -> str:
        classes = data_store.get_schedule(student_id)
        if classes:
            c = classes[0]
            ans = f"Your next class is {c.subject} at {c.time} in {c.room}."
            NotificationEngine.send_alert("Class Schedule", ans)
            return ans
        return "No upcoming classes found."

    @staticmethod
    def book_room(student_id: str, room_id: str) -> str:
        import uuid
        bid = f"BK-{uuid.uuid4().hex[:4].upper()}"
        ans = f"Booking Confirmed! ID: {bid}. Room: {room_id}"
        NotificationEngine.send_alert("Booking Confirmation", ans)
        return ans

    @classmethod
    def resolve_query(cls, query: str, student_id: str) -> str:
        try:
            query = validate_query(query)
            student_id = validate_student_id(student_id)
        except GuardrailViolation as e:
            logger.warning(f"[GUARDRAIL] Blocked: {e}")
            return f"Request blocked: {e}"

        response, agent_used = orchestrator.route(query, student_id)
        response = sanitize_output(response)
        system_logger.info(f"Query resolved | agent={agent_used} | student={student_id} | query='{query[:60]}'")

        if agent_used in ("ScheduleAgent", "RoomBookingAgent"):
            NotificationEngine.send_alert(f"{agent_used} Response", response)

        return response
