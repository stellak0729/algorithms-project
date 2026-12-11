"""충돌 판정식과 Brute Force 테스트.

실행:  python run.py test
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.brute_force import brute_force  # noqa: E402
from src.collision import collide  # noqa: E402
from src.datagen import generate  # noqa: E402


def test_collide_basic():
    assert collide((0, 0, 5), (8, 0, 5))          # 겹침
    assert collide((0, 0, 5), (10, 0, 5))         # 정확히 접함 → 충돌
    assert not collide((0, 0, 5), (10.001, 0, 5))  # 살짝 떨어짐
    assert collide((0, 0, 5), (6, 8, 5))          # 대각선으로 접함 (거리 10)
    assert not collide((0, 0, 4), (6, 8, 5))      # 거리 10 > 반지름 합 9
    assert collide((3, 3, 2), (3, 3, 2))          # 완전히 같은 위치


def test_collide_symmetric():
    a, b = (1.5, 2.0, 3.0), (4.0, 5.5, 1.0)
    assert collide(a, b) == collide(b, a)


def test_brute_force_small():
    circles = [
        (0, 0, 5),     # 0
        (8, 0, 5),     # 1 — 0과 충돌
        (100, 100, 5),  # 2 — 혼자
        (16, 0, 5),    # 3 — 1과 충돌, 0과는 거리 16 > 10
        (108, 100, 5),  # 4 — 2와 충돌
    ]
    pairs, stats = brute_force(circles)
    assert pairs == {(0, 1), (1, 3), (2, 4)}
    assert stats["checks"] == 5 * 4 // 2


def test_brute_force_edge_sizes():
    assert brute_force([])[0] == set()
    assert brute_force([(1, 1, 1)])[0] == set()
    assert brute_force([(1, 1, 1)])[1]["checks"] == 0


def test_brute_force_counts_and_order():
    for n in (10, 100, 300):
        circles = generate(n, "clustered", 12, 0)
        pairs, stats = brute_force(circles)
        assert stats["checks"] == n * (n - 1) // 2
        assert stats["candidates"] == stats["checks"]
        assert all(0 <= i < j < n for i, j in pairs)


def main():
    tests = [v for k, v in globals().items() if k.startswith("test_")]
    for t in tests:
        t()
        print("통과:", t.__name__)
    print(f"전체 {len(tests)}개 테스트 통과")


if __name__ == "__main__":
    main()
