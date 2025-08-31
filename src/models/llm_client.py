from abc import ABC, abstractmethod


class LLMClient(ABC):
    """LLM 클라이언트의 추상 기본 클래스"""

    @abstractmethod
    def generate_response(self, prompt: str, **kwargs) -> str:
        """주어진 프롬프트에 대한 응답을 생성합니다
        
        Args:
            prompt (str): 입력 프롬프트
            **kwargs: 추가 매개변수
            
        Returns:
            str: 생성된 응답
        """
        pass


class OpenAIClient(LLMClient):
    """OpenAI API 클라이언트"""

    def __init__(self, api_key: str, model: str = "gpt-3.5-turbo"):
        """OpenAI 클라이언트를 초기화합니다
        
        Args:
            api_key (str): OpenAI API 키
            model (str): 사용할 모델명 (기본값: gpt-3.5-turbo)
        """
        self.api_key = api_key
        self.model = model

    def generate_response(self, prompt: str, **kwargs) -> str:
        """OpenAI API를 사용하여 응답을 생성합니다
        
        Args:
            prompt (str): 입력 프롬프트
            **kwargs: 추가 매개변수
            
        Returns:
            str: 생성된 응답
        """
        # TODO: Implement OpenAI API call
        pass


class AnthropicClient(LLMClient):
    """Anthropic Claude API 클라이언트"""

    def __init__(self, api_key: str, model: str = "claude-3-sonnet-20240229"):
        """Anthropic 클라이언트를 초기화합니다
        
        Args:
            api_key (str): Anthropic API 키
            model (str): 사용할 모델명 (기본값: claude-3-sonnet-20240229)
        """
        self.api_key = api_key
        self.model = model

    def generate_response(self, prompt: str, **kwargs) -> str:
        """Anthropic API를 사용하여 응답을 생성합니다
        
        Args:
            prompt (str): 입력 프롬프트
            **kwargs: 추가 매개변수
            
        Returns:
            str: 생성된 응답
        """
        # TODO: Implement Anthropic API call
        pass
