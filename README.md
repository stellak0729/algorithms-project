# 2차원 충돌 감지 알고리즘 성능 비교

고급알고리즘(2026-2) 개인프로젝트 · **무엇이든 비교하기**

2차원 공간(1000 × 1000)에 놓인 원 N개 중 **서로 겹치거나 접하는 모든 쌍**을 찾는 문제를,
세 가지 기존 방법으로 **같은 입력·같은 판정식·같은 환경**에서 풀고 비교한다.

| 방법 | 아이디어 | 이론 복잡도 |
|---|---|---|
| Brute Force | 모든 쌍을 검사 (정답 기준) | O(N²) |
| Uniform Grid | 공간을 같은 크기 셀로 나누고 같은 셀 안의 원끼리만 검사 | 셀당 원 수가 일정하면 O(N + K), 최악 O(N²) |
| Quadtree | 원이 몰린 곳만 4분할, 경계에 걸친 원은 부모 노드에 보관 | 생성 O(N log N), 검색은 분포에 따라 O(N log N + K) ~ O(N²) |

비교 기준: **정확도**(Brute Force와 충돌 쌍 집합 일치), **실행 시간**, **정밀 검사 횟수**, **최대 추가 메모리**.

---

## 빠른 시작

### 준비물

- Python 3.10 이상 (개발·측정 환경은 Python 3.13)
- **외부 라이브러리 없음** — 표준 라이브러리만 사용하므로 `pip install`이 필요 없다.

### 실행 환경 선택

| 환경 | 방법 |
|---|---|
| GitHub Codespaces (권장) | 저장소에서 **Code → Codespaces → Create codespace on main**. `.devcontainer/`가 Debian + Python 3 컨테이너를 만들고, 작업 폴더는 `/work`이다. |
| 로컬 Docker | 저장소 폴더에서 `docker compose up -d` 후 `docker compose exec lab bash` |
| 로컬 Python | Python 3.10 이상이 설치된 아무 OS에서 저장소 폴더로 이동 |

### 명령 (저장소 루트에서 순서대로)

```bash
python3 run.py test          # 1. 전체 테스트 (28개, 약 5초) — 실패하면 종료 코드 1
python3 run.py data          # 2. 입력 데이터 20개를 data/ 에 다시 생성 (이미 들어 있음)
python3 run.py bench-quick   # 3. 빠른 측정 (N≤1000, 3회, 약 20초) → report/results_quick.csv
python3 run.py bench         # 4. 전체 측정 (N≤5000, 10회, 약 10~15분) → report/results.csv
python3 run.py charts        # 5. 차트·기울기·요약 표 생성 → report/*.svg, slopes.csv, summary.md
python3 run.py preview       # 6. 입력 분포 그림 → report/data_preview.svg
```

- `data/`와 `report/results.csv`는 저장소에 이미 들어 있으므로 **5번만 실행해도** 제출된 그래프를 그대로 다시 만들 수 있다.
- 4번은 Brute Force(N=5000)를 10회씩 반복하므로 오래 걸린다. 터미널을 닫아도 돌게 하려면
  `nohup python3 run.py bench > /tmp/bench.log 2>&1 &` 후 `tail -2 /tmp/bench.log`로 확인한다.
- 실행 시간은 기기마다 다르다. 제출 결과의 측정 환경은 `report/environment.txt`에 기록되어 있다.

---

## 결과

전체 수치: [`report/results.csv`](report/results.csv) (120개 조건) ·
요약 표: [`report/summary.md`](report/summary.md) ·
로그-로그 기울기: [`report/slopes.csv`](report/slopes.csv)

**120개 조건 모두 세 방법의 충돌 쌍 집합이 Brute Force와 완전히 일치한다.**

![입력 분포](report/data_preview.svg)

![실행 시간](report/fig_time.svg)

![정밀 검사 횟수](report/fig_checks.svg)

![최대 메모리](report/fig_memory.svg)

로그-로그 그래프에서 `y ∝ Nᵏ`이면 직선의 기울기가 k이다.
`slopes.csv`의 기울기를 이론 차수(Brute Force 2, 이상적인 공간 분할 1)와 비교해 해석한다.

---

## 실험 설계 (중간 발표 계획 그대로)

| 변수 | 값 |
|---|---|
| 원 개수 N | 100, 500, 1,000, 3,000, 5,000 |
| 분포 | 균등(uniform) / 군집(clustered: 군집 4개, 표준편차 40) |
| 반지름 | 4 / 12 (같은 N·분포에서 **중심 좌표는 동일**, 반지름만 다름) |
| Grid 셀 크기 | 20 / 40 / 80 |
| Quadtree | 노드 용량 8 / 16, 최대 깊이 8 |
| 시드 | 고정 (`seed=0`) — 같은 조건이면 항상 같은 데이터 |
| 반복 | 조건당 10회, 중앙값 사용 |

### 공정한 비교 규칙

- 세 방법 모두 같은 입력 CSV와 같은 최종 판정식 `src/collision.py`의 `collide()`를 쓴다:
  `(xᵢ−xⱼ)² + (yᵢ−yⱼ)² ≤ (rᵢ+rⱼ)²` (접해도 충돌).
- **시간**은 자료구조 생성 + 후보 탐색 + 충돌 판정 전체. CSV 읽기는 제외.
  각 반복 전에 `gc.collect()`, 측정 중에는 GC를 꺼서 잡음을 줄인다.
- **메모리**는 시간과 별도로 1회 더 실행해 `tracemalloc`의 최대 할당량을 기록한다(측정 오버헤드가 시간에 섞이지 않도록).
- **정확도**는 매 조건마다 Brute Force의 결과 집합과 비교한다. 하나라도 다르면 `bench`가 실패한다.

### 기록하는 연산량

| 항목 | 의미 |
|---|---|
| `candidates` | 자료구조가 후보로 내놓은 쌍의 수 (Grid는 여러 셀에 걸친 원 때문에 중복 포함) |
| `checks` | `collide()`를 실제로 호출한 정밀 검사 횟수 |
| `cells`, `entries` | Grid: 사용된 셀 수, (셀, 원) 등록 항목 수 |
| `nodes`, `depth`, `parent_held` | Quadtree: 노드 수, 실제 최대 깊이, 경계에 걸쳐 내부 노드에 남은 원 수 |

---

## 저장소 구조
cd /work && git pull -q
cat > README.md <<'PYEOF'
# 2차원 충돌 감지 알고리즘 성능 비교

고급알고리즘(2026-2) 개인프로젝트 · **무엇이든 비교하기**

2차원 공간(1000 × 1000)에 놓인 원 N개 중 **서로 겹치거나 접하는 모든 쌍**을 찾는 문제를,
세 가지 기존 방법으로 **같은 입력·같은 판정식·같은 환경**에서 풀고 비교한다.

| 방법 | 아이디어 | 이론 복잡도 |
|---|---|---|
| Brute Force | 모든 쌍을 검사 (정답 기준) | O(N²) |
| Uniform Grid | 공간을 같은 크기 셀로 나누고 같은 셀 안의 원끼리만 검사 | 셀당 원 수가 일정하면 O(N + K), 최악 O(N²) |
| Quadtree | 원이 몰린 곳만 4분할, 경계에 걸친 원은 부모 노드에 보관 | 생성 O(N log N), 검색은 분포에 따라 O(N log N + K) ~ O(N²) |

비교 기준: **정확도**(Brute Force와 충돌 쌍 집합 일치), **실행 시간**, **정밀 검사 횟수**, **최대 추가 메모리**.

---

## 빠른 시작

### 준비물

- Python 3.10 이상 (개발·측정 환경은 Python 3.13)
- **외부 라이브러리 없음** — 표준 라이브러리만 사용하므로 `pip install`이 필요 없다.

### 실행 환경 선택

| 환경 | 방법 |
|---|---|
| GitHub Codespaces (권장) | 저장소에서 **Code → Codespaces → Create codespace on main**. `.devcontainer/`가 Debian + Python 3 컨테이너를 만들고, 작업 폴더는 `/work`이다. |
| 로컬 Docker | 저장소 폴더에서 `docker compose up -d` 후 `docker compose exec lab bash` |
| 로컬 Python | Python 3.10 이상이 설치된 아무 OS에서 저장소 폴더로 이동 |

### 명령 (저장소 루트에서 순서대로)

```bash
python3 run.py test          # 1. 전체 테스트 (28개, 약 5초) — 실패하면 종료 코드 1
python3 run.py data          # 2. 입력 데이터 20개를 data/ 에 다시 생성 (이미 들어 있음)
python3 run.py bench-quick   # 3. 빠른 측정 (N≤1000, 3회, 약 20초) → report/results_quick.csv
python3 run.py bench         # 4. 전체 측정 (N≤5000, 10회, 약 10~15분) → report/results.csv
python3 run.py charts        # 5. 차트·기울기·요약 표 생성 → report/*.svg, slopes.csv, summary.md
python3 run.py preview       # 6. 입력 분포 그림 → report/data_preview.svg
```

- `data/`와 `report/results.csv`는 저장소에 이미 들어 있으므로 **5번만 실행해도** 제출된 그래프를 그대로 다시 만들 수 있다.
- 4번은 Brute Force(N=5000)를 10회씩 반복하므로 오래 걸린다. 터미널을 닫아도 돌게 하려면
  `nohup python3 run.py bench > /tmp/bench.log 2>&1 &` 후 `tail -2 /tmp/bench.log`로 확인한다.
- 실행 시간은 기기마다 다르다. 제출 결과의 측정 환경은 `report/environment.txt`에 기록되어 있다.

---

## 결과

전체 수치: [`report/results.csv`](report/results.csv) (120개 조건) ·
요약 표: [`report/summary.md`](report/summary.md) ·
로그-로그 기울기: [`report/slopes.csv`](report/slopes.csv)

**120개 조건 모두 세 방법의 충돌 쌍 집합이 Brute Force와 완전히 일치한다.**

![입력 분포](report/data_preview.svg)

![실행 시간](report/fig_time.svg)

![정밀 검사 횟수](report/fig_checks.svg)

![최대 메모리](report/fig_memory.svg)

로그-로그 그래프에서 `y ∝ Nᵏ`이면 직선의 기울기가 k이다.
`slopes.csv`의 기울기를 이론 차수(Brute Force 2, 이상적인 공간 분할 1)와 비교해 해석한다.

---

## 실험 설계 (중간 발표 계획 그대로)

| 변수 | 값 |
|---|---|
| 원 개수 N | 100, 500, 1,000, 3,000, 5,000 |
| 분포 | 균등(uniform) / 군집(clustered: 군집 4개, 표준편차 40) |
| 반지름 | 4 / 12 (같은 N·분포에서 **중심 좌표는 동일**, 반지름만 다름) |
| Grid 셀 크기 | 20 / 40 / 80 |
| Quadtree | 노드 용량 8 / 16, 최대 깊이 8 |
| 시드 | 고정 (`seed=0`) — 같은 조건이면 항상 같은 데이터 |
| 반복 | 조건당 10회, 중앙값 사용 |

### 공정한 비교 규칙

- 세 방법 모두 같은 입력 CSV와 같은 최종 판정식 `src/collision.py`의 `collide()`를 쓴다:
  `(xᵢ−xⱼ)² + (yᵢ−yⱼ)² ≤ (rᵢ+rⱼ)²` (접해도 충돌).
- **시간**은 자료구조 생성 + 후보 탐색 + 충돌 판정 전체. CSV 읽기는 제외.
  각 반복 전에 `gc.collect()`, 측정 중에는 GC를 꺼서 잡음을 줄인다.
- **메모리**는 시간과 별도로 1회 더 실행해 `tracemalloc`의 최대 할당량을 기록한다(측정 오버헤드가 시간에 섞이지 않도록).
- **정확도**는 매 조건마다 Brute Force의 결과 집합과 비교한다. 하나라도 다르면 `bench`가 실패한다.

### 기록하는 연산량

| 항목 | 의미 |
|---|---|
| `candidates` | 자료구조가 후보로 내놓은 쌍의 수 (Grid는 여러 셀에 걸친 원 때문에 중복 포함) |
| `checks` | `collide()`를 실제로 호출한 정밀 검사 횟수 |
| `cells`, `entries` | Grid: 사용된 셀 수, (셀, 원) 등록 항목 수 |
| `nodes`, `depth`, `parent_held` | Quadtree: 노드 수, 실제 최대 깊이, 경계에 걸쳐 내부 노드에 남은 원 수 |

---

## 저장소 구조

---

## 직접 작성한 코드와 라이브러리

- **세 알고리즘, 데이터 생성, 측정, 차트(SVG 직접 작성), 테스트는 모두 이 저장소에서 직접 작성했다.**
  외부 코드를 복사하지 않았다.
- 사용한 것은 Python 표준 라이브러리뿐이다:
  `random`(데이터), `csv`, `math`, `statistics`(중앙값), `time.perf_counter`(시간), `tracemalloc`(메모리),
  `gc`, `platform`, `tempfile`, `glob`, `runpy`.
- 실행 환경 파일(`.devcontainer/`, `Dockerfile`, `compose.yml`)은 수업 템플릿
  [lec-algorithm/hw1-sample-2026](https://github.com/lec-algorithm/hw1-sample-2026)에서 가져와 그대로 쓴다.
- AI(Claude)를 구현·설명 보조에 사용했다. 질문과 답변 기록은 최종 보고서의 AI 사용 기록에 정리했다.

## 규칙

- 함수·변수 이름은 Python 관례(snake_case)를 따른다. (수업 샘플은 C라서 camelCase)
- 테스트는 `assert`만 쓰고, 제출 전 `python3 run.py test`가 통과해야 한다.
- 데이터는 난수로 만든 좌표뿐이며 개인정보가 없다.

변경 이력은 [CHANGELOG.md](CHANGELOG.md)에 있다.
