import time
import json
from datetime import datetime, timedelta
from django.utils import timezone

class ExamTimer:
    """Server-authoritative exam timer."""
    
    def __init__(self, examination_id: int, start_time: datetime, duration_minutes: int):
        self.examination_id = examination_id
        self.start_time = start_time
        self.duration_minutes = duration_minutes
        self.end_time = start_time + timedelta(minutes=duration_minutes)
        self._submission_time: Optional[datetime] = None
        self._answers: Dict[int, str] = {}
        self._navigated_back: bool = False
    
    @property
    def time_remaining(self) -> timedelta:
        """Get remaining time from server perspective."""
        now = timezone.now()
        elapsed = now - self.start_time
        remaining = self.end_time - now
        # If time is up, return zero
        if remaining.total_seconds() < 0:
            return timedelta(0)
        return max(timedelta(0), remaining)
    
    @property
    def is_expired(self) -> bool:
        """Check if exam time has expired."""
        return timezone.now() >= self.end_time
    
    @property
    def has_submitted(self) -> bool:
        """Check if exam was submitted."""
        return self._submission_time is not None
    
    def record_answer(self, question_id: int, answer: str) -> None:
        """Record a student answer (server-authoritative)."""
        self._answers[question_id] = answer
    
    def get_answers(self) -> Dict[int, str]:
        """Get all recorded answers."""
        return self._answers.copy()
    
    def submit(self) -> dict:
        """Submit the exam and return results."""
        self._submission_time = timezone.now()
        
        return {
            "submitted_at": self._submission_time.isoformat(),
            "answers": self._answers,
            "time_remaining_seconds": max(0, int((self.end_time - timezone.now()).total_seconds())),
            "was_timed_out": self.is_expired
        }
    
    def can_attempt_more(self, max_attempts: int = 1) -> bool:
        """Check if student can attempt again."""
        if not self.has_submitted:
            return True
        return False
