from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.agent.tools.geocode import geocode_place_impl
from app.db.repository import SessionRepository

router = APIRouter(tags=["sessions"])
repo = SessionRepository()


class BirthDetailsRequest(BaseModel):
    birth_date: str = Field(..., pattern=r"^\d{4}-\d{2}-\d{2}$")
    birth_time: str | None = Field(None, pattern=r"^(\d{2}:\d{2})?$")
    place: str = Field(..., min_length=2, max_length=255)


class SessionResponse(BaseModel):
    id: str


class MessageResponse(BaseModel):
    role: str
    content: str
    tool_metadata: dict | None = None


class BirthDetailsResponse(BaseModel):
    birth_date: str
    birth_time: str | None
    place: str
    latitude: float
    longitude: float
    timezone: str


@router.post("/sessions", response_model=SessionResponse)
def create_session():
    session = repo.create_session()
    return SessionResponse(id=session.id)


@router.get("/sessions/{session_id}/messages", response_model=list[MessageResponse])
def get_messages(session_id: str):
    if not repo.get_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    messages = repo.get_messages(session_id)
    import json

    return [
        MessageResponse(
            role=m.role,
            content=m.content,
            tool_metadata=json.loads(m.tool_metadata) if m.tool_metadata else None,
        )
        for m in messages
    ]


@router.get("/sessions/{session_id}/birth", response_model=BirthDetailsResponse | None)
def get_birth(session_id: str):
    if not repo.get_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")
    bd = repo.get_birth_details(session_id)
    if not bd:
        return None
    return BirthDetailsResponse(
        birth_date=bd.birth_date,
        birth_time=bd.birth_time,
        place=bd.place,
        latitude=bd.latitude,
        longitude=bd.longitude,
        timezone=bd.timezone,
    )


@router.put("/sessions/{session_id}/birth", response_model=BirthDetailsResponse)
def save_birth(session_id: str, body: BirthDetailsRequest):
    if not repo.get_session(session_id):
        raise HTTPException(status_code=404, detail="Session not found")

    geo = geocode_place_impl(body.place)
    if "error" in geo:
        raise HTTPException(status_code=400, detail=geo["error"])

    try:
        from datetime import datetime

        datetime.strptime(body.birth_date, "%Y-%m-%d")
        if body.birth_time:
            datetime.strptime(body.birth_time, "%H:%M")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    bd = repo.save_birth_details(
        session_id=session_id,
        birth_date=body.birth_date,
        birth_time=body.birth_time,
        place=body.place,
        latitude=geo["latitude"],
        longitude=geo["longitude"],
        timezone=geo["timezone"],
    )
    return BirthDetailsResponse(
        birth_date=bd.birth_date,
        birth_time=bd.birth_time,
        place=bd.place,
        latitude=bd.latitude,
        longitude=bd.longitude,
        timezone=bd.timezone,
    )
