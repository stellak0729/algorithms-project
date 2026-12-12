"""Quadtree 테스트 — 결과가 Brute Force와 완전히 같은지 확인한다.

실행:  python run.py test
"""

import os
import random
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.brute_force import brute_force  # noqa: E402
from src.datagen import generate  # noqa: E402
from src.quadtree import quadtree  # noqa: E402

CAPS = (8, 16)


def test_small_known():
    circles = [(0, 0, 5), (8, 0, 5), (100, 100, 5), (16, 0, 5), (108, 100, 5)]
    for cap in (1, 2, 8):
        assert quadtree(circles, cap)[0] == {(0, 1), (1, 3), (2, 4)}


def test_edge_sizes():
    assert quadtree([])[0] == set()
    assert quadtree([(5, 5, 3)])[0] == set()


def test_touching_on_split_line():
    # 루트 영역을 [0, 100]으로 고정(모서리 원 2개) → 첫 분할선은 x=50, y=50.
    # 원 A(오른쪽 끝 x=50)와 원 B(왼쪽 끝 x=50)는 분할선 x=50 위에서 정확히 접함(충돌).
    # 분할선에 '닿기만' 해도 부모에 남기지 않으면 A와 B가 서로 다른 형제 노드로 갈라져 충돌을 놓친다.
    circles = [(1, 1, 1), (99, 99, 1), (45, 25, 5), (55, 25, 5)]
    for cap in (1, 2):
        pairs, stats = quadtree(circles, cap)
        assert (2, 3) in pairs, "분할선 위에서 접한 원 쌍을 놓침"
        assert pairs == brute_force(circles)[0]
    # 루트가 실제로 분할되어 분할선이 x=50에 생겼는지 확인
    assert quadtree(circles, 1)[1]["nodes"] > 1


def test_same_position_hits_max_depth():
    # 같은 자리의 원은 아무리 나눠도 분리되지 않음 → 최대 깊이에서 분할 멈춤
    circles = [(50, 50, 1)] * 20 + [(0, 0, 1), (100, 100, 1)]
    pairs, stats = quadtree(circles, capacity=2, max_depth=8)
    assert pairs == brute_force(circles)[0]
    assert stats["depth"] <= 8


def test_no_split_equals_all_pairs():
    circles = generate(200, "uniform", 4, 0)
    _, stats = quadtree(circles, capacity=10_000)
    assert stats["checks"] == 200 * 199 // 2
    assert stats["nodes"] == 1


def test_each_pair_checked_once():
    circles = generate(1000, "clustered", 12, 0)
    for cap in CAPS:
        _, stats = quadtree(circles, cap)
        assert stats["checks"] == stats["candidates"]
        assert stats["checks"] <= 1000 * 999 // 2


def test_matches_brute_force_generated():
    for dist in ("uniform", "clustered"):
        for n in (100, 500, 1000):
            for r in (4, 12):
                circles = generate(n, dist, r, 0)
                expected = brute_force(circles)[0]
                for cap in CAPS:
                    assert quadtree(circles, cap, 8)[0] == expected, (dist, n, r, cap)


def test_matches_brute_force_random():
    rng = random.Random(7)
    for _ in range(30):
        n = rng.randint(2, 80)
        circles = [(rng.uniform(0, 200), rng.uniform(0, 200), rng.uniform(1, 30))
                   for _ in range(n)]
        expected = brute_force(circles)[0]
        for cap in (1, 3, 8, 16):
            for depth in (1, 4, 8):
                assert quadtree(circles, cap, depth)[0] == expected


def main():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        t()
        print("통과:", t.__name__)
    print(f"전체 {len(tests)}개 테스트 통과")


if __name__ == "__main__":
    main()
