#!/usr/bin/env python3
"""index.html + styles.css + images/ → 단일 HTML 파일.

수업 제출 사이트(deck-showcase)는 CSS·JS·이미지가 모두 인라인된
독립 실행형 HTML 한 파일만 받는다 (4,000,000바이트 이하).

    python3 bundle_single_file.py <출력.html>
"""
import base64
import mimetypes
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SRC = HERE.parent
LIMIT = 4_000_000


def build() -> str:
    html = (SRC / "index.html").read_text(encoding="utf-8")

    # 1. 스타일시트를 인라인으로
    css = (SRC / "styles.css").read_text(encoding="utf-8")
    html, n = re.subn(r'<link rel="stylesheet" href="styles\.css[^"]*">',
                      "<style>\n" + css + "\n</style>", html, count=1)
    if n != 1:
        sys.exit("styles.css 링크를 찾지 못했습니다.")

    # 2. 이미지를 data URI 로
    used = sorted(set(re.findall(r'src="(images/[^"]+)"', html)))
    for rel in used:
        f = SRC / rel
        if not f.exists():
            sys.exit(f"이미지가 없습니다: {rel}")
        mime = mimetypes.guess_type(f.name)[0] or "application/octet-stream"
        uri = f"data:{mime};base64," + base64.b64encode(f.read_bytes()).decode("ascii")
        html = html.replace(f'src="{rel}"', f'src="{uri}"')

    # 3. 남은 로컬 참조가 없는지 확인한다 (샌드박스에서는 열리지 않는다)
    leftover = re.findall(r'(?:src|href)="(?!https?:|data:|#)([^"]+)"', html)
    if leftover:
        sys.exit(f"인라인되지 않은 로컬 참조가 남았습니다: {sorted(set(leftover))}")

    print(f"  스타일 1개 · 이미지 {len(used)}개 인라인")
    return html


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    out = pathlib.Path(sys.argv[1])
    html = build()
    data = html.encode("utf-8")
    if len(data) > LIMIT:
        sys.exit(f"🚫 {len(data):,}바이트 — 제한 {LIMIT:,}바이트를 넘습니다. 이미지를 더 줄이세요.")
    out.write_bytes(data)
    print(f"✓ {out.name} · {len(data):,}바이트 (제한의 {len(data)/LIMIT:.0%})")


if __name__ == "__main__":
    main()
