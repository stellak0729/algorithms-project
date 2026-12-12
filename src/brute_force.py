"""Method 01 — Brute Force: 모든 원 쌍을 검사한다.

가장 단순하고 확실한 방법이라 나머지 두 방법의 정답 기준으로 쓴다.
시간 복잡도: 정확히 N(N-1)/2 번 검사 → O(N^2)
추가 메모리: 결과 쌍 목록 외에는 없음 → O(1)
"""

from src.collision import Stats, collide


def brute_force(circles):
    """충돌하는 모든 원 쌍을 찾는다.

    circles: [(x, y, r), ...]
    반환:    (pairs, stats)
             pairs = {(i, j), ...}  (i < j, 원의 인덱스)
             stats = {"candidates": ..., "checks": ...}  — Brute Force는 둘 다 N(N-1)/2
    """
    pairs = set()
    stats = Stats()
    n = len(circles)

    for i in range(n):
        for j in range(i + 1, n):
            stats.candidates += 1
            stats.checks += 1

            if collide(circles[i], circles[j]):
                pairs.add((i, j))

    return pairs, stats.as_dict()