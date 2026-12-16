"""발표 2번 슬라이드 전용 차트 — 티셔츠 한 카테고리만.

02_market.ipynb 의 rq1 그림은 3개 카테고리를 세로로 쌓은 '분석용'이다.
발표에서는 26초 안에 읽혀야 하므로 티셔츠 하나만 가로로 넓게 그린다.
수치는 clean 테이블에서 같은 방식으로 다시 계산하므로 노트북 결과와 일치한다.
"""
from pathlib import Path
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

ROOT = Path("/Users/hwangsua/orca/projects/데이터리터러시_기말발표")
MIN_ITEMS = 10

cands = ["Apple SD Gothic Neo", "AppleGothic", "Pretendard", "Malgun Gothic", "Nanum Gothic"]
inst = {f.name for f in fm.fontManager.ttflist}
kf = next((f for f in cands if f in inst), None)
latin = [f for f in ["Helvetica", "Arial", "DejaVu Sans"] if f in inst]
if kf:
    plt.rcParams["font.family"] = [kf] + latin
plt.rcParams["axes.unicode_minus"] = False

ACCENT, INK, INK_MUTE, HAIRLINE, MUTED = "#0066cc", "#1d1d1f", "#7a7a7a", "#e0e0e0", "#c7d7ea"
plt.rcParams.update({
    "figure.facecolor": "#ffffff", "axes.facecolor": "#ffffff",
    "axes.edgecolor": HAIRLINE, "axes.labelcolor": INK, "axes.titlecolor": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True,
    "grid.color": HAIRLINE, "grid.linewidth": 0.8, "grid.linestyle": "-",
    "xtick.color": INK_MUTE, "ytick.color": INK_MUTE,
    "savefig.dpi": 200, "savefig.bbox": "tight",
})

d = pd.read_parquet(ROOT / "02_content/data/clean/market_clean.parquet")
t = d[d.category == "티셔츠"]
vc = t.brand.value_counts()
g = (t[t.brand.isin(vc[vc >= MIN_ITEMS].index)]
     .groupby("brand").price_eur.agg(상품수="size", 중앙값="median")
     .sort_values("중앙값", ascending=False))

show = pd.concat([g.head(6), g.tail(6)])
pos = np.arange(len(show))[::-1]
colors = [ACCENT if i in (0, len(show) - 1) else MUTED for i in range(len(show))]

fig, ax = plt.subplots(figsize=(8.6, 5.0))
ax.barh(pos, show["중앙값"], color=colors, height=0.7)
ax.set_yticks(pos)
ax.set_yticklabels([f"{b.title()}  (n={int(c)})" for b, c in zip(show.index, show["상품수"])],
                   fontsize=11)
for i, (p, v) in enumerate(zip(pos, show["중앙값"])):
    if i in (0, len(show) - 1):
        ax.annotate(f"{v:,.0f}", xy=(v, p), xytext=(6, 0), textcoords="offset points",
                    va="center", fontsize=12, color=INK, fontweight="600")

cut = len(show) // 2
ax.axhline(pos[cut] + 0.5, color=INK_MUTE, linewidth=1, linestyle=(0, (2, 3)))
ax.annotate(f"가운데 {len(g) - len(show)}개 브랜드 생략",
            xy=(ax.get_xlim()[1], pos[cut] + 0.5), xytext=(-4, 4),
            textcoords="offset points", ha="right", va="bottom",
            fontsize=10, color=INK_MUTE)

ratio = show["중앙값"].iloc[0] / show["중앙값"].iloc[-1]
ax.set_xlabel("가격 중앙값 (EUR)", fontsize=12)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
ax.set_title(f"티셔츠 · 브랜드별 가격 중앙값 — 최고 ÷ 최저 = {ratio:,.2f}배",
             loc="left", fontsize=13, fontweight="600", pad=12)
fig.text(0.0, -0.03,
         f"브랜드당 상품 {MIN_ITEMS}개 이상 {len(g)}개 브랜드 · {int(g['상품수'].sum()):,}개 상품. "
         "출처 [D-01] [D-02] · 관측 데이터 — 인과 아님",
         ha="left", fontsize=10, color=INK_MUTE)
fig.tight_layout()

out = ROOT / "03_deck/slides/figures/f_rq1_tshirt.png"
fig.savefig(out)
print(f"저장: {out.name}")
print(f"  배율 {ratio:.2f} | 최고 {show.index[0]} {show['중앙값'].iloc[0]:,.0f} | "
      f"최저 {show.index[-1]} {show['중앙값'].iloc[-1]:,.0f}")
print(f"  브랜드 {len(g)}개 · 상품 {int(g['상품수'].sum()):,}개")
