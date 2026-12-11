"""Uniform Grid 테스트 — 결과가 Brute Force와 완전히 같은지 확인한다.

실행:  python run.py test
"""

import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.brute_force import brute_force  # noqa: E402
from src.datagen import generate  # noqa: E402
from src.uniform_grid import uniform_grid  # noqa: E402

CELLS = (20, 40, 80)


def test_small_known():
    circles = [(0, 0, 5), (8, 0, 5), (100, 100, 5), (16, 0, 5), (108, 100, 5)]
    for cell in CELLS:
        assert uniform_grid(circles, cell)[0] == {(0, 1), (1, 3), (2, 4)}


def test_edge_sizes():
    for cell in CELLS:
        assert uniform_grid([], cell)[0] == set()
        assert uniform_grid([(5, 5, 3)], cell)[0] == set()


def test_cell_boundary():
    # 두 원이 셀 경계(x=40)를 사이에 두고 정확히 접함 → 서로 다른 셀이어도 찾아야 함
    circles = [(35, 10, 5), (45, 10, 5)]
    for cell in (10, 20, 40):
        assert uniform_grid(circles, cell)[0] == {(0, 1)}


def test_no_duplicate_checks():
    # 셀이 원보다 작으면 원이 여러 셀에 걸치지만 정밀 검사는 쌍마다 한 번만
    circles = [(50, 50, 12), (60, 50, 12)]
    pairs, stats = uniform_grid(circles, 5)
    assert pairs == {(0, 1)}
    assert stats["checks"] == 1
    assert stats["candidates"] > 1


def test_matches_brute_force_generated():
    for dist in ("uniform", "clustered"):
        for n in (100, 500, 1000):
            for r in (4, 12):
                circles = generate(n, dist, r, 0)
                expected = brute_force(circles)[0]
                for cell in CELLS:
                    got, stats = uniform_grid(circles, cell)
                    assert got == expected, (dist, n, r, cell)
                    assert stats["checks"] <= stats["candidates"]
                    assert stats["checks"] <= n * (n - 1) // 2


def test_matches_brute_force_random():
    rng = random.Random(42)
    for _ in range(30):
        n = rng.randint(2, 80)
        circles = [(rng.uniform(0, 200), rng.uniform(0, 200), rng.uniform(1, 30))
                   for _ in range(n)]
        expected = brute_force(circles)[0]
        for cell in (7, 20, 55, 300):
            assert uniform_grid(circles, cell)[0] == expected


def main():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        t()
        print("통과:", t.__name__)
    print(f"전체 {len(tests)}개 테스트 통과")


if __name__ == "__main__":
    main()
