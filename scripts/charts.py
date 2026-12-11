"""측정 결과 차트(SVG)와 기울기 표 생성 — 표준 라이브러리만 사용.

실행:  python run.py charts
입력:  report/results.csv  (python run.py bench 결과)
출력:  report/fig_time.svg      실행 시간 vs N   (로그-로그, 분포 x 반지름 2x2)
       report/fig_checks.svg    정밀 검사 횟수 vs N (+ N², N 기준선)
       report/fig_memory.svg    최대 추가 메모리 vs N
       report/slopes.csv        로그-로그 기울기(N=500~5000) — 이론 복잡도와 비교용
       report/summary.md        최대 N에서의 방법별 시간·속도 향상·검사 횟수·메모리 표

로그-로그 그래프에서 y ∝ N^k 이면 직선의 기울기가 k 이다.
Brute Force는 k≈2(O(N²)), 공간 분할이 잘 동작하면 k≈1(O(N))에 가까워야 한다.
"""

import csv
import math
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPORT = os.path.join(ROOT, "report")

# 시리즈 정의: (method, param) → 범례 이름, 색(고정 순서), 표식 모양
SERIES = [
    (("brute_force", "-"), "Brute Force", "#257de0", "circle"),
    (("uniform_grid", "cell=20"), "Grid cell=20", "#f47230", "square"),
    (("uniform_grid", "cell=40"), "Grid cell=40", "#00b894", "square"),
    (("uniform_grid", "cell=80"), "Grid cell=80", "#f2a600", "square"),
    (("quadtree", "cap=8,depth=8"), "Quadtree cap=8", "#ee7fac", "diamond"),
    (("quadtree", "cap=16,depth=8"), "Quadtree cap=16", "#008a17", "diamond"),
]
PANELS = [("uniform", 4), ("uniform", 12), ("clustered", 4), ("clustered", 12)]

TEXT = "#191919"
TEXT2 = "#666666"
GRID = "#e6e6e6"
SURFACE = "#ffffff"
FONT = "font-family:Helvetica,Arial,'Noto Sans KR',sans-serif"


def load(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["n"] = int(r["n"])
        r["r"] = int(r["r"])
        for k in ("time_ms_median", "peak_kb"):
            r[k] = float(r[k])
        for k in ("candidates", "checks", "pairs"):
            r[k] = int(r[k])
    return rows


def series_points(rows, dist, r, key, metric):
    pts = [(row["n"], row[metric]) for row in rows
           if row["dist"] == dist and row["r"] == r
           and (row["method"], row["param"]) == key]
    return sorted(p for p in pts if p[1] > 0)


def _fmt(v):
    if v >= 1e6:
        return f"{v / 1e6:g}M"
    if v >= 1e3:
        return f"{v / 1e3:g}k"
    return f"{v:g}"


def _marker(shape, x, y, color):
    ring = f'stroke="{SURFACE}" stroke-width="2"'
    if shape == "square":
        return f'<rect x="{x - 4:.1f}" y="{y - 4:.1f}" width="8" height="8" fill="{color}" {ring}/>'
    if shape == "diamond":
        return (f'<path d="M{x:.1f},{y - 5:.1f} L{x + 5:.1f},{y:.1f} L{x:.1f},{y + 5:.1f} '
                f'L{x - 5:.1f},{y:.1f} Z" fill="{color}" {ring}/>')
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{color}" {ring}/>'


def panel(ox, oy, w, h, title, data, ylabel, xs, refs=()):
    """로그-로그 패널 하나. data = [(name, color, shape, [(x, y), ...]), ...]"""
    left, right, top, bottom = 64, 40, 30, 40
    pw, ph = w - left - right, h - top - bottom
    ys = [y for *_, pts in data for _, y in pts]
    ylo = 10 ** math.floor(math.log10(min(ys)))
    yhi = 10 ** math.ceil(math.log10(max(ys)))
    if yhi / ylo < 100:
        yhi = ylo * 100
    xlo, xhi = min(xs) / 1.25, max(xs) * 1.25

    def X(v):
        return ox + left + (math.log10(v) - math.log10(xlo)) / (math.log10(xhi) - math.log10(xlo)) * pw

    def Y(v):
        return oy + top + ph - (math.log10(v) - math.log10(ylo)) / (math.log10(yhi) - math.log10(ylo)) * ph

    s = [f'<text x="{ox + left}" y="{oy + 18}" font-size="14" font-weight="600" fill="{TEXT}">{title}</text>']
    k = ylo
    while k <= yhi * 1.0001:                      # 가로 격자 + y 눈금 (10의 거듭제곱)
        y = Y(k)
        s.append(f'<line x1="{ox + left}" y1="{y:.1f}" x2="{ox + left + pw}" y2="{y:.1f}" '
                 f'stroke="{GRID}" stroke-width="1"/>')
        s.append(f'<text x="{ox + left - 8}" y="{y + 4:.1f}" font-size="11" fill="{TEXT2}" '
                 f'text-anchor="end">{_fmt(k)}</text>')
        k *= 10
    for xv in xs:                                 # x 눈금 (실험한 N 값)
        x = X(xv)
        s.append(f'<line x1="{x:.1f}" y1="{oy + top + ph}" x2="{x:.1f}" y2="{oy + top + ph + 4}" '
                 f'stroke="{TEXT2}" stroke-width="1"/>')
        s.append(f'<text x="{x:.1f}" y="{oy + top + ph + 17}" font-size="11" fill="{TEXT2}" '
                 f'text-anchor="middle">{_fmt(xv)}</text>')
    s.append(f'<line x1="{ox + left}" y1="{oy + top + ph}" x2="{ox + left + pw}" y2="{oy + top + ph}" '
             f'stroke="{TEXT2}" stroke-width="1"/>')
    s.append(f'<text x="{ox + left + pw / 2}" y="{oy + h - 4}" font-size="11" fill="{TEXT2}" '
             f'text-anchor="middle">N (number of circles, log scale)</text>')
    s.append(f'<text transform="translate({ox + 14},{oy + top + ph / 2}) rotate(-90)" font-size="11" '
             f'fill="{TEXT2}" text-anchor="middle">{ylabel}</text>')

    for label, fn in refs:                        # 이론 기준선 (점선)
        x1, x2 = xs[0], xs[-1]
        y1, y2 = fn(x1), fn(x2)
        s.append(f'<line x1="{X(x1):.1f}" y1="{Y(y1):.1f}" x2="{X(x2):.1f}" y2="{Y(y2):.1f}" '
                 f'stroke="{TEXT2}" stroke-width="1.5" stroke-dasharray="6 4"/>')
        s.append(f'<text x="{X(x2) + 9:.1f}" y="{Y(y2) + 4:.1f}" font-size="11" fill="{TEXT2}">{label}</text>')

    for _, color, shape, pts in data:             # 데이터 선 + 표식
        path = " ".join(f"{'M' if i == 0 else 'L'}{X(x):.1f},{Y(y):.1f}" for i, (x, y) in enumerate(pts))
        s.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2" '
                 f'stroke-linejoin="round" stroke-linecap="round"/>')
        for x, y in pts:
            s.append(_marker(shape, X(x), Y(y), color))
    return s


def legend(ox, oy, width):
    s = []
    col_w = width / 3
    for i, (_, name, color, shape) in enumerate(SERIES):
        x = ox + (i % 3) * col_w
        y = oy + (i // 3) * 22
        s.append(f'<line x1="{x}" y1="{y}" x2="{x + 22}" y2="{y}" stroke="{color}" stroke-width="2"/>')
        s.append(_marker(shape, x + 11, y, color))
        s.append(f'<text x="{x + 30}" y="{y + 4}" font-size="12" fill="{TEXT}">{name}</text>')
    return s


def figure(rows, metric, title, ylabel, out, refs_for=None, verbose=True):
    W, PW, PH = 960, 470, 300
    H = 60 + 2 * PH + 70
    xs = sorted({r["n"] for r in rows})
    body = [f'<rect width="{W}" height="{H}" fill="{SURFACE}"/>',
            f'<text x="10" y="26" font-size="17" font-weight="700" fill="{TEXT}">{title}</text>']
    for idx, (dist, r) in enumerate(PANELS):
        data = [(name, color, shape, series_points(rows, dist, r, key, metric))
                for key, name, color, shape in SERIES]
        data = [d for d in data if d[3]]
        refs = refs_for(rows, dist, r) if refs_for else ()
        ox = 10 + (idx % 2) * (PW + 10)
        oy = 40 + (idx // 2) * PH
        body += panel(ox, oy, PW, PH, f"{dist}, r={r}", data, ylabel, xs, refs)
    body += legend(80, 40 + 2 * PH + 24, W - 120)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
           f'viewBox="0 0 {W} {H}" style="{FONT}">\n' + "\n".join(body) + "\n</svg>\n")
    with open(out, "w", encoding="utf-8") as f:
        f.write(svg)
    if verbose:
        print("저장:", os.path.relpath(out, ROOT))


def _checks_refs(rows, dist, r):
    # 기준선: Brute Force 실측과 같은 N(N-1)/2, 그리고 N=100의 최소 검사 수에서 시작하는 ∝N 직선
    n0 = min(x["n"] for x in rows)
    base = min(x["checks"] for x in rows if x["dist"] == dist and x["r"] == r and x["n"] == n0)
    return [("∝N²", lambda n: n * (n - 1) / 2),
            ("∝N", lambda n: max(base, 1) * n / n0)]


def slope(pts):
    """최소제곱 로그-로그 기울기."""
    lx = [math.log(x) for x, _ in pts]
    ly = [math.log(y) for _, y in pts]
    mx, my = sum(lx) / len(lx), sum(ly) / len(ly)
    den = sum((a - mx) ** 2 for a in lx)
    return sum((a - mx) * (b - my) for a, b in zip(lx, ly)) / den if den else float("nan")


def slopes(rows, out, nmin=500, verbose=True):
    result = []
    for dist, r in PANELS:
        for key, name, *_ in SERIES:
            row = {"dist": dist, "r": r, "series": name}
            for metric in ("time_ms_median", "checks", "peak_kb"):
                pts = [p for p in series_points(rows, dist, r, key, metric) if p[0] >= nmin]
                row[f"slope_{metric}"] = round(slope(pts), 2) if len(pts) >= 2 else ""
            result.append(row)
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(result[0]))
        w.writeheader()
        w.writerows(result)
    if not verbose:
        return result
    print("저장:", os.path.relpath(out, ROOT))
    print(f"\n로그-로그 기울기 (N={nmin}~최대, 이론: Brute Force=2, 공간 분할 이상적=1)")
    print(f"{'조건':16s} {'방법':16s} {'시간':>6s} {'검사':>6s} {'메모리':>6s}")
    for row in result:
        print(f"{row['dist'] + ' r=' + str(row['r']):16s} {row['series']:16s} "
              f"{row['slope_time_ms_median']:>6} {row['slope_checks']:>6} {row['slope_peak_kb']:>6}")
    return result


def summary(rows, out, verbose=True):
    """최대 N에서 조건별 비교 표(Markdown). README와 보고서에 그대로 붙일 수 있다."""
    nmax = max(r["n"] for r in rows)
    lines = [f"# 결과 요약 (N = {nmax:,})", "",
             "`python run.py charts`가 report/results.csv에서 자동 생성한 표입니다. "
             "시간은 반복 측정의 중앙값, 속도 향상은 같은 조건 Brute Force 대비 배수입니다.", ""]
    for dist, r in PANELS:
        sel = {(x["method"], x["param"]): x for x in rows
               if x["dist"] == dist and x["r"] == r and x["n"] == nmax}
        bf = sel.get(("brute_force", "-"))
        if not bf:
            continue
        lines += [f"## {dist}, r={r}  (충돌 쌍 {bf['pairs']:,}개)", "",
                  "| 방법 | 시간 (ms) | 속도 향상 | 정밀 검사 횟수 | 최대 메모리 (KB) | 정확도 |",
                  "|---|---:|---:|---:|---:|:---:|"]
        for key, name, *_ in SERIES:
            x = sel.get(key)
            if not x:
                continue
            speed = bf["time_ms_median"] / x["time_ms_median"] if x["time_ms_median"] else float("inf")
            ok = "일치" if str(x["correct"]) == "True" else "불일치"
            lines.append(f"| {name} | {x['time_ms_median']:,.1f} | {speed:,.1f}x | "
                         f"{x['checks']:,} | {x['peak_kb']:,.0f} | {ok} |")
        lines.append("")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    if verbose:
        print("저장:", os.path.relpath(out, ROOT))
    return lines


def main():
    src = os.path.join(REPORT, "results.csv")
    if not os.path.exists(src):
        print("report/results.csv 가 없습니다. 먼저 python run.py bench 를 실행하세요.")
        sys.exit(1)
    rows = load(src)
    figure(rows, "time_ms_median", "Running time vs N (median of repeats, log-log)",
           "time (ms)", os.path.join(REPORT, "fig_time.svg"))
    figure(rows, "checks", "Exact collision checks vs N (log-log)",
           "collide() calls", os.path.join(REPORT, "fig_checks.svg"), _checks_refs)
    figure(rows, "peak_kb", "Peak extra memory vs N (tracemalloc, log-log)",
           "peak memory (KB)", os.path.join(REPORT, "fig_memory.svg"))
    summary(rows, os.path.join(REPORT, "summary.md"))
    slopes(rows, os.path.join(REPORT, "slopes.csv"))


if __name__ == "__main__":
    main()
