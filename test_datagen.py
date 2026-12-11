"""데이터 생성기 단위 테스트 (프레임워크 없이 assert만 사용).

실행:  python run.py test   또는   python tests/test_datagen.py
"""

import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.datagen import SPACE, generate, load_csv, save_csv  # noqa: E402


def test_count():
    for dist in ("uniform", "clustered"):
        for n in (1, 100, 1000):
            assert len(generate(n, dist, 4, 0)) == n


def test_reproducible():
    for dist in ("uniform", "clustered"):
        assert generate(500, dist, 12, 0) == generate(500, dist, 12, 0)
        assert generate(500, dist, 12, 0) != generate(500, dist, 12, 1)


def test_in_bounds():
    for dist in ("uniform", "clustered"):
        for r in (4, 12):
            for x, y, rr in generate(2000, dist, r, 0):
                assert rr == r
                assert r <= x <= SPACE - r and r <= y <= SPACE - r


def test_same_centers_across_radii():
    for dist in ("uniform", "clustered"):
        a = generate(1000, dist, 4, 0)
        b = generate(1000, dist, 12, 0)
        assert [(x, y) for x, y, _ in a] == [(x, y) for x, y, _ in b]


def test_csv_roundtrip():
    circles = generate(100, "clustered", 12, 0)
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "c.csv")
        save_csv(circles, path)
        loaded = load_csv(path)
    assert len(loaded) == len(circles)
    for (x1, y1, r1), (x2, y2, r2) in zip(circles, loaded):
        assert abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6 and r1 == r2


def main():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        t()
        print("통과:", t.__name__)
    print(f"전체 {len(tests)}개 테스트 통과")


if __name__ == "__main__":
    main()
