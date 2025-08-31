import json
import sys
import os

# 현재 파일의 디렉토리를 sys.path에 추가
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

from services.profile_analyzer import ProfileAnalyzer
from utils.helpers import setup_logging


def main():
    """메인 실행 함수"""
    logger = setup_logging()
    logger.info("AI Portfolio Analyzer 시작")

    # 명령줄 인자 확인
    if len(sys.argv) < 2:
        print("사용법: python main.py <PDF파일경로|PDF_URL|GitHub_URL>")
        print("예시:")
        print("  python main.py resume.pdf")
        print("  python main.py https://example.com/resume.pdf")
        print("  python main.py https://github.com/username")
        print("  python main.py username")
        return

    input_data = sys.argv[1]

    try:
        # ProfileAnalyzer 초기화
        analyzer = ProfileAnalyzer()

        print(f"분석 시작: {input_data}")
        print("=" * 50)

        # 입력 데이터 분석
        result = analyzer.analyze_input(input_data)

        if "error" in result:
            print(f"오류 발생: {result['error']}")
            return

        # 결과 출력
        display_analysis_result(result)

        # 결과를 JSON 파일로 저장
        output_file = f"analysis_result_{result['input_type']}.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        print(f"\n상세 분석 결과가 {output_file}에 저장되었습니다.")

    except Exception as e:
        logger.error(f"분석 중 오류 발생: {e}")
        print(f"분석 실패: {str(e)}")


def display_analysis_result(result: dict):
    """분석 결과를 사용자에게 표시합니다
    
    Args:
        result (dict): 분석 결과
    """
    input_type = result.get("input_type", "unknown")
    final_report = result.get("final_report", {})

    print(f"📊 분석 타입: {input_type.upper()}")
    print(f"📅 분석 일시: {final_report.get('analysis_date', 'Unknown')}")
    print()

    # 요약 정보
    if final_report.get("summary"):
        print("📝 요약")
        print("-" * 30)
        print(final_report["summary"])
        print()

    # 핵심 기술
    if final_report.get("key_skills"):
        print("🛠 핵심 기술")
        print("-" * 30)
        skills = final_report["key_skills"]
        for i, skill in enumerate(skills, 1):
            print(f"{i}. {skill}")
        print()

    # GitHub 통계 (GitHub 분석인 경우)
    if input_type == "github_url" and final_report.get("github_stats"):
        stats = final_report["github_stats"]
        print("📈 GitHub 통계")
        print("-" * 30)
        print(f"총 리포지토리: {stats.get('total_repositories', 0)}개")
        print(f"총 스타: {stats.get('total_stars', 0)}개")
        print(f"총 포크: {stats.get('total_forks', 0)}개")
        print(f"팔로워: {stats.get('total_followers', 0)}명")

        if stats.get('most_used_languages'):
            print("주요 언어:")
            for lang, count in list(stats['most_used_languages'].items())[:5]:
                print(f"  • {lang}: {count}개 프로젝트")
        print()

    # 연락처 정보 (PDF 분석인 경우)
    if input_type in ["pdf_file", "pdf_url"] and final_report.get("contact_info"):
        contact = final_report["contact_info"]
        print("📞 연락처 정보")
        print("-" * 30)
        if contact.get("email"):
            print(f"이메일: {contact['email']}")
        if contact.get("phone"):
            print(f"전화번호: {contact['phone']}")
        if contact.get("github"):
            print(f"GitHub: {contact['github']}")
        print()

    # AI 인사이트
    ai_insights = final_report.get("ai_insights", {})
    if ai_insights:
        print("🤖 AI 분석 인사이트")
        print("-" * 30)

        if ai_insights.get("strengths"):
            print("💪 강점:")
            for strength in ai_insights["strengths"][:3]:
                print(f"  • {strength}")
            print()

        if ai_insights.get("areas_for_improvement"):
            print("📈 개선 영역:")
            for improvement in ai_insights["areas_for_improvement"][:3]:
                print(f"  • {improvement}")
            print()

        if ai_insights.get("recommendations"):
            print("💡 추천사항:")
            for rec in ai_insights["recommendations"][:3]:
                print(f"  • {rec}")
            print()


def interactive_mode():
    """대화형 모드로 실행합니다"""
    print("🤖 AI Portfolio Analyzer - 대화형 모드")
    print("=" * 50)
    print("PDF 파일 경로, PDF URL, 또는 GitHub URL을 입력하세요.")
    print("종료하려면 'quit' 또는 'exit'을 입력하세요.")
    print()

    analyzer = ProfileAnalyzer()

    while True:
        try:
            user_input = input("분석할 대상을 입력하세요: ").strip()

            if user_input.lower() in ['quit', 'exit', '종료']:
                print("프로그램을 종료합니다.")
                break

            if not user_input:
                continue

            print(f"\n분석 시작: {user_input}")
            print("-" * 50)

            result = analyzer.analyze_input(user_input)

            if "error" in result:
                print(f"❌ 오류: {result['error']}")
            else:
                display_analysis_result(result)

            print("\n" + "=" * 50)

        except KeyboardInterrupt:
            print("\n\n프로그램을 종료합니다.")
            break
        except Exception as e:
            print(f"❌ 오류 발생: {str(e)}")


if __name__ == "__main__":
    # 인자가 없으면 대화형 모드로 실행
    if len(sys.argv) < 2:
        interactive_mode()
    else:
        main()
