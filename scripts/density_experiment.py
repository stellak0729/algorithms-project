
"""추가 실험 - 밀도 고정 시 알고리즘 성능 비교

원의 개수가 늘어나도 밀도가 같도록 공간 크기를 조절한다.
공간 한 변의 길이: L = 1000 × √(N/1000)
"""

import csv
import math
import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.brute_force import brute_force
from src.uniform_grid import uniform_grid
from src.quadtree import quadtree
from scripts.charts import slope

NS = [100, 500, 1000, 3000, 5000]
RADII = [4, 12]
MARGIN = 12.0


def side_length(n):
    # 원의 개수에 맞게 공간 크기를 조절한다.
    return 1000 * math.sqrt(n / 1000)


def make_circles(n, r, seed=0):
    # 일정한 범위 안에 원을 무작위로 만든다.
    L = side_length(n)
    rng = random.Random(f"density-{n}-{seed}")
    circles = []

    for _ in range(n):
        x = rng.uniform(MARGIN, L - MARGIN)
        y = rng.uniform(MARGIN, L - MARGIN)
        circles.append((x, y, r))

    return circles


def main():
    rows = []
    methods = [
        ("Grid cell=20", lambda c: uniform_grid(c, 20)),
        ("Grid cell=40", lambda c: uniform_grid(c, 40)),
        ("Quadtree cap=8", lambda c: quadtree(c, 8, 8)),
    ]

    for r in RADII:
        for n in NS:
            circles = make_circles(n, r)
            expected = brute_force(circles)[0] if n <= 1000 else None

            for name, fn in methods:
                # 알고리즘 실행
                pairs, stats = fn(circles)

                # Brute Force 결과와 비교
                if expected is not None:
                    assert pairs == expected

                # 실험 결과 저장
                rows.append({
                    "r": r,
                    "n": n,
                    "L": side_length(n),
                    "method": name,
                    "checks": stats["checks"],
                    "pairs": len(pairs)
                })

    out = os.path.join(ROOT, "report", "density_results.csv")

    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["r", "n", "L", "method", "checks", "pairs"])
        w.writeheader()
        w.writerows(rows)

    print("저장:", os.path.relpath(out, ROOT))

    # 검사 횟수의 기울기 계산
    print(f"\n{'r':>3} {'방법':16s} {'검사 횟수 기울기':>14s}")

    for r in RADII:
        for name, _ in methods:
            pts = []

            for row in rows:
                if row["r"] == r and row["method"] == name and row["n"] >= 500:
                    pts.append((row["n"], row["checks"]))

            value = slope(pts)
            print(f"{r:>3} {name:16s} {value:>14.2f}")


if __name__ == "__main__":
    main()
