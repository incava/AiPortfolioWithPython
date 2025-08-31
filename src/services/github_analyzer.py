import requests
from typing import Dict, Any, List, Optional
import re
from collections import defaultdict, Counter


class GitHubAnalyzer:
    """GitHub 프로필과 리포지토리를 분석하는 클래스"""
    
    def __init__(self, github_token: Optional[str] = None):
        """GitHubAnalyzer를 초기화합니다
        
        Args:
            github_token (Optional[str]): GitHub API 토큰 (선택사항, 있으면 API 제한이 완화됨)
        """
        self.token = github_token
        self.headers = {}
        if github_token:
            self.headers['Authorization'] = f'token {github_token}'
        self.base_url = 'https://api.github.com'
    
    def extract_username_from_url(self, github_url: str) -> str:
        """GitHub URL에서 사용자명을 추출합니다
        
        Args:
            github_url (str): GitHub 프로필 URL
            
        Returns:
            str: 사용자명
            
        Raises:
            ValueError: 유효하지 않은 GitHub URL인 경우
        """
        # github.com/username 형태에서 username 추출
        patterns = [
            r'github\.com/([^/]+)/?$',
            r'github\.com/([^/]+)/.*',
            r'^([^/]+)$'  # username만 입력한 경우
        ]
        
        for pattern in patterns:
            match = re.search(pattern, github_url)
            if match:
                return match.group(1)
        
        raise ValueError(f"유효하지 않은 GitHub URL입니다: {github_url}")
    
    def get_user_profile(self, username: str) -> Dict[str, Any]:
        """GitHub 사용자 프로필 정보를 가져옵니다
        
        Args:
            username (str): GitHub 사용자명
            
        Returns:
            Dict[str, Any]: 사용자 프로필 정보
        """
        url = f"{self.base_url}/users/{username}"
        response = requests.get(url, headers=self.headers)
        
        if response.status_code == 404:
            raise Exception(f"사용자를 찾을 수 없습니다: {username}")
        elif response.status_code != 200:
            raise Exception(f"GitHub API 요청 실패: {response.status_code}")
        
        return response.json()
    
    def get_user_repositories(self, username: str, per_page: int = 100) -> List[Dict[str, Any]]:
        """사용자의 모든 리포지토리 목록을 가져옵니다
        
        Args:
            username (str): GitHub 사용자명
            per_page (int): 페이지당 리포지토리 수 (최대 100)
            
        Returns:
            List[Dict[str, Any]]: 리포지토리 목록
        """
        repositories = []
        page = 1
        
        while True:
            url = f"{self.base_url}/users/{username}/repos"
            params = {
                'per_page': per_page,
                'page': page,
                'sort': 'updated',
                'direction': 'desc'
            }
            
            response = requests.get(url, headers=self.headers, params=params)
            
            if response.status_code != 200:
                raise Exception(f"리포지토리 목록 가져오기 실패: {response.status_code}")
            
            repos = response.json()
            if not repos:  # 더 이상 리포지토리가 없으면 중단
                break
                
            repositories.extend(repos)
            page += 1
            
            # API 제한 방지
            if len(repositories) >= 500:  # 최대 500개까지만
                break
        
        return repositories
    
    def get_repository_details(self, username: str, repo_name: str) -> Dict[str, Any]:
        """특정 리포지토리의 상세 정보를 가져옵니다
        
        Args:
            username (str): GitHub 사용자명
            repo_name (str): 리포지토리 이름
            
        Returns:
            Dict[str, Any]: 리포지토리 상세 정보
        """
        url = f"{self.base_url}/repos/{username}/{repo_name}"
        response = requests.get(url, headers=self.headers)
        
        if response.status_code != 200:
            return {}
        
        repo_data = response.json()
        
        # 언어 정보 추가
        languages_url = f"{self.base_url}/repos/{username}/{repo_name}/languages"
        lang_response = requests.get(languages_url, headers=self.headers)
        if lang_response.status_code == 200:
            repo_data['languages_detail'] = lang_response.json()
        
        # README 정보 추가
        readme_url = f"{self.base_url}/repos/{username}/{repo_name}/readme"
        readme_response = requests.get(readme_url, headers=self.headers)
        if readme_response.status_code == 200:
            readme_data = readme_response.json()
            repo_data['readme_content'] = readme_data.get('content', '')
        
        return repo_data
    
    def analyze_profile(self, github_url: str) -> Dict[str, Any]:
        """GitHub 프로필과 모든 리포지토리를 분석합니다
        
        Args:
            github_url (str): GitHub 프로필 URL 또는 사용자명
            
        Returns:
            Dict[str, Any]: 분석된 프로필 정보
        """
        username = self.extract_username_from_url(github_url)
        
        # 사용자 프로필 정보 가져오기
        profile = self.get_user_profile(username)
        
        # 모든 리포지토리 정보 가져오기
        repositories = self.get_user_repositories(username)
        
        # 주요 리포지토리들의 상세 정보 가져오기 (상위 10개)
        detailed_repos = []
        for repo in repositories[:10]:  # 상위 10개만 상세 분석
            if not repo['fork']:  # 포크가 아닌 것만
                detailed_repo = self.get_repository_details(username, repo['name'])
                if detailed_repo:
                    detailed_repos.append(detailed_repo)
        
        # 분석 결과 생성
        analysis = {
            "type": "github",
            "profile": profile,
            "repositories": repositories,
            "detailed_repositories": detailed_repos,
            "statistics": self._generate_statistics(profile, repositories, detailed_repos),
            "skills": self._extract_skills_from_repos(repositories, detailed_repos),
            "summary": self._generate_profile_summary(profile, repositories)
        }
        
        return analysis
    
    def _generate_statistics(self, profile: Dict[str, Any], repositories: List[Dict[str, Any]], detailed_repos: List[Dict[str, Any]]) -> Dict[str, Any]:
        """GitHub 통계 정보를 생성합니다"""
        stats = {
            "total_repositories": profile.get('public_repos', 0),
            "total_followers": profile.get('followers', 0),
            "total_following": profile.get('following', 0),
            "account_created": profile.get('created_at', ''),
            "last_updated": profile.get('updated_at', ''),
        }
        
        if repositories:
            # 언어별 통계
            language_counter = Counter()
            total_stars = 0
            total_forks = 0
            
            for repo in repositories:
                if repo.get('language'):
                    language_counter[repo['language']] += 1
                total_stars += repo.get('stargazers_count', 0)
                total_forks += repo.get('forks_count', 0)
            
            stats.update({
                "total_stars": total_stars,
                "total_forks": total_forks,
                "most_used_languages": dict(language_counter.most_common(10)),
                "average_stars_per_repo": round(total_stars / len(repositories), 2) if repositories else 0,
            })
        
        return stats
    
    def _extract_skills_from_repos(self, repositories: List[Dict[str, Any]], detailed_repos: List[Dict[str, Any]]) -> List[str]:
        """리포지토리에서 기술 스택을 추출합니다"""
        skills = set()
        
        # 언어 정보에서 추출
        for repo in repositories:
            if repo.get('language'):
                skills.add(repo['language'])
        
        # README와 설명에서 기술 키워드 추출
        tech_keywords = [
            'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP',
            'React', 'Vue', 'Angular', 'Node.js', 'Express',
            'Django', 'Flask', 'Spring', 'Laravel',
            'PostgreSQL', 'MySQL', 'MongoDB', 'Redis',
            'TensorFlow', 'PyTorch', 'Scikit-learn',
            'Git', 'CI/CD', 'Jenkins', 'GitHub Actions',
            'RESTful', 'GraphQL', 'API'
        ]
        
        for repo in detailed_repos:
            description = repo.get('description', '') or ''
            readme = repo.get('readme_content', '') or ''
            text = (description + ' ' + readme).lower()
            
            for keyword in tech_keywords:
                if keyword.lower() in text:
                    skills.add(keyword)
        
        return list(skills)
    
    def _generate_profile_summary(self, profile: Dict[str, Any], repositories: List[Dict[str, Any]]) -> str:
        """프로필 요약을 생성합니다"""
        name = profile.get('name') or profile.get('login')
        bio = profile.get('bio', '')
        location = profile.get('location', '')
        company = profile.get('company', '')
        
        summary_parts = [f"GitHub 사용자: {name}"]
        
        if bio:
            summary_parts.append(f"소개: {bio}")
        if company:
            summary_parts.append(f"소속: {company}")
        if location:
            summary_parts.append(f"위치: {location}")
        
        repo_count = len([r for r in repositories if not r['fork']])
        if repo_count > 0:
            summary_parts.append(f"공개 리포지토리: {repo_count}개")
        
        languages = Counter(repo['language'] for repo in repositories if repo.get('language'))
        if languages:
            top_lang = languages.most_common(3)
            lang_str = ', '.join([lang for lang, count in top_lang])
            summary_parts.append(f"주요 언어: {lang_str}")
        
        return '\n'.join(summary_parts)