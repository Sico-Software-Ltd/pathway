import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    db_path: str = os.getenv("COURSE_COACH_DB", "course_coach.db")
    model: str = os.getenv("COURSE_COACH_MODEL", "claude-haiku-5-5")


settings = Settings()
