"""
Application configuration — loads from environment variables.
"""
import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class DatabricksConfig:
    """Databricks workspace connection settings."""
    host: str = os.getenv("DATABRICKS_HOST", "")
    token: str = os.getenv("DATABRICKS_TOKEN", "")
    warehouse_id: str = os.getenv("DATABRICKS_WAREHOUSE_ID", "")
    genie_space_id: str = os.getenv("GENIE_SPACE_ID", "")


@dataclass(frozen=True)
class LLMConfig:
    """Azure OpenAI / GPT settings."""
    api_key: str = os.getenv("AZURE_OPENAI_KEY", "")
    endpoint: str = os.getenv("AZURE_OPENAI_ENDPOINT", "")
    deployment: str = os.getenv("AZURE_OPENAI_DEPLOYMENT", "gpt-4o")
    temperature: float = 0.1
    max_tokens: int = 2048


@dataclass
class AppConfig:
    """Top-level application configuration."""
    databricks: DatabricksConfig = field(default_factory=DatabricksConfig)
    llm: LLMConfig = field(default_factory=LLMConfig)
    debug: bool = os.getenv("DEBUG", "false").lower() == "true"
    port: int = int(os.getenv("PORT", "8050"))
