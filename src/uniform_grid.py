"""Method 02 — Uniform Grid: 공간을 같은 크기의 정사각형 셀로 나눈다.

1. 각 원의 경계 상자(x±r, y±r)가 걸치는 모든 셀에 원의 인덱스를 등록한다.
2. 같은 셀에 등록된 원끼리만 후보 쌍으로 본다.
3. 원 하나가 여러 셀에 걸치면 같은 쌍이 여러 셀에서 후보가 되므로,
   이미 검사한 쌍은 집합(seen)으로 걸러 정밀 검사를 한 번만 한다.

기대 복잡도: 균등 분포에서 셀당 원 수가 상수라면 O(N + K)   (K = 후보 쌍 수)
최악 복잡도: 모든 원이 한 셀에 몰리면 O(N^2) — Brute Force와 같아진다.
추가 메모리: 셀 등록 항목 수(entries) + 검사한 쌍 집합(seen)
"""

from src.collision import Stats, collide


def _cell_range(lo, hi, cell):
    """좌표 범위에 해당하는 셀 번호를 반환한다."""
    return range(int(lo // cell), int(hi // cell) + 1)


def uniform_grid(circles, cell=40.0):
    """Uniform Grid를 이용해 충돌하는 원 쌍을 찾는다.

    circles: [(x, y, r), ...]
    cell:    셀 한 변의 길이 (실험에서는 20 / 40 / 80)
    반환:    (pairs, stats)
             stats = {"candidates", "checks", "cells", "entries"}
               cells   — 원이 하나라도 등록된 셀 수
               entries — (셀, 원) 등록 항목 총수. 원당 평균 걸치는 셀 수 = entries / N
    """
    if cell <= 0:
        raise ValueError("셀 크기는 양수여야 함")

    # 1) 셀 등록
    grid = {}
    entries = 0

    for i, (x, y, r) in enumerate(circles):
        for cx in _cell_range(x - r, x + r, cell):
            for cy in _cell_range(y - r, y + r, cell):
                if (cx, cy) not in grid:
                    grid[(cx, cy)] = []

                grid[(cx, cy)].append(i)
                entries += 1

    # 2) 셀 안 후보 쌍 검사
    stats = Stats()
    pairs = set()
    seen = set()
    for members in grid.values():
        m = len(members)
        for p in range(m - 1):
            i = members[p]
            for q in range(p + 1, m):
                j = members[q]
                stats.candidates += 1
                key = (i, j) if i < j else (j, i)
                if key in seen:          # 다른 셀에서 이미 검사한 쌍
                    continue
                seen.add(key)
                stats.checks += 1
                if collide(circles[i], circles[j]):
                    pairs.add(key)

    result = stats.as_dict()
    result["cells"] = len(grid)
    result["entries"] = entries
    return pairs, result
