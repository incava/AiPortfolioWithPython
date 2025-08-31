import json
import re
from typing import Dict, Any, Optional


class ResponseProcessor:
    """LLM 응답을 처리하고 추출하는 유틸리티 클래스"""
    
    @staticmethod
    def clean_response(response: str) -> str:
        """응답 문자열의 앞뒤 공백을 제거합니다
        
        Args:
            response (str): 정리할 응답 문자열

        Returns:
            str: 정리된 응답 문자열
        """
        return response.strip()
    
    @staticmethod
    def extract_json(response: str) -> Optional[Dict[str, Any]]:
        """응답에서 JSON 데이터를 추출합니다
        
        Args:
            response (str): JSON을 포함할 수 있는 응답 문자열
            
        Returns:
            Optional[Dict[str, Any]]: 추출된 JSON 데이터, 없으면 None
        """
        try:
            json_match = re.search(r'\{.*\}', response, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except json.JSONDecodeError:
            pass
        return None
    
    @staticmethod
    def extract_code_blocks(response: str) -> list:
        """응답에서 코드 블록을 추출합니다
        
        Args:
            response (str): 코드 블록을 포함할 수 있는 응답 문자열
            
        Returns:
            list: 추출된 코드 블록들의 리스트
        """
        code_pattern = r'```(?:\w+)?\n?(.*?)\n?```'
        return re.findall(code_pattern, response, re.DOTALL)
    
    @staticmethod
    def format_for_display(response: str, max_length: int = 500) -> str:
        """응답을 표시용으로 포맷팅합니다
        
        Args:
            response (str): 포맷팅할 응답 문자열
            max_length (int): 최대 길이 (기본값: 500)
            
        Returns:
            str: 포맷팅된 응답 문자열
        """
        cleaned = ResponseProcessor.clean_response(response)
        if len(cleaned) > max_length:
            return cleaned[:max_length] + "..."
        return cleaned