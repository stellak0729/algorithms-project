"""프로젝트 실행 진입점 (샘플 저장소의 make 명령에 해당).

    python run.py data      # data/ 에 입력 CSV 20개 생성
    python run.py preview   # report/data_preview.png 생성
    python run.py test      # tests/ 의 모든 테스트 실행 (실패 시 종료 코드 1)
"""

import glob
import os
import runpy
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)


def cmd_data():
    from scripts.generate_data import main
    main()


def cmd_preview():
    from scripts.preview_data import main
    main()


def cmd_test():
    files = sorted(glob.glob(os.path.join(ROOT, "tests", "test_*.py")))
    for path in files:
        print(f"== {os.path.relpath(path, ROOT)}")
        mod = runpy.run_path(path)
        mod["main"]()


COMMANDS = {"data": cmd_data, "preview": cmd_preview, "test": cmd_test}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in COMMANDS:
        print(__doc__)
        sys.exit(2)
    try:
        COMMANDS[sys.argv[1]]()
    except AssertionError:
        import traceback
        traceback.print_exc()
        print("테스트 실패")
        sys.exit(1)


if __name__ == "__main__":
    main()
