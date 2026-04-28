import logging
import time
import uuid
import json
from typing import Optional
from functools import wraps


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        log_obj = {
            "timestamp": self.formatTime(record),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        if hasattr(record, "extra"):
            log_obj.update(record.extra)
        return json.dumps(log_obj)


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    logger = logging.getLogger(name)
    if logger.handlers:
        return logger
    logger.setLevel(level)
    fh = logging.FileHandler("campus_system.log", encoding="utf-8")
    fh.setFormatter(JsonFormatter())
    logger.addHandler(fh)
    ch = logging.StreamHandler()
    ch.setFormatter(logging.Formatter("[%(levelname)s] %(name)s: %(message)s"))
    logger.addHandler(ch)
    return logger


_traces: list = []
MAX_TRACES = 500


def start_trace(operation: str, metadata: Optional[dict] = None) -> dict:
    trace = {
        "trace_id": uuid.uuid4().hex[:12],
        "operation": operation,
        "start_time": time.time(),
        "metadata": metadata or {},
        "status": "in_progress",
        "duration_ms": None,
    }
    _traces.append(trace)
    if len(_traces) > MAX_TRACES:
        _traces.pop(0)
    return trace


def end_trace(trace: dict, status: str = "success", error: Optional[str] = None):
    trace["duration_ms"] = round((time.time() - trace["start_time"]) * 1000, 2)
    trace["status"] = status
    if error:
        trace["error"] = error


def get_traces(limit: int = 50) -> list:
    return _traces[-limit:]


def traced(operation_name: Optional[str] = None):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            op = operation_name or func.__name__
            trace = start_trace(op, {"args_count": len(args)})
            logger = setup_logger("tracer")
            try:
                result = func(*args, **kwargs)
                end_trace(trace, status="success")
                logger.info(f"TRACE OK | {op} | {trace['duration_ms']}ms")
                return result
            except Exception as e:
                end_trace(trace, status="error", error=str(e))
                logger.error(f"TRACE ERR | {op} | {e}")
                raise
        return wrapper
    return decorator


system_logger = setup_logger("campus.system")
