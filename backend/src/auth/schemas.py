from pydantic import BaseModel

class LoginUser(BaseModel):
    username: str    
    password: str

class SignupUser(BaseModel):
    username: str
    password: str
    full_name: str
    email: str

class VerifyOTP(BaseModel):
    otp: str