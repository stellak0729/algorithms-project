"""실험에 쓰는 모든 입력 데이터를 data/ 폴더에 CSV로 만든다.

실행:  python scripts/generate_data.py
조건:  분포 2(균등/군집) x N 5(100~5000) x 반지름 2(4/12) = 20개 파일
"""

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.datagen import generate, save_csv  # noqa: E402

DISTS = ["uniform", "clustered"]
NS = [100, 500, 1000, 3000, 5000]
RADII = [4, 12]
SEED = 0


def data_path(dist, n, r, seed=SEED):
    return os.path.join(ROOT, "data", f"{dist}_n{n}_r{r}_s{seed}.csv")


def main():
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    for dist in DISTS:
        for n in NS:
            for r in RADII:
                path = data_path(dist, n, r)
                save_csv(generate(n, dist, r, SEED), path)
                print("생성:", os.path.relpath(path, ROOT))


if __name__ == "__main__":
    main()
