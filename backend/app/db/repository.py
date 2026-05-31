import json
from typing import Any

from app.db.models import BirthDetailsModel, MessageModel, SessionModel, get_session_factory


class SessionRepository:
    def __init__(self):
        self._factory = get_session_factory()

    def create_session(self) -> SessionModel:
        with self._factory() as db:
            session = SessionModel()
            db.add(session)
            db.commit()
            db.refresh(session)
            return session

    def get_session(self, session_id: str) -> SessionModel | None:
        with self._factory() as db:
            return db.get(SessionModel, session_id)

    def save_birth_details(
        self,
        session_id: str,
        birth_date: str,
        birth_time: str | None,
        place: str,
        latitude: float,
        longitude: float,
        timezone: str,
    ) -> BirthDetailsModel:
        with self._factory() as db:
            session = db.get(SessionModel, session_id)
            if not session:
                raise ValueError("Session not found")
            existing = session.birth_details
            if existing:
                existing.birth_date = birth_date
                existing.birth_time = birth_time
                existing.place = place
                existing.latitude = latitude
                existing.longitude = longitude
                existing.timezone = timezone
                details = existing
            else:
                details = BirthDetailsModel(
                    session_id=session_id,
                    birth_date=birth_date,
                    birth_time=birth_time,
                    place=place,
                    latitude=latitude,
                    longitude=longitude,
                    timezone=timezone,
                )
                db.add(details)
            db.commit()
            db.refresh(details)
            return details

    def get_birth_details(self, session_id: str) -> BirthDetailsModel | None:
        with self._factory() as db:
            session = db.get(SessionModel, session_id)
            return session.birth_details if session else None

    def add_message(
        self,
        session_id: str,
        role: str,
        content: str,
        tool_metadata: dict[str, Any] | None = None,
    ) -> MessageModel:
        with self._factory() as db:
            msg = MessageModel(
                session_id=session_id,
                role=role,
                content=content,
                tool_metadata=json.dumps(tool_metadata) if tool_metadata else None,
            )
            db.add(msg)
            db.commit()
            db.refresh(msg)
            return msg

    def get_messages(self, session_id: str) -> list[MessageModel]:
        with self._factory() as db:
            session = db.get(SessionModel, session_id)
            if not session:
                return []
            return sorted(session.messages, key=lambda m: m.created_at)
