"""확인 실험 — 군집 중심 고정: 본 실험의 군집 데이터는 시드에 N이 들어가 N마다 군집 위치가 달랐다.
군집 중심을 N과 무관하게 고정하면 결론(기울기)이 달라지는지 확인한다.

본 실험의 데이터(data/)와 src/datagen.py는 바꾸지 않는다. 이 스크립트 안에서만 중심을 고정한 데이터를 만든다.

실행:  python3 scripts/cluster_check.py   →  report/cluster_check.csv  (10초 이내)
"""

import csv
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.datagen import CLUSTER_SIGMA, MARGIN, N_CLUSTERS, SPACE, generate  # noqa: E402
from src.quadtree import quadtree  # noqa: E402
from src.uniform_grid import uniform_grid  # noqa: E402
from scripts.charts import slope  # noqa: E402

NS = [100, 500, 1000, 3000, 5000]
RADII = [4, 12]
METHODS = [
    ("Grid cell=20", lambda c: uniform_grid(c, 20)),
    ("Quadtree cap=8", lambda c: quadtree(c, 8, 8)),
]


def fixed_center_clusters(n, r, seed=0):
    """src/datagen.py의 군집 생성과 같은 방식이지만, 군집 중심만 N과 무관한 시드로 고정한다."""
    margin = 3 * CLUSTER_SIGMA
    crng = random.Random(f"clustered-centers-{seed}")
    centers = [(crng.uniform(margin, SPACE - margin), crng.uniform(margin, SPACE - margin))
               for _ in range(N_CLUSTERS)]
    rng = random.Random(f"clustered-{n}-{seed}")
    lo, hi = MARGIN, SPACE - MARGIN
    circles = []
    while len(circles) < n:
        cx, cy = centers[len(circles) % N_CLUSTERS]
        x, y = rng.gauss(cx, CLUSTER_SIGMA), rng.gauss(cy, CLUSTER_SIGMA)
        if lo <= x <= hi and lo <= y <= hi:
            circles.append((x, y, float(r)))
    return circles


def main():
    rows = []
    for version, make in (("본 실험 (N마다 위치 다름)", lambda n, r: generate(n, "clustered", r, 0)),
                          ("중심 고정", fixed_center_clusters)):
        for r in RADII:
            for n in NS:
                circles = make(n, r)
                for name, fn in METHODS:
                    pairs, stats = fn(circles)
                    rows.append({"version": version, "r": r, "n": n, "method": name,
                                 "checks": stats["checks"], "pairs": len(pairs),
                                 "density_e4": round(len(pairs) / n / n * 1e4, 1),
                                 "parent_held": stats.get("parent_held", "")})

    out = os.path.join(ROOT, "report", "cluster_check.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print("저장:", os.path.relpath(out, ROOT))

    print("\n충돌 밀도 (충돌 쌍 / N^2 x 10^4), N = " + ", ".join(map(str, NS)))
    for version in ("본 실험 (N마다 위치 다름)", "중심 고정"):
        for r in RADII:
            d = [x["density_e4"] for x in rows if x["version"] == version and x["r"] == r
                 and x["method"] == METHODS[0][0]]
            print(f"  {version:16s} r={r:<2} {d}")

    print("\n검사 횟수 기울기 (N=500~5000)")
    print(f"  {'':16s} {'r':>3} {'방법':16s} {'기울기':>6}")
    for version in ("본 실험 (N마다 위치 다름)", "중심 고정"):
        for r in RADII:
            for name, _ in METHODS:
                pts = [(x["n"], x["checks"]) for x in rows if x["version"] == version and x["r"] == r
                       and x["method"] == name and x["n"] >= 500]
                print(f"  {version:16s} {r:>3} {name:16s} {slope(pts):>6.2f}")


if __name__ == "__main__":
    main()
