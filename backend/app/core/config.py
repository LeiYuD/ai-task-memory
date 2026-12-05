from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # 基础项目配置
    PROJECT_NAME: str = "AI 智能邮件任务助手"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = True

    # 数据库配置 (SQLite)
    SQLALCHEMY_DATABASE_URI: str = "sqlite:///./ai_memo.db"

    # AI 大模型配置 (DeepSeek)
    DEEPSEEK_API_KEY: str = ""

    # 邮箱配置
    QQ_EMAIL_ACCOUNT: str = ""
    QQ_EMAIL_AUTH_CODE: str = ""

    # QQ 机器人配置
    QQ_BOT_APP_ID: str = ""
    QQ_BOT_APP_SECRET: str = ""
    MY_QQ_OPENID: str = ""

    # 内部服务地址配置
    BACKEND_API_URL: str = "http://127.0.0.1:8000/api/v1"
    LOCAL_MODEL_URL: str = "http://127.0.0.1:9931/v1/chat/completions"

    # 安全与跨域配置
    SECRET_KEY: str = "super_secret_key_for_ai_memo_2026"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


# 实例化全局配置
settings = Settings()
