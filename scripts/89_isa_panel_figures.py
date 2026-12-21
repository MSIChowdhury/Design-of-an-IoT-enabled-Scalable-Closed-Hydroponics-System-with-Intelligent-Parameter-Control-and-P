"""Write the analytical TikZ figures of the theory manuscript from saved values.

Reads only results/isa_panel_r6/analytical/*.csv|json (formula evaluations and
worked examples saved by script 87) and, for the retention staircase and the
clock and solver figures, results/isa_review_r7/ and r8/ (scripts 90, 95). Runs no
replay, fit or simulation and creates no measured-looking trace.
Output: Paper Files/figures/fig-*.tex.
"""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results" / "isa_panel_r6" / "analytical"
R7 = ROOT / "results" / "isa_review_r7"
R8 = ROOT / "results" / "isa_review_r8"
OUT = ROOT / "Paper Files" / "figures"


def rows(name, base=SRC):
    with open(base / name, newline="") as handle:
        return list(csv.DictReader(handle))


def flag(value):
    return value == "True"


def runs(ticks):
    """Group sorted integers into inclusive runs."""
    out = []
    for t in sorted(ticks):
        if out and t == out[-1][1] + 1:
            out[-1][1] = t
        else:
            out.append([t, t])
    return out


def strip(example, y0, label, last, dx, note=None):
    """One timing panel: desired, accepted, source-valid and request rows."""
    data = [r for r in rows("worked_timing_values.csv")
            if r["example"] == example and int(r["tick"]) <= last]
    desired = [int(r["tick"]) for r in data if flag(r["desired_request"])]
    accepted = [int(r["tick"]) for r in data if flag(r["accepted"])]
    valid = [int(r["tick"]) for r in data if flag(r["source_valid"])]
    requests = [int(r["tick"]) for r in data if flag(r["request"])]
    listed = [t for t in requests if t in desired]
    extra = [t for t in requests if t not in desired]
    assert accepted and requests, example
    names = ["Desired", "Accepted", "Source valid", "Requests"]
    s = [f"% {example}: values from worked_timing_values.csv"]
    if label:
        s.append(f"\\node[anchor=west,font=\\footnotesize\\bfseries] at (-2.6,{y0 + 0.62:.2f}) {{{label}}};")
    for i, name in enumerate(names):
        y = y0 - 0.42 * i
        s.append(f"\\node[anchor=east,font=\\scriptsize] at (-0.25,{y:.2f}) {{{name}}};")
        s.append(f"\\draw[gray!45] (0,{y:.2f})--({last * dx:.2f},{y:.2f});")
    y = y0
    for t in desired:
        s.append(f"\\node[draw,diamond,inner sep=1.3pt] at ({t * dx:.2f},{y:.2f}) {{}};")
    y = y0 - 0.42
    for t in accepted:
        s.append(f"\\node[fill,rectangle,inner sep=1.7pt] at ({t * dx:.2f},{y:.2f}) {{}};")
    y = y0 - 0.84
    for lo, hi in runs(valid):
        s.append(f"\\draw[line width=3pt,gray!70] ({lo * dx - 0.06:.2f},{y:.2f})--({hi * dx + 0.06:.2f},{y:.2f});")
    y = y0 - 1.26
    for t in listed:
        s.append(f"\\node[fill,circle,inner sep=1.5pt] at ({t * dx:.2f},{y:.2f}) {{}};")
    for t in extra:
        s.append(f"\\node[cross out,draw,thick,inner sep=2.2pt] at ({t * dx:.2f},{y:.2f}) {{}};")
        s.append(f"\\node[font=\\scriptsize,anchor=west] at ({t * dx + 0.12:.2f},{y - 0.02:.2f}) {{unlisted}};")
    for t in range(0, last + 1, 2):
        s.append(f"\\node[font=\\tiny] at ({t * dx:.2f},{y0 - 1.62:.2f}) {{{t}}};")
    if note:
        s.append(f"\\node[anchor=east,font=\\scriptsize,align=right] at ({last * dx:.2f},{y0 + 0.62:.2f}) {{{note}}};")
    return "\n".join(s)


def timing():
    dx = 0.5
    body = "\n".join([
        strip("same_gaps_feasible", 0, "(a) $U=\\langle2,6,12,16\\rangle$, $a=6$", 20, dx, "realizable"),
        strip("same_gaps_infeasible", -2.7, "(b) $U=\\langle2,8,12,16\\rangle$, $a=6$", 20, dx,
              "not realizable: forced prefix shown"),
        strip("specific_repair", -5.4, "(c) $U=\\langle2,8,12,16\\rangle$, $a=4$", 20, dx,
              "realizable after reducing the source age"),
        f"\\node[font=\\scriptsize] at ({10 * dx:.2f},-7.35) {{tick}};",
    ])
    return wrap("timing", body,
                "Three request schedules for $p=2$, $q=4$ and $T=20$. The schedules in (a) and (b) have the same multiset of gaps $\\{4,4,6\\}$. In (b), the acceptance at tick 0 keeps the source valid through tick 6 and forces an unlisted request; only this forced prefix is drawn. In (c), a source age of 4 realizes the same schedule. Diamonds are the desired requests, squares are the accepted readings, bars are the ticks at which the source is valid, and dots are the issued requests. The values are analytical and not measured.")


INTERFACE_HEAD = r"""\begin{figure}[!tbp]
\centering
\resizebox{0.96\linewidth}{!}{%
\begin{tikzpicture}[font=\small, >=Stealth,
box/.style={draw,rounded corners=2pt,align=center,minimum height=12mm,text width=27mm},
flow/.style={->,thick}]
\node[box] (input) at (0,0) {Readings in one\\demand region};
\node[box] (gate) at (3.7,0) {Acceptance gate\\accept or refuse};
\node[box] (src) at (7.4,0) {Held source\\valid through age $a$};
\node[box] (timers) at (11.1,0) {Persistence $p$\\cooldown $q$};
\node[box] (out) at (14.8,0) {Requests};
\draw[flow] (input)--(gate);
\draw[flow] (gate)--(src);
\draw[flow] (src)--(timers);
\draw[flow] (timers)--(out);
\node[box] (ref) at (7.4,-2.1) {Accept-all generator\\same timers};
\node[box] (select) at (11.1,-2.1) {Output selector\\keep or suppress};
\node[box] (out2) at (14.8,-2.1) {Requests};
\draw[flow] (input.south) |- (ref.west);
\draw[flow] (ref)--(select);
\draw[flow] (select)--(out2);
\node[align=center] at (7.4,0.98) {A refusal stops refreshing the source; the demand clears only when the source expires};
\node[align=center] at (11.1,-3.15) {A suppressed request leaves the clock of the generator unchanged};
\node[anchor=west] at (-1.6,0.98) {(a)};
\end{tikzpicture}}

\medskip
\begin{tikzpicture}[>=Stealth]
"""
INTERFACE_TAIL = r"""\node[anchor=west,font=\small] at (-2.6,0.62) {(b)};
\node[font=\scriptsize] at (2,-2.0) {tick};
\node[font=\scriptsize,anchor=west,align=left] at (4.6,-0.6) {$p=2$, $q=1$, $a=4$:\\one accepted reading\\forces three requests};
\draw[densely dashed] (1.25,0.25)--(1.25,-1.5);
\node[font=\tiny,anchor=south] at (1.25,0.22) {$T=2$};
\end{tikzpicture}
\caption{(a) The two interfaces that we compare. In the upper path, an acceptance gate changes the source before the persistence and cooldown timers. The lower path is the comparator, in which a selector keeps or suppresses requests that the timers have already generated. (b) The effect of a held source. The reading at tick 0 is the only accepted reading, its source stays valid through tick 4, that is, at $a+1$ sampled ticks, and the controller requests at the ticks 2, 3 and 4. With a horizon of $T=2$ (dashed line), the schedule $\langle2\rangle$ meets the finite-horizon contract although two requests follow it. The parameters are those of our chamber replay and not of a deployed controller.}
\label{fig:interface}
\end{figure}
"""


def interface():
    """Block diagram (static) plus the forced-burst strip from the saved values."""
    return INTERFACE_HEAD + strip("chamber_replay_forced_burst", 0, "", 8, 0.5) + "\n" + INTERFACE_TAIL


def region():
    data = [r for r in rows("design_regions.csv") if r["p"] == "2"]
    cell = {(int(r["a"]), int(r["q"])): r for r in data}
    amax, qmax, u = 12, 10, 0.46
    s = ["% p=2 slice of design_regions.csv"]
    for q in range(1, qmax + 1):
        bad = [a for a in range(amax + 1) if not flag(cell[a, q]["all_compatible_schedules_realizable"])]
        for lo, hi in runs(bad):
            s.append(f"\\fill[gray!28] ({lo * u:.2f},{(q - 1) * u:.2f}) rectangle ({(hi + 1) * u:.2f},{q * u:.2f});")
        if bad:
            pairs = ",".join(f"{a}/{cell[a, q]['isolated_source_forced_requests']}" for a in bad)
            s.append(f"\\foreach \\a/\\n in {{{pairs}}} \\node[font=\\tiny] at ({{(\\a+0.5)*{u}}},{(q - 0.5) * u:.2f}) {{\\n}};")
    s.append(f"\\draw[step={u},gray!40,very thin] (0,0) grid ({(amax + 1) * u:.2f},{qmax * u:.2f});")
    edge = []
    for q in range(1, qmax + 1):
        good = [a for a in range(amax + 1) if flag(cell[a, q]["all_compatible_schedules_realizable"])]
        x = (max(good) + 1) * u if good else 0.0
        edge += [(x, (q - 1) * u), (x, q * u)]
    s.append("\\draw[very thick] " + "--".join(f"({x:.2f},{y:.2f})" for x, y in edge) + ";")
    for a in range(0, amax + 1, 2):
        s.append(f"\\node[font=\\scriptsize] at ({(a + 0.5) * u:.2f},-0.22) {{{a}}};")
    for q in range(1, qmax + 1):
        s.append(f"\\node[font=\\scriptsize] at (-0.22,{(q - 0.5) * u:.2f}) {{{q}}};")
    s.append(f"\\node[font=\\scriptsize] at ({(amax + 1) * u / 2:.2f},-0.62) {{source age $a$ (ticks)}};")
    s.append(f"\\node[font=\\scriptsize,rotate=90] at (-0.68,{qmax * u / 2:.2f}) {{cooldown $q$ (ticks)}};")
    s.append(f"\\node[font=\\scriptsize,align=left,anchor=west,fill=white,inner sep=1pt] at ({3 * u + 0.08:.2f},{(qmax - 1.0) * u:.2f}) {{every compatible\\\\schedule realizable}};")
    s.append(f"\\node[font=\\scriptsize,align=right,anchor=east,fill=gray!28,inner sep=1pt] at ({(amax + 1) * u - 0.05:.2f},{4.5 * u:.2f}) {{check the\\\\specified schedule}};")
    s.append(f"\\node[draw,thick,circle,inner sep=3.4pt] (ch) at ({4.5 * u:.2f},{0.5 * u:.2f}) {{}};")
    s.append(f"\\node[draw,thick,circle,inner sep=3.4pt] at ({(amax + 1) * u + 0.85:.2f},{1.2 * u:.2f}) {{}};")
    s.append(f"\\node[font=\\scriptsize,anchor=west,align=left] at ({(amax + 1) * u + 1.1:.2f},{1.2 * u:.2f}) {{chamber replay setting\\\\($q=1$, $a=4$)}};")
    s.append(f"\\draw[->,thick] ({2.5 * u:.2f},{qmax * u:.2f})--({2.5 * u:.2f},{qmax * u + 0.35:.2f});")
    s.append(f"\\node[font=\\scriptsize,anchor=south] at ({2.5 * u:.2f},{qmax * u + 0.33:.2f}) {{NFT replay settings: $q=38$, $a\\leq4$}};")
    s.append(f"\\draw[densely dashed,thick] ({3 * u:.2f},0)--({3 * u:.2f},{qmax * u:.2f});")
    s.append(f"\\node[font=\\tiny,align=right,anchor=east,fill=white,inner sep=1pt] at ({3 * u - 0.06:.2f},{6.0 * u:.2f}) {{$a\\leq p$:\\\\gap rule\\\\exact}};")
    # source-age repair strip
    rep = rows("source_age_repair.csv")
    x0 = (amax + 1) * u + 0.6
    y1, y2 = 4.0, 3.3
    s.append(f"\\node[font=\\scriptsize,anchor=west,align=left] at ({x0:.2f},{y1 + 0.75:.2f}) {{$p=2$, $q=4$, $U=\\langle2,8,12,16\\rangle$}};")
    w = 0.3
    for r in rep:
        a = int(r["a"])
        for y, key in ((y1, "specific_schedule_feasible"), (y2, "all_compatible_schedules_realizable")):
            style = "fill=black" if flag(r[key]) else "draw"
            s.append(f"\\node[{style},rectangle,inner sep=2pt] at ({x0 + 1.05 + a * w:.2f},{y:.2f}) {{}};")
        if a % 2 == 0:
            s.append(f"\\node[font=\\tiny] at ({x0 + 1.05 + a * w:.2f},{y2 - 0.32:.2f}) {{{a}}};")
    s.append(f"\\node[font=\\scriptsize,anchor=east] at ({x0 + 0.9:.2f},{y1:.2f}) {{this $U$}};")
    s.append(f"\\node[font=\\scriptsize,anchor=east] at ({x0 + 0.9:.2f},{y2:.2f}) {{every $U$}};")
    s.append(f"\\node[font=\\scriptsize] at ({x0 + 1.05 + 6 * w:.2f},{y2 - 0.68:.2f}) {{source age $a$}};")
    return wrap("region", "\n".join(s),
                "Left: the timer boundary of Corollary~\\ref{cor:timerboundary} for $p=2$. In the white region every schedule that satisfies the startup and the cooldown is realizable. In the gray region a specified schedule must be checked with Proposition~\\ref{prop:held}; the number in a cell is the number of requests that one accepted reading forces when no cooldown is running. Left of the dashed line, $a\\leq p$ and the gap rule of Proposition~\\ref{prop:schedule} is exact. The marked settings are settings of our replays and not of deployed controllers. Right: the source ages at which the schedule of Fig.~\\ref{fig:timing}(b) is realizable (filled) compared with the ages at which every compatible schedule is realizable.")


def windows():
    sol = [d for d in json.load(open(SRC / "window_solutions.json")) if d["example"] == "finite_age_choice"][0]
    cand = [r for r in rows("window_candidates.csv") if r["example"] == "finite_age_choice"]
    u, T = 0.5, sol["T"]
    n = len(sol["windows"])
    s = ["% finite_age_choice: window_candidates.csv and window_solutions.json"]
    for i in range(1, n + 1):
        y = -(i - 1) * 0.5
        s.append(f"\\node[font=\\scriptsize,anchor=east] at (-0.25,{y:.2f}) {{$W_{i}$}};")
        s.append(f"\\draw[gray!45] (0,{y:.2f})--({T * u:.2f},{y:.2f});")
    for r in cand:
        x, y = int(r["tick"]) * u, -(int(r["target"]) - 1) * 0.5
        if flag(r["selected"]):
            s.append(f"\\node[draw,fill=black,rectangle,inner sep=2.6pt] at ({x:.2f},{y:.2f}) {{}};")
        elif flag(r["globally_supported"]):
            s.append(f"\\node[draw,rectangle,inner sep=2.6pt] at ({x:.2f},{y:.2f}) {{}};")
        else:
            s.append(f"\\node[draw,rectangle,inner sep=2.6pt] at ({x:.2f},{y:.2f}) {{}};")
            s.append(f"\\node[cross out,draw,inner sep=2.6pt] at ({x:.2f},{y:.2f}) {{}};")
    y = -n * 0.5 - 0.1
    s.append(f"\\node[font=\\scriptsize,anchor=east] at (-0.25,{y:.2f}) {{Accepted}};")
    s.append(f"\\draw[gray!45] (0,{y:.2f})--({T * u:.2f},{y:.2f});")
    for lo, hi in sol["solution"][1]:
        for t in range(lo, hi + 1):
            s.append(f"\\node[fill,rectangle,inner sep=1.7pt] at ({t * u:.2f},{y:.2f}) {{}};")
    for t in range(0, T + 1, 2):
        s.append(f"\\node[font=\\tiny] at ({t * u:.2f},{y - 0.35:.2f}) {{{t}}};")
    s.append(f"\\node[font=\\scriptsize] at ({T * u / 2:.2f},{y - 0.72:.2f}) {{tick}};")
    lx = T * u + 0.5
    s.append(f"\\node[draw,fill=black,rectangle,inner sep=2.6pt] at ({lx:.2f},0) {{}};\\node[font=\\scriptsize,anchor=west] at ({lx + 0.15:.2f},0) {{selected}};")
    s.append(f"\\node[draw,rectangle,inner sep=2.6pt] at ({lx:.2f},-0.5) {{}};\\node[cross out,draw,inner sep=2.6pt] at ({lx:.2f},-0.5) {{}};\\node[font=\\scriptsize,anchor=west,align=left] at ({lx + 0.15:.2f},-0.5) {{in no feasible schedule}};")
    return wrap("windows", "\n".join(s),
                "The window problem $W_1=\\{2\\}$, $W_2=\\{6,8\\}$, $W_3=\\{12\\}$ and $W_4=\\{16\\}$ for $p=2$, $q=4$, $a=6$ and $T=20$ under permanent quiescence. \\textsc{WindowGate} selects the ticks 2, 6, 12 and 16 and accepts the readings at the ticks 0 and 10. The tick 8 belongs to no feasible schedule, because closing the first block before it would need the source to expire by tick 4. The windows are illustrative and not crop requirements.")


def staircase():
    """Finite-age guaranteed counts (Proposition 4) from the saved r7 formula values."""
    data = [r for r in rows("retention/retention_plot_values.csv", R7)
            if (r["p"], r["q"], r["D"], r["B"]) == ("2", "2", "6", "2") and int(r["n"]) <= 24]
    val = {(int(r["age"]), int(r["n"])): (int(r["service"]), int(r["output_service"]), r["branch"]) for r in data}
    ns = list(range(25))
    for a in (0, 2, 4):  # these ages coincide with output selection in this family
        assert all(val[a, n][0] == val[a, n][1] for n in ns), a
    assert [val[a, 8][0] for a in (4, 5, 6)] == [6, 4, 2]
    assert all(val[6, n][2] == "terminal_suffix" for n in ns if n) or all(val[6, n][2].startswith("term") for n in ns if n)
    sx, sy = 0.25, 0.2
    styles = {"out": "thick", 5: "thick,densely dashed", 6: "thick,densely dotted"}

    def steps(points, x0, style):
        path = f"({x0 + points[0][0] * sx:.2f},{points[0][1] * sy:.2f})"
        for n, v in points[1:]:
            path += f" -| ({x0 + n * sx:.2f},{v * sy:.2f})"
        return f"\\draw[{style}] {path};"

    def axes(x0, ymax, ylabel, tag):
        o = [f"\\draw[->] ({x0:.2f},0)--({x0 + 24 * sx + 0.3:.2f},0);\\draw[->] ({x0:.2f},0)--({x0:.2f},{ymax * sy + 0.35:.2f});"]
        for n in range(0, 25, 4):
            o.append(f"\\draw ({x0 + n * sx:.2f},0)--({x0 + n * sx:.2f},-0.06) node[below,font=\\tiny] {{{n}}};")
        for c in range(0, ymax + 1, 4):
            o.append(f"\\draw ({x0:.2f},{c * sy:.2f})--({x0 - 0.06:.2f},{c * sy:.2f}) node[left,font=\\tiny] {{{c}}};")
        o.append(f"\\node[font=\\scriptsize] at ({x0 + 12 * sx:.2f},-0.6) {{reference opportunities $n$}};")
        o.append(f"\\node[font=\\scriptsize,rotate=90] at ({x0 - 0.6:.2f},{ymax * sy / 2:.2f}) {{{ylabel}}};")
        o.append(f"\\node[font=\\footnotesize\\bfseries,anchor=west] at ({x0 + 0.1:.2f},{ymax * sy + 0.3:.2f}) {{{tag}}};")
        return o

    s = ["% p=q=2, D=6, B=2 family of results/isa_review_r7/retention/retention_plot_values.csv"]
    s += axes(0, 16, "guaranteed requests", "(a)")
    s.append(steps([(n, val[0, n][1]) for n in ns], 0, styles["out"]))
    for a in (5, 6):
        s.append(steps([(n, val[a, n][0]) for n in ns], 0, styles[a]))
    for a, anchor in ((4, "south east"), (5, "north west"), (6, "north west")):
        v = val[a, 8][0]
        s.append(f"\\node[fill,circle,inner sep=1.3pt] at ({8 * sx:.2f},{v * sy:.2f}) {{}};\\node[font=\\tiny,anchor={anchor}] at ({8 * sx:.2f},{v * sy:.2f}) {{{v}}};")
    x1 = 24 * sx + 1.7
    s += axes(x1, 16, "placement cost $\\Pi(n)$", "(b)")
    for a in (5, 6):
        s.append(steps([(n, val[a, n][1] - val[a, n][0]) for n in ns], x1, styles[a]))
    ly = 16 * sy + 1.0
    for k, (key, text) in enumerate((("out", "output selection, and the gate for $a\\leq4$"), (5, "gate, $a=5$"), (6, "gate, $a=6$ (terminal branch)"))):
        lx = [0.0, 6.2, 9.2][k]
        s.append(f"\\draw[{styles[key]}] ({lx:.2f},{ly:.2f})--({lx + 0.5:.2f},{ly:.2f});\\node[font=\\scriptsize,anchor=west] at ({lx + 0.55:.2f},{ly:.2f}) {{{text}}};")
    return wrap("staircase", "\n".join(s),
                "(a) The largest guaranteed number of retained requests of Proposition~\\ref{prop:service} for $p=q=2$, $D=6$ and $B=2$, as a function of the number $n$ of reference request opportunities. For $a\\leq4$ the acceptance gate attains the count of output selection. The dots mark $n=8$, at which the source ages 4, 5 and 6 give 6, 4 and 2 requests. (b) The cost of placing the gate before the timers. For $a=6$ the count uses the terminal branch, which needs the horizon and leaves requests pending after it. The steps evaluate (\\ref{eq:service}) at integer $n$ and are not measured performance.")


def num(value):
    return f"{value:,}".replace(",", "{,}")


def clock():
    """Paired 600/608-s clock sensitivity of the age-specific compiled gate (script 95)."""
    data = [r for r in rows("controller/cooldown_arms.csv", R8) if r["interface"] == "age_specific_compiled_gate"]
    nominal = [r for r in data if r["clock"] == "nominal_16s"]
    assert len(nominal) == 2 and all(r["exact_row_matches"] == r["requested_targets"] and r["extra_requests"] == "0" for r in nominal)
    order = [("nominal_16s", "600", "nominal clock, $L=600$ or 608~s"),
             ("recorded", "600", "recorded timestamps, $L=600$~s"),
             ("recorded", "608", "recorded timestamps, $L=608$~s")]
    W, hgt = 5.2, 0.3
    s = ["% age-specific compiled gate, p=2, q=38, a=4: results/isa_review_r8/controller/cooldown_arms.csv"]
    for k, (clk, cool, label) in enumerate(order):
        r = [x for x in data if x["clock"] == clk and x["cooldown_s"] == cool]
        assert len(r) == 1, (clk, cool)
        r = r[0]
        tgt, hit, miss, extra = (int(r[c]) for c in ("requested_targets", "exact_row_matches", "missing_targets", "extra_requests"))
        assert hit + miss == tgt and hit + extra == int(r["total_requests"])
        y = -k * 0.55
        xm = W * hit / tgt
        s.append(f"\\node[font=\\scriptsize,anchor=east] at (-0.15,{y:.2f}) {{{label}}};")
        s.append(f"\\fill[black!75] (0,{y - hgt / 2:.2f}) rectangle ({xm:.2f},{y + hgt / 2:.2f});")
        s.append(f"\\draw (0,{y - hgt / 2:.2f}) rectangle ({W:.2f},{y + hgt / 2:.2f});")
        xe = W + 0.35
        s.append(f"\\fill[gray!45] ({xe:.2f},{y - hgt / 2:.2f}) rectangle ({xe + W * extra / tgt:.2f},{y + hgt / 2:.2f});")
        s.append(f"\\node[font=\\tiny,anchor=west] at ({xe + W * extra / tgt + 0.05:.2f},{y:.2f}) {{{num(extra)} extra}};")
        s.append(f"\\node[font=\\tiny,text=white] at ({xm / 2:.2f},{y:.2f}) {{{num(hit)}}};")
        if miss:
            s.append(f"\\node[font=\\tiny] at ({(xm + W) / 2:.2f},{y:.2f}) {{{num(miss)} missed}};")
    yb = -len(order) * 0.55 + 0.1
    for frac in (0, 0.5, 1):
        s.append(f"\\node[font=\\tiny] at ({W * frac:.2f},{yb:.2f}) {{{int(frac * 100)}\\%}};")
    s.append(f"\\node[font=\\scriptsize] at ({W / 2:.2f},{yb - 0.32:.2f}) {{share of the 2{{,}}128 targets matched at the same sample (dark)}};")
    return wrap("clock", "\n".join(s),
                "Sensitivity of a compiled gate to the sampling clock, for $P=32$~s, $A=64$~s and two cooldowns that both give $(p,q,a)=(2,38,4)$ at 16~s, on the 121,244 timestamps of our NFT log with a declared sustained demand and unchanged acceptance decisions. The dark part of a bar is the share of the targets that the gate requests at the same sample, the white part is the share that it misses, and the gray bar gives the extra requests on the same scale. The gate meets every target on the nominal clock and less than half on the recorded timestamps. The counts are software outputs. They are neither measured requests nor delivered doses, and the timers were not installed in a controller.")


def solver():
    """Solver times on the restricted-region problems (script 95); supplement only."""
    import math
    data = [r for r in rows("controller/restricted_solver_repeats.csv", R8)
            if r["family"] == "multiblock_feasible" and r["width"] == "8" and r["permanent"] == "False"]
    assert len(data) == 48 and all(r["status"] == "optimal" and r["agreement"] == "True" for r in data)
    cfgs = [("2", "4", "3"), ("2", "4", "6"), ("5", "2", "3"), ("2", "1", "4")]
    ns = [6, 12, 24, 48]
    PW, PH, lo, hi = 2.9, 3.0, -4.5, 2.0  # log10 seconds

    def y(sec):
        return PH * (math.log10(sec) - lo) / (hi - lo)

    s = ["% results/isa_review_r8/controller/restricted_solver_repeats.csv: feasible family, width 8, finite horizon"]
    for i, cfg in enumerate(cfgs):
        x0 = i * (PW + 0.55)
        s.append(f"\\draw ({x0:.2f},0) rectangle ({x0 + PW:.2f},{PH});")
        s.append(f"\\node[font=\\scriptsize] at ({x0 + PW / 2:.2f},{PH + 0.22:.2f}) {{$(p,q,a)=({cfg[0]},{cfg[1]},{cfg[2]})$}};")
        for e in range(-4, 2):
            s.append(f"\\draw[gray!40] ({x0:.2f},{y(10 ** e):.2f}) -- ({x0 + PW:.2f},{y(10 ** e):.2f});")
            if i == 0:
                s.append(f"\\node[font=\\tiny,anchor=east] at ({x0 - 0.03:.2f},{y(10 ** e):.2f}) {{$10^{{{e}}}$}};")
        for col, style in (("windowgate_s", "fill=black"), ("milp_s", "fill=white")):
            med = []
            for k, n in enumerate(ns):
                xs = x0 + PW * (k + 0.5) / len(ns)
                vals = sorted(float(r[col]) for r in data if (r["p"], r["q"], r["age"]) == cfg and int(r["N"]) == n)
                assert len(vals) == 3, (cfg, n)
                for v in vals:
                    s.append(f"\\draw[{style}] ({xs:.2f},{y(v):.3f}) circle (1.4pt);")
                med.append((xs, y(vals[1])))
                if col == "windowgate_s":
                    s.append(f"\\node[font=\\tiny] at ({xs:.2f},-0.2) {{{n}}};")
            s.append("\\draw[" + ("dashed" if col == "milp_s" else "") + "] " + " -- ".join(f"({a:.2f},{b:.3f})" for a, b in med) + ";")
        s.append(f"\\node[font=\\scriptsize] at ({x0 + PW / 2:.2f},-0.55) {{targets $N$}};")
    s.append(f"\\node[font=\\scriptsize,rotate=90] at (-0.85,{PH / 2}) {{time (s)}};")
    s.append(f"\\draw[fill=black] (0.3,{PH + 0.75:.2f}) circle (1.4pt) node[font=\\scriptsize,anchor=west] {{\\ \\textsc{{WindowGate}}}};")
    s.append(f"\\draw[fill=white] (3.3,{PH + 0.75:.2f}) circle (1.4pt) node[font=\\scriptsize,anchor=west] {{\\ integer program (model construction and all solves)}};")
    return wrap("solver", "\n".join(s),
                "Times of \\textsc{WindowGate} and of the integer program on the feasible problems with several request blocks, for windows of eight ticks under the finite-horizon contract. Each mark is one of three repetitions and the lines join the medians. The horizon grows with $N$ and differs between the settings, so the panels are not comparisons at equal size. The problems are designed instances and the integer program is one encoding in one solver.").replace("[!tbp]", "[!htbp]")


def wrap(slug, body, caption):
    # shrink only if wider than the text block
    return ("\\begin{figure}[!tbp]\n\\centering\n\\resizebox{\\ifdim\\width>\\linewidth\\linewidth\\else\\width\\fi}{!}{%\n"
            "\\begin{tikzpicture}[>=Stealth]\n" + body +
            "\n\\end{tikzpicture}}\n\\caption{" + caption + "}\n\\label{fig:" + slug + "}\n\\end{figure}\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = {"fig-timing": timing(), "fig-region": region(), "fig-windows": windows(),
            "fig-staircase": staircase(), "fig-interface": interface(), "fig-clock": clock(),
            "fig-solver": solver()}
    for name, text in made.items():
        (OUT / f"{name}.tex").write_text(text)
        print(name, len(text))


if __name__ == "__main__":
    main()
