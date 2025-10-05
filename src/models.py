from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Consultation:
    id: str
    title: str
    category: str
    description: str
    audio_file: str


@dataclass
class UserSession:
    user_id: int
    messages: List[str] = field(default_factory=list)
    question_count: int = 0
    context_ready: bool = False
    
    def add_message(self, message: str):
        self.messages.append(message)
    
    def get_full_context(self) -> str:
        return "\n".join(self.messages)
