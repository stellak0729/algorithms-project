"""생성된 데이터 분포를 그림으로 확인한다 (보고서 3장 '실험 설계'에 사용).

실행:  python scripts/preview_data.py   →  report/data_preview.png
"""

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.collections import PatchCollection  # noqa: E402
from matplotlib.patches import Circle  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.datagen import SPACE, load_csv  # noqa: E402
from scripts.generate_data import data_path  # noqa: E402

N = 1000


def main():
    fig, axes = plt.subplots(2, 2, figsize=(10, 10))
    for i, dist in enumerate(["uniform", "clustered"]):
        for j, r in enumerate([4, 12]):
            ax = axes[i][j]
            circles = load_csv(data_path(dist, N, r))
            patches = [Circle((x, y), rr) for x, y, rr in circles]
            ax.add_collection(PatchCollection(patches, facecolor="#1aa39a",
                                              edgecolor="none", alpha=0.6))
            ax.set_xlim(0, SPACE)
            ax.set_ylim(0, SPACE)
            ax.set_aspect("equal")
            ax.set_title(f"{dist}, N={N}, r={r}")
    fig.tight_layout()
    os.makedirs(os.path.join(ROOT, "report"), exist_ok=True)
    out = os.path.join(ROOT, "report", "data_preview.png")
    fig.savefig(out, dpi=110)
    print("저장:", os.path.relpath(out, ROOT))


if __name__ == "__main__":
    main()
