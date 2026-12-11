"""측정 스크립트 테스트 — 작은 조건으로 돌려 CSV 형식과 정확도 열을 확인한다.

실행:  python run.py test
"""

import csv
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from scripts.bench import FIELDS, METHODS, run  # noqa: E402


def test_bench_small():
    with tempfile.TemporaryDirectory() as d:
        out = os.path.join(d, "results.csv")
        rows = run(ns=[100], repeats=2, out=out, verbose=False)
        assert len(rows) == 2 * 1 * 2 * len(METHODS)      # 분포 2 x N 1 x 반지름 2 x 방법 6
        assert all(r["correct"] for r in rows)
        assert all(r["time_ms_median"] >= 0 and r["peak_kb"] > 0 for r in rows)
        with open(out, newline="") as f:
            reader = csv.DictReader(f)
            assert reader.fieldnames == FIELDS
            assert len(list(reader)) == len(rows)
        assert os.path.exists(os.path.join(d, "environment.txt"))


def test_brute_force_checks_formula():
    with tempfile.TemporaryDirectory() as d:
        rows = run(ns=[100], repeats=1, out=os.path.join(d, "r.csv"), verbose=False)
    for r in rows:
        if r["method"] == "brute_force":
            assert r["checks"] == 100 * 99 // 2


def main():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        t()
        print("통과:", t.__name__)
    print(f"전체 {len(tests)}개 테스트 통과")


if __name__ == "__main__":
    main()
