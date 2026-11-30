# ============================================================
# [AI 사용 표기]
# - AI 종류    : Claude Opus 5.5 (Anthropic, Claude Code)
# - 사용 목적  : AI를 사용하여 부족한 코드를 채우고, 코드 작성에 필요한 핵심 개념과 구현 방향을 단계별로 알 수 있도록 도움을 받았다.
# - 프롬프트   : MarketTab, MapTab, SellTab, MySalesTab, MyPageTab을 별도의 모듈로 분리하는 이유를 알려줘
#                refresh_current()와 refresh_all() 함수의 차이점과 필요한 이유를 설명해 줘
# - 사용한 사람: 이우성
# - 날짜       : 2026-11-07
# - 범위       : 설명·검수만 (코드는 직접 작성)
# - 담당 팀원  : 이우성 (woosung881, PR #3)
# ============================================================
"""메인 화면: 상단 사용자 정보 바 + 탭(장터/지도/판매등록/판매관리/마이페이지)."""

import tkinter as tk
from tkinter import ttk

from gui_map import MapTab
from gui_market import MarketTab
from gui_mypage import MyPageTab
from gui_sell import MySalesTab, SellTab
from location import DONG_NAMES


class MainFrame(ttk.Frame):
    def __init__(self, master, app):
        super().__init__(master)
        self.app = app
        user = app.current_user

        # ---- 상단 바 ----
        header = ttk.Frame(self, style="Header.TFrame", padding=(16, 10))
        header.pack(fill="x")
        ttk.Label(header, text="🧊 동네냉장고", style="Header.TLabel",
                  font=("맑은 고딕", 14, "bold")).pack(side="left")
        ttk.Button(header, text="로그아웃", command=app.show_login).pack(side="right")
        self.dong_var = tk.StringVar(value=user.dong)
        dong_box = ttk.Combobox(header, textvariable=self.dong_var, values=DONG_NAMES,
                                state="readonly", width=8)
        dong_box.pack(side="right", padx=(4, 16))
        dong_box.bind("<<ComboboxSelected>>", self.on_dong_change)
        ttk.Label(header, text=f"{user.display_name}님 · 내 동네",
                  style="Header.TLabel").pack(side="right")

        # ---- 탭 ----
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=8, pady=8)
        self.tabs = [
            (MarketTab(self.notebook, self), "🛒 동네 장터"),
            (MapTab(self.notebook, self), "🗺 동네 지도"),
            (SellTab(self.notebook, self), "➕ 상품 등록"),
            (MySalesTab(self.notebook, self), "📦 내 판매 관리"),
            (MyPageTab(self.notebook, self), "🌱 마이페이지"),
        ]
        for tab, title in self.tabs:
            self.notebook.add(tab, text=title)
        self.market = self.tabs[0][0]
        self.notebook.bind("<<NotebookTabChanged>>", lambda e: self.refresh_current())

    @property
    def store(self):
        return self.app.store

    @property
    def user(self):
        return self.app.current_user

    def refresh_current(self) -> None:
        """선택된 탭만 새로고침 (탭을 열 때마다 최신 데이터로)."""
        index = self.notebook.index("current")
        self.tabs[index][0].refresh()

    def refresh_all(self) -> None:
        for tab, _ in self.tabs:
            tab.refresh()

    def go_to_market(self) -> None:
        self.notebook.select(0)

    def on_dong_change(self, event=None) -> None:
        self.store.change_dong(self.user, self.dong_var.get())
        self.refresh_all()
