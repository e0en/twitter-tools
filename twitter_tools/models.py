from dataclasses import dataclass
from datetime import datetime


@dataclass
class Post:
    id: str
    text: str
    author_id: str
    author_username: str | None = None
    created_at: datetime | None = None
    is_accessible: bool | None = None
