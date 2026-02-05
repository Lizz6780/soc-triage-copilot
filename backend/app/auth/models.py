from pydantic import BaseModel

class LoginRequest(BaseModel):
    username: str
    password: str

class RefreshRequest(BaseModel):
    refresh_token: str

class UserProfile(BaseModel):
    username: str
    role: str

class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str
    user: UserProfile

class RoleUpdate(BaseModel):
    role: str

class CreateUser(BaseModel):
    username: str
    password: str
    role: str

class AuditEntry(BaseModel):
    actor: str
    action: str
    target: str
    detail: str | None = None
    created_at: str

