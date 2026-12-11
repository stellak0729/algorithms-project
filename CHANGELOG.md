# 변경 이력

수업 템플릿(C 정렬 예제)에서 시작해, 2차원 충돌 감지 비교 프로젝트(Python)로 바꾼 과정이다.

## 2026-12-12

- **Step 7** README를 이 프로젝트 내용으로 새로 작성. 템플릿의 C 전용 VS Code 설정(`c_cpp_properties.json`, `tasks.json`, C 디버그 `launch.json`)을 Python용으로 교체. `AGENTS.md`/`CLAUDE.md`를 프로젝트 안내로 교체. `charts`가 `report/summary.md` 요약 표도 생성.
- **Step 6** 표준 라이브러리만으로 SVG 차트 생성(`charts`): 시간·검사 횟수·메모리 vs N(로그-로그), 기울기 표 `slopes.csv`. 분포 그림을 SVG로 변경해 외부 라이브러리 의존 제거.
- **Step 5** 측정 스크립트(`bench`): 조건당 10회 중앙값, `tracemalloc` 메모리 별도 측정, Brute Force 대비 정확도 확인. 전체 120개 조건 측정 결과 `report/results.csv` 추가(모두 일치).
- **Step 4** Quadtree 구현(노드 용량 8/16, 최대 깊이 8, 경계 원은 부모 보관)과 테스트.
- **Step 3** Uniform Grid 구현(셀 20/40/80, 중복 쌍 제거)과 테스트.
- **Step 2** 공통 충돌 판정식, Brute Force 구현과 테스트.
- **Step 1** 데이터 생성기(균등/군집, 반지름만 다른 통제 데이터), `run.py`, 테스트. 템플릿의 C 예제 코드(`src/`, `tests/`, `Makefile`) 제거.
