"""원형 물체 데이터 생성기.

세 알고리즘이 완전히 같은 입력을 쓰도록, (분포, N, 반지름, 시드)가 같으면
항상 같은 원 목록을 만든다. 외부 라이브러리 없이 표준 random 모듈만 사용한다.

원 하나는 (x, y, r) 튜플이며, 원 전체가 공간 [0, SPACE] x [0, SPACE] 안에 들어간다.
"""

import csv
import random

SPACE = 1000.0          # 공간 크기 1000 x 1000
N_CLUSTERS = 4          # 군집 분포의 군집 개수
CLUSTER_SIGMA = 40.0    # 군집 하나의 퍼짐 정도(정규분포 표준편차)
MARGIN = 12.0           # 실험의 최대 반지름 — 반지름이 달라도 중심 좌표가 같도록 공통 여백으로 사용


def _uniform(rng, n, r):
    """공간 전체에 무작위 균등 배치."""
    lo, hi = MARGIN, SPACE - MARGIN
    return [(rng.uniform(lo, hi), rng.uniform(lo, hi), r) for _ in range(n)]


def _clustered(rng, n, r):
    """N_CLUSTERS개의 중심 주변에 정규분포로 몰아서 배치.

    공간 밖으로 나간 점은 버리고 다시 뽑는다(경계에 원이 쌓이는 것을 막기 위해 clip 대신 재추출).
    """
    lo, hi = MARGIN, SPACE - MARGIN
    margin = 3 * CLUSTER_SIGMA
    centers = [(rng.uniform(margin, SPACE - margin), rng.uniform(margin, SPACE - margin))
               for _ in range(N_CLUSTERS)]
    circles = []
    while len(circles) < n:
        cx, cy = centers[len(circles) % N_CLUSTERS]   # 군집마다 같은 개수
        x = rng.gauss(cx, CLUSTER_SIGMA)
        y = rng.gauss(cy, CLUSTER_SIGMA)
        if lo <= x <= hi and lo <= y <= hi:
            circles.append((x, y, r))
    return circles


def generate(n, dist="uniform", r=4.0, seed=0):
    """원 n개를 생성해 [(x, y, r), ...] 로 반환한다.

    dist: "uniform"(균등) 또는 "clustered"(군집)
    r:    반지름 (실험에서는 4 또는 12)
    seed: 난수 시드 — 같은 값이면 같은 데이터
    """
    if r > MARGIN:
        raise ValueError(f"반지름은 {MARGIN} 이하여야 함")
    # 시드에 반지름을 넣지 않는다 → r=4와 r=12는 중심 좌표가 완전히 같고 반지름만 다르다(통제 변수).
    rng = random.Random(f"{dist}-{n}-{seed}")
    if dist == "uniform":
        return _uniform(rng, n, float(r))
    if dist == "clustered":
        return _clustered(rng, n, float(r))
    raise ValueError(f"알 수 없는 분포: {dist}")


def save_csv(circles, path):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["x", "y", "r"])
        for x, y, r in circles:
            w.writerow([f"{x:.6f}", f"{y:.6f}", f"{r:g}"])


def load_csv(path):
    with open(path, newline="") as f:
        reader = csv.DictReader(f)
        return [(float(row["x"]), float(row["y"]), float(row["r"])) for row in reader]
