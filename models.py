from dataclasses import dataclass


@dataclass
class Message:
    id: int
    username: str
    message: str
    timestamp: str
