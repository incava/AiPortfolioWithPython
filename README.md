# AI Portfolio Analyzer

PDF와 GitHub 프로필을 자동으로 분석하여 개인의 기술 역량과 경력을 평가하는 AI 기반 포트폴리오 분석기입니다.

## 주요 기능

### 🔍 자동 입력 감지
- PDF 파일 (로컬 파일)
- PDF URL (웹상의 PDF 파일)
- GitHub URL 또는 사용자명
- 입력 형식을 자동으로 감지하여 적절한 분석 수행

### 📄 PDF 분석
- 이력서, 포트폴리오 PDF에서 텍스트 추출
- 기술 스택, 교육 배경, 경력 정보 자동 추출
- 연락처 정보 (이메일, 전화번호, GitHub) 추출

### 🐙 GitHub 프로필 분석
- 사용자 프로필 정보 수집
- 모든 공개 리포지토리 분석
- 언어별 사용 통계
- 프로젝트 활동성 및 기여도 평가
- 상위 10개 리포지토리 상세 분석

### 🤖 AI 기반 인사이트
- LLM(GPT/Claude)을 활용한 고급 분석
- 개인의 강점과 개선점 식별
- 커리어 인사이트 및 발전 방향 제시
- 구체적인 추천사항 제공

## 설치 방법

1. 프로젝트 클론
```bash
git clone <repository-url>
cd AiPortfolio
```

2. 가상환경 생성 및 활성화
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 또는
venv\Scripts\activate  # Windows
```

3. 의존성 설치
```bash
pip install -r requirements.txt
```

4. 환경변수 설정
`.env` 파일을 생성하고 다음 내용 추가:
```
OPENAI_API_KEY=your_openai_api_key_here
# 또는
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# GitHub 분석 향상을 위한 토큰 (선택사항)
GITHUB_TOKEN=your_github_token_here
```

## 사용 방법

### 명령줄 인터페이스

#### PDF 파일 분석
```bash
cd src
python main.py /path/to/resume.pdf
```

#### PDF URL 분석
```bash
cd src
python main.py https://example.com/resume.pdf
```

#### GitHub 프로필 분석
```bash
cd src
python main.py https://github.com/username
# 또는 사용자명만
python main.py username
```

### 대화형 모드
```bash
cd src
python main.py
```
인자 없이 실행하면 대화형 모드로 진입합니다.

## 분석 결과

### 콘솔 출력
- 📊 분석 타입 및 일시
- 📝 프로필 요약
- 🛠 핵심 기술 스택
- 📈 통계 정보 (GitHub의 경우)
- 📞 연락처 정보 (PDF의 경우)
- 🤖 AI 인사이트 (강점, 개선점, 추천사항)

### JSON 파일 저장
상세한 분석 결과가 `analysis_result_[type].json` 파일로 저장됩니다.

## 프로젝트 구조

```
src/
├── config/
│   ├── __init__.py
│   └── settings.py          # 설정 관리
├── models/
│   ├── __init__.py
│   └── llm_client.py        # LLM 클라이언트 (OpenAI/Anthropic)
├── services/
│   ├── __init__.py
│   ├── prompt_service.py    # 프롬프트 템플릿 관리
│   ├── response_processor.py # 응답 처리 유틸리티
│   ├── pdf_analyzer.py      # PDF 분석 모듈
│   ├── github_analyzer.py   # GitHub 분석 모듈
│   └── profile_analyzer.py  # 메인 프로필 분석 서비스
├── utils/
│   ├── __init__.py
│   └── helpers.py           # 유틸리티 함수
└── main.py                  # 메인 실행 파일
```

## API 키 설정

### OpenAI API 키
1. [OpenAI 플랫폼](https://platform.openai.com/)에서 API 키 발급
2. `.env` 파일에 `OPENAI_API_KEY` 설정

### Anthropic API 키
1. [Anthropic Console](https://console.anthropic.com/)에서 API 키 발급
2. `.env` 파일에 `ANTHROPIC_API_KEY` 설정

### GitHub 토큰 (선택사항)
1. [GitHub Settings > Developer settings > Personal access tokens](https://github.com/settings/tokens)에서 토큰 생성
2. Public repositories에 대한 read 권한만 필요
3. `.env` 파일에 `GITHUB_TOKEN` 설정 (API 제한 완화)

## 예시

### PDF 분석 결과 예시
```
📊 분석 타입: PDF_FILE
📅 분석 일시: 2024-01-15 14:30:22

📝 요약
소프트웨어 개발자 김개발
5년차 풀스택 개발자로 React, Node.js, Python을 주로 사용

🛠 핵심 기술
1. Python
2. JavaScript
3. React
4. Node.js
5. Docker

🤖 AI 분석 인사이트
💪 강점:
  • 다양한 기술 스택에 대한 실무 경험
  • 풀스택 개발 역량
  • 최신 기술 트렌드 적극 도입

📈 개선 영역:
  • 클라우드 서비스 활용 경험 확장
  • 오픈소스 기여 활동 증가
```

### GitHub 분석 결과 예시
```
📊 분석 타입: GITHUB_URL
📅 분석 일시: 2024-01-15 14:35:45

📈 GitHub 통계
총 리포지토리: 25개
총 스타: 150개
총 포크: 30개
팔로워: 45명
주요 언어:
  • JavaScript: 12개 프로젝트
  • Python: 8개 프로젝트
  • TypeScript: 5개 프로젝트

🤖 AI 분석 인사이트
💪 강점:
  • 활발한 오픈소스 활동
  • 다양한 프로그래밍 언어 활용
  • 지속적인 프로젝트 업데이트
```

## 기술 스택

- **Python 3.8+**
- **PDF 처리**: PyPDF2
- **웹 요청**: requests
- **AI/LLM**: OpenAI GPT, Anthropic Claude
- **GitHub API**: REST API v4

## 라이센스

MIT License

## 기여

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/AmazingFeature`)
3. Commit your Changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the Branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 지원

문제가 있거나 제안사항이 있으시면 Issues를 통해 알려주세요.