from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    llm_base_url: str = "https://api.openai.com/v1"
    llm_api_key: str = "replace-with-your-api-key"
    llm_model: str = "gpt-4o-mini"

    feishu_webhook_url: str = ""
    wecom_webhook_url: str = ""

    database_url: str = "sqlite:///./growth_agent.db"
    daily_report_hour: int = 9

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
