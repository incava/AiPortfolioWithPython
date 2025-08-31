import os
import re
from typing import Dict, Any, Optional, Union, List


from .pdf_analyzer import PDFAnalyzer
from .github_analyzer import GitHubAnalyzer
from ..models.llm_client import LLMClient, OpenAIClient, AnthropicClient
from ..config.settings import settings


class ProfileAnalyzer:
    """PDF와 GitHub URL을 자동으로 분석하여 프로필 정보를 추출하는 메인 서비스"""
    
    def __init__(self, llm_client: Optional[LLMClient] = None):
        """ProfileAn
        alyzer를 초기화합니다
        
        Args:
            llm_client (Optional[LLMClient]): LLM 클라이언트 (None이면 자동 설정)
        """
        self.pdf_analyzer = PDFAnalyzer()
        self.github_analyzer = GitHubAnalyzer(github_token=os.getenv('GITHUB_TOKEN'))
        self.llm_client = llm_client or self._setup_llm_client()
    
    def _setup_llm_client(self) -> Optional[LLMClient]:
        """LLM 클라이언트를 자동으로 설정합니다"""
        if settings.openai_api_key:
            return OpenAIClient(settings.openai_api_key, settings.model_name)
        elif settings.anthropic_api_key:
            return AnthropicClient(settings.anthropic_api_key)
        return None
    
    def analyze_input(self, input_data: str) -> Dict[str, Any]:
        """입력 데이터를 자동으로 판별하여 분석합니다
        
        Args:
            input_data (str): PDF 파일 경로, PDF URL, 또는 GitHub URL
            
        Returns:
            Dict[str, Any]: 분석 결과
        """
        input_type = self._detect_input_type(input_data)
        
        if input_type == "pdf_file":
            return self.analyze_pdf_file(input_data)
        elif input_type == "pdf_url":
            return self.analyze_pdf_url(input_data)
        elif input_type == "github_url":
            return self.analyze_github_profile(input_data)
        else:
            raise ValueError(f"지원하지 않는 입력 형식입니다: {input_data}")
    
    def _detect_input_type(self, input_data: str) -> str:
        """입력 데이터의 타입을 자동으로 감지합니다
        
        Args:
            input_data (str): 입력 데이터
            
        Returns:
            str: 입력 타입 ("pdf_file", "pdf_url", "github_url", "unknown")
        """
        # GitHub URL 패턴 확인
        github_patterns = [
            r'github\.com/[^/]+/?$',
            r'github\.com/[^/]+/.*',
            r'^[a-zA-Z0-9_-]+$'  # username만
        ]
        
        for pattern in github_patterns:
            if re.search(pattern, input_data, re.IGNORECASE):
                return "github_url"
        
        # PDF URL 패턴 확인
        if input_data.startswith(('http://', 'https://')) and input_data.lower().endswith('.pdf'):
            return "pdf_url"
        
        # PDF 파일 경로 확인
        if input_data.lower().endswith('.pdf') and os.path.exists(input_data):
            return "pdf_file"
        
        return "unknown"
    
    def analyze_pdf_file(self, file_path: str) -> Dict[str, Any]:
        """로컬 PDF 파일을 분석합니다
        
        Args:
            file_path (str): PDF 파일 경로
            
        Returns:
            Dict[str, Any]: 분석 결과
        """
        try:
            # PDF에서 텍스트 추출
            text = self.pdf_analyzer.extract_text_from_file(file_path)
            
            # 기본 분석
            basic_analysis = self.pdf_analyzer.analyze_profile(text)
            
            # LLM을 사용한 고급 분석
            enhanced_analysis = self._enhance_analysis_with_llm(basic_analysis)
            
            return {
                "input_type": "pdf_file",
                "input_source": file_path,
                "basic_analysis": basic_analysis,
                "enhanced_analysis": enhanced_analysis,
                "final_report": self._generate_final_report(basic_analysis, enhanced_analysis)
            }
            
        except Exception as e:
            return {
                "input_type": "pdf_file",
                "input_source": file_path,
                "error": str(e),
                "success": False
            }
    
    def analyze_pdf_url(self, pdf_url: str) -> Dict[str, Any]:
        """PDF URL을 분석합니다
        
        Args:
            pdf_url (str): PDF 파일 URL
            
        Returns:
            Dict[str, Any]: 분석 결과
        """
        try:
            # PDF URL에서 텍스트 추출
            text = self.pdf_analyzer.extract_text_from_url(pdf_url)
            
            # 기본 분석
            basic_analysis = self.pdf_analyzer.analyze_profile(text)
            
            # LLM을 사용한 고급 분석
            enhanced_analysis = self._enhance_analysis_with_llm(basic_analysis)
            
            return {
                "input_type": "pdf_url",
                "input_source": pdf_url,
                "basic_analysis": basic_analysis,
                "enhanced_analysis": enhanced_analysis,
                "final_report": self._generate_final_report(basic_analysis, enhanced_analysis)
            }
            
        except Exception as e:
            return {
                "input_type": "pdf_url",
                "input_source": pdf_url,
                "error": str(e),
                "success": False
            }
    
    def analyze_github_profile(self, github_url: str) -> Dict[str, Any]:
        """GitHub 프로필을 분석합니다
        
        Args:
            github_url (str): GitHub URL 또는 사용자명
            
        Returns:
            Dict[str, Any]: 분석 결과
        """
        try:
            # GitHub 프로필 분석
            basic_analysis = self.github_analyzer.analyze_profile(github_url)
            
            # LLM을 사용한 고급 분석
            enhanced_analysis = self._enhance_analysis_with_llm(basic_analysis)
            
            return {
                "input_type": "github_url",
                "input_source": github_url,
                "basic_analysis": basic_analysis,
                "enhanced_analysis": enhanced_analysis,
                "final_report": self._generate_final_report(basic_analysis, enhanced_analysis)
            }
            
        except Exception as e:
            return {
                "input_type": "github_url",
                "input_source": github_url,
                "error": str(e),
                "success": False
            }
    
    def _enhance_analysis_with_llm(self, basic_analysis: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """LLM을 사용하여 분석을 향상시킵니다
        
        Args:
            basic_analysis (Dict[str, Any]): 기본 분석 결과
            
        Returns:
            Optional[Dict[str, Any]]: 향상된 분석 결과
        """
        if not self.llm_client:
            return None
        
        try:
            prompt = self._create_analysis_prompt(basic_analysis)
            enhanced_result = self.llm_client.generate_response(prompt)
            
            # 결과를 파싱하여 구조화된 데이터로 변환
            return {
                "llm_response": enhanced_result,
                "strengths": self._extract_strengths(enhanced_result),
                "areas_for_improvement": self._extract_improvements(enhanced_result),
                "career_insights": self._extract_career_insights(enhanced_result),
                "recommendations": self._extract_recommendations(enhanced_result)
            }
            
        except Exception as e:
            return {
                "error": f"LLM 분석 실패: {str(e)}"
            }
    
    def _create_analysis_prompt(self, analysis: Dict[str, Any]) -> str:
        """분석을 위한 프롬프트를 생성합니다"""
        if analysis["type"] == "pdf":
            return f"""
다음은 PDF에서 추출한 프로필 정보입니다. 이 정보를 바탕으로 상세한 분석을 제공해주세요.

기본 정보:
- 스킬: {analysis.get('skills', [])}
- 교육: {analysis.get('education', [])}
- 경력: {analysis.get('experience', [])}
- 연락처: {analysis.get('contact_info', {})}

요약: {analysis.get('summary', '')}

다음 항목으로 분석해주세요:
1. 강점과 핵심 역량
2. 개선이 필요한 영역
3. 커리어 인사이트 및 트렌드 분석
4. 구체적인 발전 방향 추천

각 항목은 구체적이고 실행 가능한 내용으로 작성해주세요.
"""
        
        elif analysis["type"] == "github":
            profile = analysis.get("profile", {})
            stats = analysis.get("statistics", {})
            skills = analysis.get("skills", [])
            
            return f"""
다음은 GitHub 프로필 분석 정보입니다. 이를 바탕으로 개발자로서의 역량을 평가해주세요.

프로필 정보:
- 사용자: {profile.get('name', 'Unknown')} (@{profile.get('login', '')})
- 소개: {profile.get('bio', '')}
- 소속: {profile.get('company', '')}
- 위치: {profile.get('location', '')}

통계:
- 총 리포지토리: {stats.get('total_repositories', 0)}개
- 총 스타: {stats.get('total_stars', 0)}개
- 총 포크: {stats.get('total_forks', 0)}개
- 팔로워: {stats.get('total_followers', 0)}명
- 주요 언어: {list(stats.get('most_used_languages', {}).keys())[:5]}

추출된 기술 스택: {skills}

계정 생성일: {stats.get('account_created', '')}

다음 항목으로 분석해주세요:
1. 개발자로서의 강점과 특징
2. 기술적 성장이 필요한 영역
3. 오픈소스 기여도 및 커뮤니티 활동 평가
4. 커리어 발전을 위한 구체적인 추천사항

GitHub 활동 패턴과 프로젝트 다양성을 고려하여 분석해주세요.
"""
        
        return "분석할 수 없는 데이터 형식입니다."
    
    def _extract_strengths(self, llm_response: str) -> List[str]:
        """LLM 응답에서 강점을 추출합니다"""
        # 간단한 키워드 기반 추출 (실제로는 더 정교한 파싱 필요)
        strengths_section = self._extract_section(llm_response, "강점")
        return self._parse_bullet_points(strengths_section)
    
    def _extract_improvements(self, llm_response: str) -> List[str]:
        """LLM 응답에서 개선사항을 추출합니다"""
        improvements_section = self._extract_section(llm_response, "개선")
        return self._parse_bullet_points(improvements_section)
    
    def _extract_career_insights(self, llm_response: str) -> List[str]:
        """LLM 응답에서 커리어 인사이트를 추출합니다"""
        insights_section = self._extract_section(llm_response, "인사이트")
        return self._parse_bullet_points(insights_section)
    
    def _extract_recommendations(self, llm_response: str) -> List[str]:
        """LLM 응답에서 추천사항을 추출합니다"""
        recommendations_section = self._extract_section(llm_response, "추천")
        return self._parse_bullet_points(recommendations_section)
    
    def _extract_section(self, text: str, keyword: str) -> str:
        """텍스트에서 특정 섹션을 추출합니다"""
        lines = text.split('\n')
        section_lines = []
        in_section = False
        
        for line in lines:
            if keyword in line and any(char in line for char in ['1.', '2.', '3.', '4.', '-', '•']):
                in_section = True
                section_lines.append(line)
            elif in_section and line.strip():
                if any(char in line for char in ['1.', '2.', '3.', '4.']) and keyword not in line:
                    break
                section_lines.append(line)
            elif in_section and not line.strip():
                break
        
        return '\n'.join(section_lines)
    
    def _parse_bullet_points(self, text: str) -> List[str]:
        """텍스트에서 불릿 포인트를 추출합니다"""
        lines = text.split('\n')
        points = []
        
        for line in lines:
            line = line.strip()
            if line and (line.startswith('-') or line.startswith('•') or line.startswith('*')):
                points.append(line[1:].strip())
        
        return points
    
    def _generate_final_report(self, basic_analysis: Dict[str, Any], enhanced_analysis: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """최종 분석 보고서를 생성합니다
        
        Args:
            basic_analysis (Dict[str, Any]): 기본 분석 결과
            enhanced_analysis (Optional[Dict[str, Any]]): 향상된 분석 결과
            
        Returns:
            Dict[str, Any]: 최종 보고서
        """
        report = {
            "summary": basic_analysis.get("summary", ""),
            "key_skills": basic_analysis.get("skills", []),
            "analysis_date": self._get_current_date(),
            "data_source": basic_analysis.get("type", "unknown")
        }
        
        if enhanced_analysis and "error" not in enhanced_analysis:
            report.update({
                "ai_insights": {
                    "strengths": enhanced_analysis.get("strengths", []),
                    "areas_for_improvement": enhanced_analysis.get("areas_for_improvement", []),
                    "career_insights": enhanced_analysis.get("career_insights", []),
                    "recommendations": enhanced_analysis.get("recommendations", [])
                }
            })
        
        # 타입별 추가 정보
        if basic_analysis["type"] == "github":
            report["github_stats"] = basic_analysis.get("statistics", {})
        elif basic_analysis["type"] == "pdf":
            report["contact_info"] = basic_analysis.get("contact_info", {})
            report["education"] = basic_analysis.get("education", [])
            report["experience"] = basic_analysis.get("experience", [])
        
        return report
    
    def _get_current_date(self) -> str:
        """현재 날짜를 반환합니다"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")