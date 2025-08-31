from typing import Dict, Any


class PromptService:
    """프롬프트 템플릿을 관리하고 포맷팅하는 서비스 클래스"""
    
    def __init__(self):
        """PromptService를 초기화합니다"""
        self.templates = {}
    
    def load_template(self, name: str, template: str):
        """템플릿을 로드하여 저장합니다
        
        Args:
            name (str): 템플릿 이름
            template (str): 템플릿 문자열
        """
        self.templates[name] = template
    
    def format_prompt(self, template_name: str, **kwargs) -> str:
        """템플릿을 사용하여 프롬프트를 포맷팅합니다
        
        Args:
            template_name (str): 사용할 템플릿 이름
            **kwargs: 템플릿에 삽입할 변수들
            
        Returns:
            str: 포맷팅된 프롬프트
            
        Raises:
            ValueError: 템플릿을 찾을 수 없는 경우
        """
        if template_name not in self.templates:
            raise ValueError(f"Template '{template_name}' not found")
        
        return self.templates[template_name].format(**kwargs)
    
    def create_system_prompt(self, role: str, context: str = "") -> str:
        """시스템 프롬프트를 생성합니다
        
        Args:
            role (str): 역할 설명
            context (str): 추가 컨텍스트 정보 (선택사항)
            
        Returns:
            str: 생성된 시스템 프롬프트
        """
        return f"You are a {role}. {context}".strip()