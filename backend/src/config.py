from pydantic_settings import BaseSettings , SettingsConfigDict
from pydantic import BaseModel

class PostgresSettings(BaseSettings):
    url: str 
    user: str
    password: str
    host: str
    database1: str
    database2: str
    port: int
    model_config = SettingsConfigDict(
        env_prefix = "POSTGRES_",
        env_file = ".env",
        extra="ignore",
    )
postgres_settings = PostgresSettings()


class RedisSettings(BaseSettings):
    host: str
    port: int
    password: str
    db: int

    model_config = SettingsConfigDict(
        env_prefix = "REDIS_",
        env_file = ".env",
        extra="ignore",
    )
redis_settings = RedisSettings()


class JWTSettings(BaseSettings):
    secret: str
    algorithm: str

    model_config = SettingsConfigDict(
        env_prefix = "JWT_" ,
        env_file = ".env",
        extra="ignore",
    )
jwt_settings = JWTSettings()


class ResendSettings(BaseSettings):
    api_key: str

    model_config = SettingsConfigDict(
        env_prefix="RESEND_",
        env_file=".env",
        extra="ignore",
        )
resend_settings = ResendSettings()


class FrontendSettings(BaseSettings):
    url: str

    model_config = SettingsConfigDict(
        env_prefix="FRONTEND_",
        env_file=".env",
        extra="ignore",
        )
frontend_settings = FrontendSettings()

class AuthTokenSettings(BaseModel):
    refresh_token : str = 'X_REFRESH_TOKEN'
    verification_token : str = 'X_VER_TOKEN'
auth_token_settings = AuthTokenSettings()

class AuthSettings(BaseModel):
    otp_exp_time: int = 90
    access_token_exp_time: str = '5s'
    details_exp_time: int = 60*10
auth_settings = AuthSettings()  