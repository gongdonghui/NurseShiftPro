from pydantic import BaseModel


class AnonymousLoginRequest(BaseModel):
    display_name: str


class RefreshRequest(BaseModel):
    refresh_token: str


class TokenPayload(BaseModel):
    sub: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserRead"


from app.schemas.user import UserRead  # noqa: E402

TokenPair.model_rebuild()
