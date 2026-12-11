"""세 알고리즘 성능 측정 → report/results.csv

실행:  python run.py bench          # 전체 (N 100~5000, 조건당 10회) — 수 분 소요
       python run.py bench-quick    # 빠른 확인용 (N 100~1000, 조건당 3회)

측정 규칙 (중간 발표 7·8번 슬라이드)
  - 같은 입력 CSV를 모든 방법이 사용, CSV 읽기 시간은 측정에서 제외
  - 시간: 자료구조 생성 + 후보 탐색 + 충돌 판정 전체. 조건당 REPEATS회 반복 후 중앙값
          (각 반복 전에 gc.collect(), 측정 중에는 gc를 꺼서 잡음을 줄임)
  - 메모리: 시간과 별도로 1회 더 실행해 tracemalloc의 최대 할당량(peak) 기록
          (tracemalloc은 실행을 느리게 하므로 시간 측정과 섞지 않음)
  - 정확도: 매 조건마다 Brute Force 결과와 충돌 쌍 집합이 완전히 같은지 확인
"""

import csv
import gc
import os
import platform
import statistics
import sys
import time
import tracemalloc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.brute_force import brute_force  # noqa: E402
from src.datagen import load_csv  # noqa: E402
from src.quadtree import quadtree  # noqa: E402
from src.uniform_grid import uniform_grid  # noqa: E402
from scripts.generate_data import DISTS, NS, RADII, data_path  # noqa: E402

# (방법 이름, 설정 표기, 실행 함수)
METHODS = [
    ("brute_force", "-", lambda c: brute_force(c)),
    ("uniform_grid", "cell=20", lambda c: uniform_grid(c, 20)),
    ("uniform_grid", "cell=40", lambda c: uniform_grid(c, 40)),
    ("uniform_grid", "cell=80", lambda c: uniform_grid(c, 80)),
    ("quadtree", "cap=8,depth=8", lambda c: quadtree(c, 8, 8)),
    ("quadtree", "cap=16,depth=8", lambda c: quadtree(c, 16, 8)),
]

EXTRA = ["cells", "entries", "nodes", "depth", "parent_held"]
FIELDS = (["dist", "n", "r", "method", "param", "repeats",
           "time_ms_median", "time_ms_min", "time_ms_max",
           "candidates", "checks", "pairs", "correct", "peak_kb"] + EXTRA)


def _time_once(fn, circles):
    gc.collect()
    gc.disable()
    try:
        t0 = time.perf_counter()
        result = fn(circles)
        t1 = time.perf_counter()
    finally:
        gc.enable()
    return (t1 - t0) * 1000.0, result


def _peak_kb(fn, circles):
    gc.collect()
    tracemalloc.start()
    try:
        fn(circles)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return peak / 1024.0


def run(ns=NS, repeats=10, out=None, verbose=True):
    """모든 조건을 측정해 CSV로 저장하고, 행 목록을 반환한다."""
    out = out or os.path.join(ROOT, "report", "results.csv")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    rows = []
    total = len(DISTS) * len(ns) * len(RADII) * len(METHODS)
    done = 0
    for dist in DISTS:
        for n in ns:
            for r in RADII:
                circles = load_csv(data_path(dist, n, r))
                expected = None
                for name, param, fn in METHODS:
                    times = []
                    result = None
                    for _ in range(repeats):
                        ms, result = _time_once(fn, circles)
                        times.append(ms)
                    pairs, stats = result
                    if expected is None:          # 첫 방법이 Brute Force → 정답 기준
                        expected = pairs
                    row = {
                        "dist": dist, "n": n, "r": r, "method": name, "param": param,
                        "repeats": repeats,
                        "time_ms_median": round(statistics.median(times), 3),
                        "time_ms_min": round(min(times), 3),
                        "time_ms_max": round(max(times), 3),
                        "candidates": stats["candidates"], "checks": stats["checks"],
                        "pairs": len(pairs), "correct": pairs == expected,
                        "peak_kb": round(_peak_kb(fn, circles), 1),
                    }
                    for k in EXTRA:
                        row[k] = stats.get(k, "")
                    rows.append(row)
                    done += 1
                    if verbose:
                        print(f"[{done:3d}/{total}] {dist:9s} N={n:<5d} r={r:<2d} "
                              f"{name:12s} {param:15s} {row['time_ms_median']:10.2f} ms  "
                              f"정확도={'OK' if row['correct'] else 'FAIL'}")

    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)

    env = os.path.join(os.path.dirname(out), "environment.txt")
    with open(env, "w") as f:
        f.write(f"python: {sys.version.split()[0]}\n")
        f.write(f"implementation: {platform.python_implementation()}\n")
        f.write(f"platform: {platform.platform()}\n")
        f.write(f"processor: {platform.processor() or platform.machine()}\n")
        f.write(f"cpu_count: {os.cpu_count()}\n")
        f.write(f"repeats: {repeats}\n")
        f.write(f"ns: {list(ns)}\n")

    bad = [r for r in rows if not r["correct"]]
    if verbose:
        print(f"저장: {os.path.relpath(out, ROOT)} ({len(rows)}행), "
              f"{os.path.relpath(env, ROOT)}")
        print("정확도: 모든 조건이 Brute Force와 일치" if not bad
              else f"정확도: {len(bad)}개 조건 불일치!")
    return rows


def main(quick=False):
    if quick:
        rows = run(ns=[n for n in NS if n <= 1000], repeats=3,
                   out=os.path.join(ROOT, "report", "results_quick.csv"))
    else:
        rows = run()
    if not all(r["correct"] for r in rows):
        sys.exit(1)


if __name__ == "__main__":
    main(quick="--quick" in sys.argv)
