"""차트·기울기 생성 테스트 — 작은 측정 결과로 SVG와 slopes.csv가 만들어지는지 확인한다.

실행:  python run.py test
"""

import csv
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from scripts.bench import run  # noqa: E402
from scripts.charts import figure, load, slope, slopes, summary  # noqa: E402


def test_slope_exact():
    assert abs(slope([(10, 100), (100, 10000), (1000, 1000000)]) - 2.0) < 1e-9
    assert abs(slope([(10, 5), (100, 50)]) - 1.0) < 1e-9


def test_charts_from_small_bench():
    with tempfile.TemporaryDirectory() as d:
        src = os.path.join(d, "results.csv")
        run(ns=[100, 500], repeats=1, out=src, verbose=False)
        rows = load(src)
        svg = os.path.join(d, "fig.svg")
        figure(rows, "checks", "test", "checks", svg, verbose=False)
        with open(svg, encoding="utf-8") as f:
            text = f.read()
        assert text.startswith("<svg") and "</svg>" in text and "Brute Force" in text
        out = os.path.join(d, "slopes.csv")
        result = slopes(rows, out, nmin=100, verbose=False)
        bf = [r for r in result if r["series"] == "Brute Force"]
        assert all(abs(r["slope_checks"] - 2.0) < 0.05 for r in bf)
        with open(out, newline="") as f:
            assert len(list(csv.DictReader(f))) == len(result)
        md = summary(rows, os.path.join(d, "summary.md"), verbose=False)
        assert any("Brute Force | " in line and "1.0x" in line for line in md)
        assert not any("불일치" in line for line in md)


def main():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        t()
        print("통과:", t.__name__)
    print(f"전체 {len(tests)}개 테스트 통과")


if __name__ == "__main__":
    main()
