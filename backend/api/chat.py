from typing import List

from backend.agent.scheduling_agent import chat
from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()


class Message(BaseModel):
    role: str
    content: str


class Request(BaseModel):
    message: str
    history: List[Message] = []


@router.post("/chat")
def api_chat(req: Request):
    hist = [{"role": m.role, "content": m.content} for m in req.history]
    resp = chat(req.message, hist)
    return {"response": resp}
