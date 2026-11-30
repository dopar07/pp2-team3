# ============================================================
# [AI 사용 표기]
# - AI 종류    : Claude Opus 5.5 (Anthropic, Claude Code)
# - 사용 목적  : 데이터 집계·시각화 연결 흐름 파악: store.stats()와 orders_of_buyer() 결과가 카드·차트·표 세 곳에 어떻게 반영되는지 구조 이해하기
# - 프롬프트   : "마이페이지 탭의 분류별 막대그래프와 주문 내역 표를 직접 구현하려 해. 실행 코드는 한 줄도 쓰지 말고
# - 필요한 데이터 조회 메서드 역할, 
# - 화면 갱신 순서
# - 막대 너비 계산 시 주의할 힌트만 두 단계로 알려 줘."
# - 사용한 사람: 이서준
# - 날짜       : 2026-11-07
# - 범위       : store.stats()와 orders_of_buyer() 결과가 카드·차트·표·refresh_all()에 반영되는 흐름 확인
# - 담당 팀원  : 이서준 (seojun5402, PR #4)
# ============================================================
# 수정: 이찬민 (Claude Code 사용), 2026-11-30, CSV 저장 실패(엑셀에서 파일이 열려 있는 경우 등) 시 오류 안내창 표시
"""마이페이지 탭: 나의 절약·환경 기여도 + 주문 내역."""

import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from gui_app import GREEN
from gui_market import build_tree
from models import won


class MyPageTab(ttk.Frame):
    ORDER_COLUMNS = (("order_id", "주문번호", 80), ("title", "상품명", 230), ("qty", "수량", 55),
                     ("total", "결제금액", 90), ("saved", "절약", 80), ("method", "수령", 60),
                     ("created", "주문일시", 130), ("status", "상태", 80))
    CARDS = (("saved_money", "💰 아낀 생활비"), ("saved_kg", "🥬 구한 식재료"),
             ("co2_kg", "🌍 줄인 온실가스(추정)"), ("order_count", "🧾 구매 횟수"))

    def __init__(self, master, main):
        super().__init__(master, padding=10)
        self.main = main

        # ---- 통계 카드 ----
        cards = ttk.Frame(self)
        cards.pack(fill="x")
        self.card_labels = {}
        for col, (key, title) in enumerate(self.CARDS):
            box = ttk.LabelFrame(cards, text=title, padding=(14, 6))
            box.grid(row=0, column=col, sticky="nsew", padx=4)
            cards.columnconfigure(col, weight=1)
            self.card_labels[key] = ttk.Label(box, text="-", style="Big.TLabel")
            self.card_labels[key].pack()

        # 하단 버튼을 먼저 bottom에 배치해야 목록이 늘어나도 버튼이 가려지지 않는다
        btns = ttk.Frame(self)
        btns.pack(side="bottom", fill="x", pady=6)
        ttk.Button(btns, text="주문 취소", command=self.cancel_order).pack(side="left")
        ttk.Button(btns, text="CSV로 내보내기", command=self.export_csv).pack(side="left", padx=6)

        chart_box = ttk.LabelFrame(self, text="분류별 구한 식재료 (g)", padding=6)
        chart_box.pack(fill="x", pady=10)
        self.chart = tk.Canvas(chart_box, height=170, bg="white", highlightthickness=0)
        self.chart.pack(fill="both", expand=True)
        self.chart.bind("<Configure>", lambda e: self.draw_chart())

        # ---- 주문 내역 ----
        ttk.Label(self, text="내 주문 내역", style="H2.TLabel").pack(anchor="w")
        orders = ttk.Frame(self)
        orders.pack(fill="both", expand=True, pady=(4, 0))
        self.order_tree = build_tree(orders, self.ORDER_COLUMNS, height=7)
        self.stats = {}
        self.refresh()

    def refresh(self) -> None:
        store, user = self.main.store, self.main.user
        self.stats = store.stats(user.user_id)
        s = self.stats
        self.card_labels["saved_money"].config(text=won(s["saved_money"]))
        self.card_labels["saved_kg"].config(text=f"{s['saved_kg']:.1f} kg")
        self.card_labels["co2_kg"].config(text=f"{s['co2_kg']:.1f} kg")
        self.card_labels["order_count"].config(text=f"{s['order_count']} 회")

        self.order_tree.delete(*self.order_tree.get_children())
        for o in store.orders_of_buyer(user.user_id):
            self.order_tree.insert("", "end", iid=o.order_id, values=(
                o.order_id, o.item_title, o.quantity, won(o.total), won(o.saved_money),
                o.method, o.created_at, o.status))
        self.draw_chart()

    def draw_chart(self) -> None:
        c = self.chart
        c.delete("all")
        data = sorted(self.stats.get("by_category", {}).items(), key=lambda kv: -kv[1])
        w, h = c.winfo_width(), c.winfo_height()
        if not data:
            c.create_text(w / 2, h / 2, text="아직 구매 내역이 없어요. 동네 장터에서 첫 구매를 해보세요!",
                          fill="#888888")
            return
        top = max(v for _, v in data)
        left, right, row_h = 100, 80, min(30, (h - 10) / len(data))
        for i, (cat, grams) in enumerate(data):
            y = 8 + i * row_h
            bar_w = (w - left - right) * grams / top
            c.create_text(left - 10, y + row_h / 2, text=cat, anchor="e")
            c.create_rectangle(left, y + 4, left + bar_w, y + row_h - 4, fill=GREEN, outline="")
            c.create_text(left + bar_w + 6, y + row_h / 2, text=f"{grams:,}g", anchor="w")

    def cancel_order(self) -> None:
        sel = self.order_tree.selection()
        if not sel:
            messagebox.showinfo("주문 취소", "취소할 주문을 선택하세요.", parent=self)
            return
        if not messagebox.askyesno("주문 취소", "이 주문을 취소할까요?", parent=self):
            return
        try:
            self.main.store.cancel_order(self.main.user, sel[0])
        except ValueError as e:
            messagebox.showerror("주문 취소", str(e), parent=self)
            return
        self.main.refresh_all()

    def export_csv(self) -> None:
        path = filedialog.asksaveasfilename(
            parent=self, title="주문 내역 저장", defaultextension=".csv",
            initialfile=f"동네냉장고_주문내역_{self.main.user.user_id}.csv",
            filetypes=[("CSV 파일", "*.csv")])
        if not path:
            return
        try:
            count = self.main.store.export_orders_csv(self.main.user.user_id, path)
        except OSError as e:
            messagebox.showerror("CSV 내보내기", f"파일을 저장하지 못했습니다.\n엑셀 등에서 열려 있으면 닫고 다시 시도하세요.\n({e})", parent=self)
            return
        messagebox.showinfo("CSV 내보내기", f"{count}건을 저장했습니다.\n{path}", parent=self)
