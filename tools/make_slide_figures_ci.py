"""발표 6번 슬라이드 전용 차트 — 신뢰구간 하나만 크게.

04_experiment.ipynb 의 그림은 두 패널(개별 점 + 신뢰구간)이라 발표 화면에서 작다.
30초 안에 읽혀야 하므로, 슬라이드에서 말하려는 '구간이 0을 지난다' 하나만 크게 그린다.
수치는 노트북과 같은 데이터·같은 시드로 다시 계산한다.
"""
from pathlib import Path
import matplotlib.font_manager as fm
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd

ROOT = Path("/Users/hwangsua/orca/projects/데이터리터러시_기말발표")
RANDOM_STATE = 42

cands = ["Apple SD Gothic Neo", "AppleGothic", "Pretendard", "Malgun Gothic", "Nanum Gothic"]
inst = {f.name for f in fm.fontManager.ttflist}
kf = next((f for f in cands if f in inst), None)
latin = [f for f in ["Helvetica", "Arial", "DejaVu Sans"] if f in inst]
if kf:
    plt.rcParams["font.family"] = [kf] + latin
plt.rcParams["axes.unicode_minus"] = False

ACCENT, INK, INK_MUTE, HAIRLINE, WARM = "#0066cc", "#1d1d1f", "#7a7a7a", "#e0e0e0", "#c2410c"
plt.rcParams.update({
    "figure.facecolor": "#ffffff", "axes.facecolor": "#ffffff",
    "axes.edgecolor": HAIRLINE, "axes.labelcolor": INK, "axes.titlecolor": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True,
    "grid.color": HAIRLINE, "grid.linewidth": 0.9, "grid.linestyle": "-",
    "xtick.color": INK_MUTE, "ytick.color": INK_MUTE,
    "savefig.dpi": 200, "savefig.bbox": "tight",
})

raw = pd.read_csv(ROOT / "02_content/data/raw/experiment_responses.csv")
if raw["is_test"].dtype == object:
    raw["is_test"] = raw["is_test"].astype(str).str.lower().isin(["true", "1", "t"])
df = raw[~raw["is_test"]].drop_duplicates(subset="participant_id")
a = df.loc[df["variant"] == "A", "price_krw"].to_numpy(float)
b = df.loc[df["variant"] == "B", "price_krw"].to_numpy(float)

# ⚠️ 신뢰구간을 여기서 다시 계산하면 노트북과 미세하게 달라진다.
#    부트스트랩은 난수를 쓰는데, 노트북에서는 순열검정이 같은 rng 를 먼저 소비하기 때문이다.
#    슬라이드 수치는 노트북 실행 결과여야 하므로(CLAUDE.md 규칙 1),
#    key_numbers.md 가 기록한 값을 그대로 읽어 쓴다.
import json, re
kn = json.loads((ROOT / "02_content/_key_numbers/04_experiment.json").read_text())
val = kn["entries"]["실험_차이"]["value"]      # 예: "+9,332원 (95% CI -15,750 ~ +37,028원)"
nums = [float(x.replace(",", "")) for x in re.findall(r"[-+]?[\d,]+(?=원| )", val)[:3]]
diff, lo, hi = nums[0], nums[1], nums[2]
print(f"key_numbers.md 에서 읽음: {val}")

fig, ax = plt.subplots(figsize=(9.2, 3.6))
ax.axvline(0, color=INK, linewidth=2)
ax.annotate("차이 없음", xy=(0, 0.58), ha="center", fontsize=13, color=INK, fontweight="600")
ax.plot([lo, hi], [0, 0], color=ACCENT, linewidth=7, solid_capstyle="round", zorder=2)
ax.plot([diff], [0], "o", color=ACCENT, markersize=19,
        markeredgecolor="#ffffff", markeredgewidth=3, zorder=3)
ax.annotate(f"+{diff:,.0f}원", xy=(diff, 0), xytext=(0, 26), textcoords="offset points",
            ha="center", fontsize=17, color=INK, fontweight="700")
for v, align in [(lo, "right"), (hi, "left")]:
    ax.annotate(f"{v:+,.0f}", xy=(v, 0), xytext=(0, -30), textcoords="offset points",
                ha="center", fontsize=13, color=INK_MUTE)

ax.set_yticks([]); ax.set_ylim(-0.85, 0.95)
ax.set_xlabel("B − A 평균 차이 (원)", fontsize=14)
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda v, _: f"{v:,.0f}"))
ax.tick_params(axis="x", labelsize=12)
ax.grid(axis="x"); ax.grid(axis="y", visible=False)
ax.spines["left"].set_visible(False)
ax.set_title("95% 신뢰구간이 0을 지난다 — 차이가 없다는 가능성도 남아 있다",
             loc="left", fontsize=15, fontweight="600", pad=14)
fig.text(0.0, -0.10,
         f"참여자 {len(df)}명 무작위 배정 (A {len(a)} · B {len(b)}) · 순열검정 2만회 p=0.537 · "
         "부트스트랩 2만회 · 출처 [D-03] · 실험",
         ha="left", fontsize=11, color=INK_MUTE)
fig.tight_layout()

out = ROOT / "03_deck/slides/figures/f_experiment_ci.png"
fig.savefig(out)
print(f"저장: {out.name}")
print(f"  차이 {diff:+,.0f}원 · CI {lo:+,.0f} ~ {hi:+,.0f}  (노트북 값과 일치해야 함)")
