# ============================================================
# [AI 사용 표기]
# - AI 종류    : Claude Opus 5.5 (Anthropic, Claude Code)
# - 사용 목적  : main.py 구현 방향 힌트, 직접 작성한 코드 검수
#                (코드는 이찬민이 직접 작성, AI는 설명과 오류 지적만)
# - 프롬프트   : "main.py에서 DataStore를 만들고 App 창을 띄우는 시작 코드를 짜려고 해. 코드는 쓰지 말고, ① data 폴더 경로를 어떻게 정해야 어느 폴더에서 실행해도 안 깨지는지 ② if __name__ == "__main__":이 왜 필요한지만 설명해 줘"
# - 사용한 사람: 이찬민
# - 날짜       : 2026-11-07
# - 범위       : 설명·검수만 (코드는 직접 작성)
# - 담당 팀원  : 이찬민 (dopar07, PR #2)
# ============================================================
"""동네냉장고 실행 파일.   실행:  python main.py"""

from pathlib import Path

from gui_app import App
from storage import DataStore

DATA_DIR = Path(__file__).resolve().parent / "data"


def main() -> None:
    store = DataStore(DATA_DIR)
    App(store).mainloop()


if __name__ == "__main__":
    main()
