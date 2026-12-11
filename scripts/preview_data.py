"""생성된 데이터 분포를 그림(SVG)으로 확인한다 — 표준 라이브러리만 사용.

실행:  python run.py preview   →  report/data_preview.svg
보고서 3장 '실험 설계'에 넣는 그림: N=1000, 균등/군집 x r=4/12
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.datagen import SPACE, load_csv  # noqa: E402
from scripts.generate_data import data_path  # noqa: E402

N = 1000
SIZE = 420          # 패널 한 변(px)
COLOR = "#257de0"
TEXT = "#191919"
FRAME = "#999999"


def main():
    gap, top = 30, 40
    w = 2 * SIZE + 3 * gap
    h = 2 * (SIZE + top) + gap
    scale = SIZE / SPACE
    out_lines = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                 f'viewBox="0 0 {w} {h}" style="font-family:Helvetica,Arial,sans-serif">',
                 f'<rect width="{w}" height="{h}" fill="#ffffff"/>']
    for i, dist in enumerate(["uniform", "clustered"]):
        for j, r in enumerate([4, 12]):
            ox = gap + j * (SIZE + gap)
            oy = i * (SIZE + top + gap // 2) + top
            out_lines.append(f'<text x="{ox}" y="{oy - 10}" font-size="15" font-weight="600" '
                             f'fill="{TEXT}">{dist}, N={N}, r={r}</text>')
            out_lines.append(f'<rect x="{ox}" y="{oy}" width="{SIZE}" height="{SIZE}" '
                             f'fill="none" stroke="{FRAME}" stroke-width="1"/>')
            out_lines.append(f'<g fill="{COLOR}" fill-opacity="0.55">')
            for x, y, rr in load_csv(data_path(dist, N, r)):
                # SVG의 y축은 아래로 증가하므로 뒤집어 그림(원점이 왼쪽 아래)
                out_lines.append(f'<circle cx="{ox + x * scale:.1f}" cy="{oy + SIZE - y * scale:.1f}" '
                                 f'r="{max(rr * scale, 0.8):.2f}"/>')
            out_lines.append("</g>")
    out_lines.append("</svg>")
    os.makedirs(os.path.join(ROOT, "report"), exist_ok=True)
    out = os.path.join(ROOT, "report", "data_preview.svg")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines) + "\n")
    print("저장:", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
