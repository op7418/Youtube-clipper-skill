#!/bin/bash

##############################################################################
# YouTube Clipper - Skill 설치 스크립트
#
# 기능:
# 1. Skill 디렉토리 자동 생성
# 2. 필요한 파일 복사
# 3. Python 의존성 설치
# 4. 시스템 의존성 확인 (yt-dlp, FFmpeg)
#
# 사용법:
#   bash install_as_skill.sh
##############################################################################

set -e  # 오류 발생 시 즉시 종료

# 색상 출력
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 출력 함수
print_info() {
    echo -e "${BLUE}ℹ️  $1${NC}"
}

print_success() {
    echo -e "${GREEN}✅ $1${NC}"
}

print_warning() {
    echo -e "${YELLOW}⚠️  $1${NC}"
}

print_error() {
    echo -e "${RED}❌ $1${NC}"
}

print_header() {
    echo ""
    echo "========================================"
    echo "$1"
    echo "========================================"
    echo ""
}

# 명령어 존재 여부 확인
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# 메인 함수
main() {
    print_header "YouTube Clipper - Skill 설치"

    # 1. Skill 디렉토리 확인
    SKILL_DIR="$HOME/.claude/skills/youtube-clipper"
    print_info "대상 디렉토리: $SKILL_DIR"

    # 2. 기존 설치 확인
    if [ -d "$SKILL_DIR" ]; then
        print_warning "Skill 디렉토리가 이미 존재합니다: $SKILL_DIR"
        read -p "덮어쓰시겠습니까? (y/N) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            print_info "설치가 취소되었습니다"
            exit 0
        fi
        print_info "이전 버전 삭제 중..."
        rm -rf "$SKILL_DIR"
    fi

    # 3. 디렉토리 생성
    print_info "Skill 디렉토리 생성 중..."
    mkdir -p "$SKILL_DIR"
    print_success "디렉토리 생성 완료"

    # 4. 파일 복사
    print_info "프로젝트 파일 복사 중..."

    # 현재 스크립트 위치 (프로젝트 루트 디렉토리)
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

    # 모든 필요한 파일 복사
    cp -r "$SCRIPT_DIR"/* "$SKILL_DIR/"

    # 불필요한 파일 제외
    if [ -d "$SKILL_DIR/.git" ]; then
        rm -rf "$SKILL_DIR/.git"
    fi
    if [ -d "$SKILL_DIR/venv" ]; then
        rm -rf "$SKILL_DIR/venv"
    fi
    if [ -d "$SKILL_DIR/__pycache__" ]; then
        rm -rf "$SKILL_DIR/__pycache__"
    fi
    if [ -d "$SKILL_DIR/youtube-clips" ]; then
        rm -rf "$SKILL_DIR/youtube-clips"
    fi
    if [ -f "$SKILL_DIR/.env" ]; then
        rm "$SKILL_DIR/.env"
    fi

    print_success "파일 복사 완료"

    # 5. Python 확인
    print_info "Python 환경 확인 중..."
    if ! command_exists python3; then
        print_error "Python 3를 찾을 수 없습니다. Python 3.8 이상을 설치해주세요"
        exit 1
    fi

    PYTHON_VERSION=$(python3 --version)
    print_success "Python 설치됨: $PYTHON_VERSION"

    # 6. pip 확인
    if ! command_exists pip3 && ! command_exists pip; then
        print_error "pip를 찾을 수 없습니다. pip를 설치해주세요"
        exit 1
    fi
    print_success "pip 설치됨"

    # 7. Python 의존성 설치
    print_info "Python 의존성 설치 중..."
    cd "$SKILL_DIR"

    # pip3 우선 사용, 없으면 pip 사용
    if command_exists pip3; then
        pip3 install -q yt-dlp pysrt python-dotenv
    else
        pip install -q yt-dlp pysrt python-dotenv
    fi

    print_success "Python 의존성 설치 완료 (yt-dlp, pysrt, python-dotenv)"

    # 8. yt-dlp 확인
    print_info "yt-dlp 확인 중..."
    if command_exists yt-dlp; then
        YT_DLP_VERSION=$(yt-dlp --version)
        print_success "yt-dlp 설치됨: $YT_DLP_VERSION"
    else
        print_warning "yt-dlp 명령줄 도구가 설치되지 않았습니다"
        print_info "설치 방법:"
        print_info "  macOS:  brew install yt-dlp"
        print_info "  Ubuntu: sudo apt-get install yt-dlp"
        print_info "  또는: pip3 install -U yt-dlp"
    fi

    # 9. FFmpeg 확인 (중요: libass 지원 필요)
    print_header "FFmpeg 확인 (자막 합성 필수)"

    FFMPEG_FOUND=false
    LIBASS_SUPPORTED=false

    # ffmpeg-full 확인 (macOS 권장)
    if [ -f "/opt/homebrew/opt/ffmpeg-full/bin/ffmpeg" ]; then
        print_success "ffmpeg-full 설치됨 (Apple Silicon)"
        FFMPEG_FOUND=true
        LIBASS_SUPPORTED=true
    elif [ -f "/usr/local/opt/ffmpeg-full/bin/ffmpeg" ]; then
        print_success "ffmpeg-full 설치됨 (Intel Mac)"
        FFMPEG_FOUND=true
        LIBASS_SUPPORTED=true
    elif command_exists ffmpeg; then
        FFMPEG_VERSION=$(ffmpeg -version | head -n 1)
        print_success "FFmpeg 설치됨: $FFMPEG_VERSION"
        FFMPEG_FOUND=true

        # libass 지원 확인
        if ffmpeg -filters 2>&1 | grep -q "subtitles"; then
            print_success "FFmpeg가 libass를 지원합니다 (자막 합성 가능)"
            LIBASS_SUPPORTED=true
        else
            print_warning "FFmpeg가 libass를 지원하지 않습니다 (자막 합성 불가)"
        fi
    fi

    if [ "$FFMPEG_FOUND" = false ]; then
        print_error "FFmpeg가 설치되지 않았습니다"
        print_info "설치 방법:"
        print_info "  macOS:  brew install ffmpeg-full  # 권장, libass 포함"
        print_info "  Ubuntu: sudo apt-get install ffmpeg libass-dev"
    elif [ "$LIBASS_SUPPORTED" = false ]; then
        print_warning "FFmpeg에 libass 지원이 없어 자막 합성 기능을 사용할 수 없습니다"
        print_info "해결 방법 (macOS):"
        print_info "  brew uninstall ffmpeg"
        print_info "  brew install ffmpeg-full"
    fi

    # 10. .env 파일 생성
    print_header "환경 변수 설정"

    if [ -f "$SKILL_DIR/.env.example" ]; then
        print_info ".env 파일 생성 중..."
        cp "$SKILL_DIR/.env.example" "$SKILL_DIR/.env"
        print_success ".env 파일 생성 완료"
        echo ""
        print_info "설정 파일 위치: $SKILL_DIR/.env"
        print_info "설정을 변경하려면:"
        print_info "  nano $SKILL_DIR/.env"
        print_info "  또는"
        print_info "  code $SKILL_DIR/.env"
    else
        print_warning ".env.example 파일을 찾을 수 없습니다"
    fi

    # 11. 완료
    print_header "설치 완료!"

    print_success "YouTube Clipper Skill 설치가 완료되었습니다"
    echo ""
    print_info "설치 위치: $SKILL_DIR"
    echo ""

    # 의존성 상태 확인
    if [ "$FFMPEG_FOUND" = false ] || [ "$LIBASS_SUPPORTED" = false ]; then
        print_warning "일부 시스템 의존성이 완전하지 않아 기능이 제한될 수 있습니다"
        echo ""
    fi

    print_info "사용 방법:"
    print_info "  AI 어시스턴트에게 다음과 같이 요청하세요:"
    print_info "  \"이 YouTube 영상을 편집해줘: https://youtube.com/watch?v=VIDEO_ID\""
    echo ""
    print_info "상세 문서:"
    print_info "  - Skill 사용 가이드: $SKILL_DIR/SKILL.md"
    print_info "  - 프로젝트 문서: $SKILL_DIR/README.md"
    print_info "  - 기술 노트: $SKILL_DIR/TECHNICAL_NOTES.md"
    echo ""
    print_success "즐거운 사용 되세요! 🎉"
    echo ""
}

# 오류 처리
trap 'print_error "설치 중 오류가 발생했습니다"; exit 1' ERR

# 메인 함수 실행
main
