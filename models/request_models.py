from datetime import datetime, timezone

from pydantic import BaseModel, field_validator


class StartRequest(BaseModel):
    phone: str



class VerifyRequest(BaseModel):
    phone: str
    code: str

class SendRequest(BaseModel):
    session_string: str
    to: str
    message: str


class LogoutRequest(BaseModel):
    session_string: str

class CheckRepliesRequest(BaseModel):
    session_string: str
    phones: list[str]
    limit: int = 10
    after_date: datetime | None = None

    @field_validator('after_date', mode='before')
    @classmethod
    def ensure_timezone(cls, v):
        if v is None:
            return v
        if isinstance(v, datetime) and v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v
    

class ConfirmationRequest(BaseModel):
    session_string: str
    phones: list[str]
    message: str = "📬 Deseja continuar recebendo mensagens?"
