from pydantic import BaseModel

class RegisterUser(BaseModel):
    name: str | None = None
    email: EmailStr
    password: str


class LoginRequest(BaseModel):
    email: str
    password: str
