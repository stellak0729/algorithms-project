# 작업 안내 (AI 에이전트·협업 도구용)

이 저장소는 2차원 원 충돌 감지 알고리즘 3종(Brute Force, Uniform Grid, Quadtree)을 비교하는 Python 프로젝트다.
자세한 내용은 README.md를 따른다.

- Python 3 **표준 라이브러리만** 사용한다. 외부 패키지를 추가하지 않는다.
- 세 방법은 반드시 `src/collision.py`의 `collide()`로 최종 판정한다 (공정한 비교 조건).
- 모든 방법은 `(pairs, stats)`를 반환한다. `pairs`는 `{(i, j)}` (i < j), `stats`에는 최소 `candidates`, `checks`.
- 코드를 바꾸면 `python3 run.py test`가 통과해야 한다. 테스트는 `assert`만 쓴다.
- `data/`의 입력과 `report/results.csv`는 제출된 측정 결과이므로 임의로 다시 생성해 덮어쓰지 않는다.
- 작업 폴더는 컨테이너 기준 `/work`이다.
