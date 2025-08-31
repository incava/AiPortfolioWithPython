import PyPDF2
import requests
from typing import Dict, Any, Optional
from io import BytesIO


class PDFAnalyzer:
    """PDF 파일을 분석하여 텍스트를 추출하고 분석하는 클래스"""
    
    def __init__(self):
        """PDFAnalyzer를 초기화합니다"""
        pass
    
    def extract_text_from_file(self, file_path: str) -> str:
        """로컬 PDF 파일에서 텍스트를 추출합니다
        
        Args:
            file_path (str): PDF 파일 경로
            
        Returns:
            str: 추출된 텍스트
        """
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text.strip()
        except Exception as e:
            raise Exception(f"PDF 파일 읽기 실패: {str(e)}")
    
    def extract_text_from_url(self, pdf_url: str) -> str:
        """URL에서 PDF를 다운로드하여 텍스트를 추출합니다
        
        Args:
            pdf_url (str): PDF 파일 URL
            
        Returns:
            str: 추출된 텍스트
        """
        try:
            response = requests.get(pdf_url)
            response.raise_for_status()
            
            pdf_file = BytesIO(response.content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            text = ""
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            raise Exception(f"PDF URL에서 텍스트 추출 실패: {str(e)}")
    
    def analyze_profile(self, text: str) -> Dict[str, Any]:
        """PDF에서 추출한 텍스트를 분석하여 프로필 정보를 추출합니다
        
        Args:
            text (str): 분석할 텍스트
            
        Returns:
            Dict[str, Any]: 분석된 프로필 정보
        """
        import re
        
        analysis = {
            "type": "pdf",
            "raw_text": text,
            "skills": self._extract_skills(text),
            "education": self._extract_education(text),
            "experience": self._extract_experience(text),
            "contact_info": self._extract_contact_info(text),
            "summary": self._generate_summary(text)
        }
        
        return analysis
    
    def _extract_skills(self, text: str) -> list:
        """텍스트에서 기술 스택을 추출합니다"""
        import re
        
        # 일반적인 기술 키워드들
        tech_keywords = [
            'Python', 'Java', 'JavaScript', 'TypeScript', 'C++', 'C#', 'Go', 'Rust',
            'React', 'Vue', 'Angular', 'Node.js', 'Django', 'Flask', 'Spring',
            'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP',
            'PostgreSQL', 'MySQL', 'MongoDB', 'Redis',
            'Git', 'GitHub', 'GitLab', 'CI/CD',
            'Machine Learning', 'Deep Learning', 'AI', 'TensorFlow', 'PyTorch'
        ]
        
        found_skills = []
        text_lower = text.lower()
        
        for skill in tech_keywords:
            if skill.lower() in text_lower:
                found_skills.append(skill)
                
        return list(set(found_skills))
    
    def _extract_education(self, text: str) -> list:
        """텍스트에서 교육 정보를 추출합니다"""
        import re
        
        education_patterns = [
            r'(대학교|University|College)[^\n]*',
            r'(학사|석사|박사|Bachelor|Master|PhD|Ph\.D)[^\n]*',
            r'(전공|Major)[^\n]*'
        ]
        
        education = []
        for pattern in education_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            education.extend(matches)
            
        return education
    
    def _extract_experience(self, text: str) -> list:
        """텍스트에서 경력 정보를 추출합니다"""
        import re
        
        # 회사명이나 직책 패턴을 찾습니다
        experience_patterns = [
            r'(회사|Company|Corporation|Inc\.|Ltd\.)[^\n]*',
            r'(개발자|Developer|Engineer|Manager|Lead)[^\n]*',
            r'(\d{4}년|\d{4}[-~]\d{4})[^\n]*'
        ]
        
        experience = []
        for pattern in experience_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            experience.extend(matches)
            
        return experience
    
    def _extract_contact_info(self, text: str) -> Dict[str, str]:
        """텍스트에서 연락처 정보를 추출합니다"""
        import re
        
        contact = {}
        
        # 이메일 추출
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        emails = re.findall(email_pattern, text)
        if emails:
            contact['email'] = emails[0]
        
        # 전화번호 추출
        phone_pattern = r'(\d{3}[-.\s]?\d{3,4}[-.\s]?\d{4}|\d{11})'
        phones = re.findall(phone_pattern, text)
        if phones:
            contact['phone'] = phones[0]
        
        # GitHub 링크 추출
        github_pattern = r'github\.com/[\w-]+'
        github_matches = re.findall(github_pattern, text, re.IGNORECASE)
        if github_matches:
            contact['github'] = f"https://{github_matches[0]}"
        
        return contact
    
    def _generate_summary(self, text: str) -> str:
        """텍스트를 요약합니다"""
        # 간단한 요약 로직 (실제로는 LLM을 사용할 수 있음)
        lines = text.split('\n')
        non_empty_lines = [line.strip() for line in lines if line.strip()]
        
        if len(non_empty_lines) > 5:
            return '\n'.join(non_empty_lines[:5]) + "..."
        else:
            return '\n'.join(non_empty_lines)