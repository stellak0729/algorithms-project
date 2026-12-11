"""세 알고리즘이 공통으로 쓰는 충돌 판정과 연산 카운터.

공정한 비교를 위해 최종 판정식은 모든 방법이 이 함수 하나만 쓴다.
원 두 개가 겹치거나 접하면(거리 <= 반지름 합) 충돌로 본다.
제곱근 없이 제곱 거리로 비교한다:  (xi-xj)^2 + (yi-yj)^2 <= (ri+rj)^2
"""


def collide(a, b):
    """원 a, b (각각 (x, y, r))가 충돌하면 True."""
    dx = a[0] - b[0]
    dy = a[1] - b[1]
    rs = a[2] + b[2]
    return dx * dx + dy * dy <= rs * rs


class Stats:
    """알고리즘별 연산량 기록.

    candidates: 자료구조가 '충돌 가능성이 있다'고 골라낸 후보 쌍 수
                (Brute Force는 모든 쌍이 후보)
    checks:     collide()를 실제로 호출한 정밀 검사 횟수
                (중복 제거 덕분에 candidates보다 적을 수 있음)
    """

    def __init__(self):
        self.candidates = 0
        self.checks = 0

    def as_dict(self):
        return {"candidates": self.candidates, "checks": self.checks}
