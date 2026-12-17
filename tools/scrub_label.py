#!/usr/bin/env python3
"""생성 이미지에 남은 목라벨 글자를 같은 천 질감으로 덮는다.

CLAUDE.md 규칙 3 — "브랜드 로고·브랜드명·글자 사용 금지".
Midjourney가 티셔츠 목에 읽히지 않는 라벨 글자를 그려 넣어, 바로 아래
같은 옷·같은 조명의 천 조각을 가장자리를 부드럽게 blur 처리해 덮었다.
색 보정이나 내용 변경은 하지 않았다 — 덮기만 했다.

    python3 scrub_label.py <입력.png> <출력.jpg>
"""
import sys
import pathlib
from PIL import Image, ImageFilter, ImageDraw

# 라벨 글자가 있는 자리와, 그 자리를 덮을 같은 천의 자리 (원본 1024x1024 기준)
LABEL = (130, 575, 178, 603)   # 지울 영역 (글자 + 여유)
SOURCE_DY = 46                 # 바로 아래 같은 천에서 가져온다
FEATHER = 4                    # 가장자리를 흐려 이음매를 없앤다


def scrub(src: pathlib.Path, dst: pathlib.Path) -> None:
    im = Image.open(src).convert("RGB")
    if im.size != (1024, 1024):
        sys.exit(f"좌표는 1024x1024 기준입니다. 실제 크기: {im.size}")

    x0, y0, x1, y1 = LABEL
    before_hi = im.crop(LABEL).convert("L").getextrema()[1]
    patch = im.crop((x0, y0 + SOURCE_DY, x1, y1 + SOURCE_DY))

    mask = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (FEATHER, FEATHER, x1 - x0 - FEATHER - 1, y1 - y0 - FEATHER - 1), radius=6, fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(FEATHER))

    im.paste(patch, (x0, y0), mask)

    # 덮은 자리가 '가져온 천'만큼 평평해졌는지 확인한다.
    # 글자는 주변 천보다 밝아서, 남아 있으면 최댓값이 소스보다 크게 나온다.
    ref_hi = patch.convert("L").getextrema()[1]
    after_hi = im.crop(LABEL).convert("L").getextrema()[1]
    if after_hi > ref_hi + 10:
        sys.exit(f"🚫 덮은 자리가 아직 밝습니다 (덮은 뒤 {after_hi} > 천 {ref_hi}). 좌표를 확인하세요.")

    im.save(dst, quality=82)
    print(f"✓ 라벨 제거 · 밝기 최댓값 {before_hi} → {after_hi} (주변 천 {ref_hi}) → {dst.name}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    scrub(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
