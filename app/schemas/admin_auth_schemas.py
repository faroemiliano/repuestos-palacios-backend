from pydantic import BaseModel


class GoogleLoginRequest(BaseModel):
    credential: str


class AdminTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"