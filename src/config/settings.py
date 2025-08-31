import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class Settings:
    """애플리케이션 설정을 관리하는 데이터 클래스"""
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    model_name: str = "gpt-3.5-turbo"
    max_tokens: int = 1000
    temperature: float = 0.7
    
    def __post_init__(self):
        """초기화 후 환경변수에서 API 키를 로드합니다"""
        self.openai_api_key = os.getenv("OPENAI_API_KEY")
        self.anthropic_api_key = os.getenv("ANTHROPIC_API_KEY")


settings = Settings()