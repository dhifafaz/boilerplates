import re
from dotenv import dotenv_values
from pydantic.v1 import BaseSettings, Field
from dotenv import load_dotenv
from loguru import logger
import os
from typing import Literal, Optional

logger.debug("Status load env {e}", e=load_dotenv(".env", override=True))


def build_routers(routers):
    result = {}
    for router in routers.split(","):
        selected_end_point = re.findall(r"\[([^\]]+)\]", router)
        if selected_end_point:
            router = router.split("[")[0]
            result[router] = selected_end_point[0].split(":")
        else:
            result[router] = None

    return result


class BaseSetting(BaseSettings):
    MONGO_URI: str
    MONGO_DB: str
    USE_MAIN_MONGO_DB: Optional[bool] = Field(default=False)
    MAIN_MONGO_URI: Optional[str] = Field(default=None)
    MAIN_MONGO_DB: Optional[str] = Field(default=None)
    
    
    MONGO_COLLECTION_WORKSPACE: str
    MONGO_COLLECTION_WORKSPACE_FEATURE_SHARING: str
    MONGO_COLLECTION_USER: str
    MONGO_COLLECTION_ROLE: str
    MONGO_COLLECTION_GROUP: str
    MONGO_COLLECTION_CONNECTION_GROUP: str
    MONGO_COLLECTION_CONNECTION: str
    MONGO_COLLECTION_ORGANIZATION: str
    MONGO_COLLECTION_WORKSPACE_INTEGRATION: str
    MONGO_COLLECTION_USER_INTEGRATION: str    
    MONGO_COLLECTION_USER_STATUS: str
    MONGO_COLLECTION_USER_WORKSPACE: str
    MONGO_COLLECTION_PERMISSION: str


    REDIS_HOST: str
    REDIS_PORT: int
    REDIS_PASSWORD: str
    REDIS_DB: int

    GOOGLE_CLIENT_ID: Optional[str] = Field(default=None)
    GOOGLE_CLIENT_SECRET: Optional[str] = Field(default=None)


    JWT_SECRET: str
    JWT_ALGORITH: str
    JWT_EXPIRED: int
    JWT_REFRESH: int = Field(default=604800)
    JWT_ACTIVE: bool

    BASE_RESPONSE_CASE: str

    ACTIVE_ROUTERS: dict
    ENABLED_ROUTERS: str = Field(default="")


    PROOFY_API_KEY: str
    PROOFY_URL: str

    ENC_ACTIVE: bool = Field(default=False)
    ENC_SECRET: str
    ENC_SECRET_PERMISSION: str

    RATE_LIMIT: int = Field(default=100000)
    RATE_LIMIT_WINDOW: int = Field(default=60)
    ACCOUNT_LOCK_TIME: int = Field(default=600)
    ACCOUNT_FAIL_LIMIT: int = Field(default=5)

    COPYRIGHT: str = Field(
        default="Copyright (c) 2023 eBdesk Teknologi. All Rights Reserved."
    )

    # External Authentication Configuration
    LOGIN_METHOD: Optional[str] = Field(default=None)
    LOGIN_API_URL: Optional[str] = Field(default=None)
    MONGO_USER_EXTERNAL: Optional[str] = Field(default="user_external")

    MAX_THREADS_WORKERS: int = Field(default=64)
    SMTP_EMAIL: str
    SMTP_PASSWORD: Optional[str] = Field(default=None)
    SMTP_HOST: str
    SMTP_PORT: int
    SMTP_USE_TLS: Optional[bool] = Field(default=None)
    SMTP_TYPE: Optional[str] = Field(default=None)
    SMTP_SENDER: Optional[str] = Field(default=None)

    class Config:
        env_file = ".env"


class Setting:
    instance = None

    def __new__(cls, *args, **kwargs):
        global settings
        if cls.instance is None:
            if kwargs.get("file"):
                env_values = dotenv_values(kwargs["file"])
                current_env = BaseSetting().dict()
                env_values = {
                    _key: os.getenv(_key, "")
                    for _key in env_values.keys()
                    if _key in current_env
                }

                if kwargs.get("update_env"):
                    new_env = {}
                    for env in kwargs.get("update_env").split(" "):
                        if env.split("=")[0] in env_values:
                            new_env[env.split("=")[0]] = env.split("=")[1]
                    env_values.update(new_env)

                if kwargs.get("routers"):
                    env_values["ACTIVE_ROUTERS"] = build_routers(kwargs.get("routers"))
                else:
                    env_values["ACTIVE_ROUTERS"] = ""
                cls.instance = BaseSetting(**env_values)
                settings = cls.instance
        return cls.instance


settings = Setting()
