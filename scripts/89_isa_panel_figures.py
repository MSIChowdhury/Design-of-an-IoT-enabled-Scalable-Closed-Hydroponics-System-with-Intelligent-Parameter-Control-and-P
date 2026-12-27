"""Write the analytical TikZ figures of the theory manuscript from saved values.

Reads only results/isa_panel_r6/analytical/*.csv|json (formula evaluations and
worked examples saved by script 87) and, for the retention staircase and the
solver figures, results/isa_review_r7/ and r8/ (scripts 90, 95). The runtime, share and
clock figures read results/isa_eval_r9*/ and isa_review_r10/ (scripts 98-102). The Mycodo figure
reads results/mycodo_study/controller/ (script 104). Runs no
replay, fit or simulation and creates no measured-looking trace.
Output: Paper Files/figures/fig-*.tex.
"""
import csv
import gzip
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "results" / "isa_panel_r6" / "analytical"
R7 = ROOT / "results" / "isa_review_r7"
R8 = ROOT / "results" / "isa_review_r8"
R9 = ROOT / "results" / "isa_eval_r9"
R10 = ROOT / "results" / "isa_review_r10"
R13 = ROOT / "results" / "isa_review_r13"
MYCODO = ROOT / "results" / "mycodo_study" / "controller"
OUT = ROOT / "Paper Files" / "figures"


# One meaning per colour: blue = readings, amber = valid held source, purple = requests and our gate,
# red = unlisted request or too old reading, teal = output selector, orange = other comparisons.
# Every series also has its own mark or line style, because colour alone fails in grey print.
COLORS = ("\\definecolor{figpurple}{HTML}{483E8C}\\definecolor{figblue}{HTML}{1B76D2}"
          "\\definecolor{figorange}{HTML}{DC8969}\\definecolor{figteal}{HTML}{128070}"
          "\\definecolor{figred}{HTML}{C8374A}\\definecolor{figamber}{HTML}{F0B44C}%\n")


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


def strip(example, y0, label, last, dx, note=None, show_desired=True):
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
        s.append(f"\\node[anchor=west,font=\\footnotesize] at (-2.6,{y0 + 0.62:.2f}) {{{label}}};")
    for i, name in enumerate(names):
        if i == 0 and not show_desired:
            continue
        y = y0 - 0.42 * i
        s.append(f"\\node[anchor=east,font=\\footnotesize] at (-0.25,{y:.2f}) {{{name}}};")
        s.append(f"\\draw[gray!45] (0,{y:.2f})--({last * dx:.2f},{y:.2f});")
    y = y0
    for t in desired if show_desired else []:
        s.append(f"\\node[draw,fill=white,diamond,inner sep=1.3pt] at ({t * dx:.2f},{y:.2f}) {{}};")
    y = y0 - 0.42
    for t in accepted:
        s.append(f"\\node[fill=figblue,rectangle,inner sep=2pt] at ({t * dx:.2f},{y:.2f}) {{}};")
    y = y0 - 0.84
    for lo, hi in runs(valid):
        s.append(f"\\draw[line width=4pt,figamber] ({lo * dx - 0.06:.2f},{y:.2f})--({hi * dx + 0.06:.2f},{y:.2f});")
    y = y0 - 1.26
    for t in listed:
        s.append(f"\\node[fill=figpurple,circle,inner sep=1.8pt] at ({t * dx:.2f},{y:.2f}) {{}};")
    for t in extra:
        s.append(f"\\node[cross out,draw=figred,very thick,inner sep=2.2pt] at ({t * dx:.2f},{y:.2f}) {{}};")
        s.append(f"\\node[font=\\footnotesize,anchor=west,figred] at ({t * dx + 0.12:.2f},{y - 0.02:.2f}) {{unlisted}};")
    for t in range(0, last + 1, 2):
        s.append(f"\\node[font=\\scriptsize] at ({t * dx:.2f},{y0 - 1.62:.2f}) {{{t}}};")
    if note:
        s.append(f"\\node[anchor=east,font=\\footnotesize,align=right] at ({last * dx:.2f},{y0 + 0.62:.2f}) {{{note}}};")
    return "\n".join(s)


def timing():
    dx = 0.5
    body = "\n".join([
        strip("same_gaps_feasible", 0, "(a) $U=\\langle2,6,12,16\\rangle$, $a=6$", 20, dx, "realizable"),
        strip("same_gaps_infeasible", -2.7, "(b) $U=\\langle2,8,12,16\\rangle$, $a=6$", 20, dx,
              "not realizable: forced prefix shown"),
        strip("specific_repair", -5.4, "(c) $U=\\langle2,8,12,16\\rangle$, $a=4$", 20, dx,
              "realizable after reducing the source age"),
        f"\\node[font=\\footnotesize] at ({10 * dx:.2f},-7.35) {{Tick}};",
    ])
    return wrap("timing", body,
                "Three request schedules for $p=2$, $q=4$ and $T=20$. The schedules in (a) and (b) have the same gaps $\\{4,4,6\\}$ in a different order. In (b), the acceptance at tick 0 keeps the source valid through tick 6 and forces an unlisted request, and only this forced prefix is drawn. In (c), a source age of 4 realizes the same schedule.")


INTERFACE_HEAD = r"""\begin{figure}[!tbp]
\centering
\sffamily""" + COLORS + r"""\resizebox{0.96\linewidth}{!}{%
\begin{tikzpicture}[font=\normalsize, >=Stealth,
box/.style={draw=#1,fill=#1!16,thick,rounded corners=3pt,align=center,minimum height=12mm,text width=31mm},
flow/.style={->,thick}]
\fill[black!6,rounded corners=4pt] (6.35,-0.95) rectangle (14.15,1.6);
\node[box=figblue] (input) at (0,0) {\hspace*{6mm}pH or EC\\\hspace*{6mm}readings};
\node[box=figblue] (gate) at (4.1,0) {Acceptance gate\\accept or refuse};
\node[box=figamber,fill=figamber!35] (src) at (8.2,0) {Held source\\valid through age $a$};
\node[box=black,draw=black!60,fill=white] (timers) at (12.3,0) {Persistence $p$\\cooldown $q$};
\node[box=figpurple] (out) at (16.4,0) {\hspace*{6mm}Dosing\\\hspace*{6mm}requests};
\draw[flow] (input)--(gate);
\draw[flow] (gate)--(src);
\draw[flow] (src)--(timers);
\draw[flow] (timers)--(out);
\node[box=black,draw=black!60,fill=white] (ref) at (8.2,-1.9) {Accept-all generator\\same timers};
\node[box=figteal] (select) at (12.3,-1.9) {Output selector\\keep or suppress};
\node[box=figpurple] (out2) at (16.4,-1.9) {\hspace*{6mm}Dosing\\\hspace*{6mm}requests};
\draw[flow] (input.south) |- (ref.west);
\draw[flow] (ref)--(select);
\draw[flow] (select)--(out2);
% sensor probe and dose drops
\draw[thick,figblue,fill=white,rounded corners=0.8pt] (-1.24,-0.1) rectangle (-1.0,0.36);
\draw[thick,figblue] (-1.12,0.36)--(-1.12,0.47);
\fill[figblue] (-1.12,-0.21) circle (0.13);
\foreach \y in {0,-1.9} \fill[figpurple] (15.26,\y+0.33) .. controls (15.3,\y+0.12) and (15.46,\y+0.04) .. (15.46,\y-0.1) arc[start angle=0,end angle=-180,radius=0.2] .. controls (15.06,\y+0.04) and (15.22,\y+0.12) .. cycle;
\node[font=\normalsize] at (10.25,1.27) {controller with fixed timers};
\node[anchor=west] at (-1.9,1.05) {(a)};
\end{tikzpicture}}

\medskip
\begin{tikzpicture}[>=Stealth]
"""
INTERFACE_TAIL = r"""\node[anchor=west,font=\small] at (-2.9,0) {(b)};
\node[font=\footnotesize] at (2,-2.0) {Tick};
\node[font=\footnotesize,anchor=west,align=left] at (4.6,-0.6) {$p=2$, $q=1$, $a=4$:\\one accepted reading\\forces three requests};
\end{tikzpicture}\normalfont
\caption{(a) The two interfaces that we compare. In the upper path, an acceptance gate acts on the readings before a controller that holds the last accepted reading, the source, and applies two timers. In the lower path, a selector keeps or suppresses requests that the timers have already generated. (b) A refusal does not stop the requests. The reading at tick 0 is the only accepted reading, but it stays valid through tick 4, and the controller requests at the ticks 2, 3 and 4.}
\label{fig:interface}
\end{figure}
"""


def interface():
    """Block diagram (static) plus the forced-burst strip from the saved values."""
    return INTERFACE_HEAD + strip("chamber_replay_forced_burst", 0, "", 8, 0.5, show_desired=False) + "\n" + INTERFACE_TAIL


def region():
    data = [r for r in rows("design_regions.csv") if r["p"] == "2"]
    cell = {(int(r["a"]), int(r["q"])): r for r in data}
    amax, qmax, u = 12, 10, 0.46
    s = ["% p=2 slice of design_regions.csv"]
    s.append(f"\\fill[figblue!13] (0,0) rectangle ({(amax + 1) * u:.2f},{qmax * u:.2f});")
    for q in range(1, qmax + 1):
        bad = [a for a in range(amax + 1) if not flag(cell[a, q]["all_compatible_schedules_realizable"])]
        for lo, hi in runs(bad):
            for a in range(lo, hi + 1):
                n = int(cell[a, q]["isolated_source_forced_requests"])
                shade = min(90, round(10 + 24 * n ** 0.55))
                s.append(f"\\fill[figpurple!{shade}] ({a * u:.2f},{(q - 1) * u:.2f}) rectangle ({(a + 1) * u:.2f},{q * u:.2f});")
                s.append(f"\\node[font=\\scriptsize{',white' if shade > 55 else ''}] at ({(a + 0.5) * u:.2f},{(q - 0.5) * u:.2f}) {{{n}}};")
    s.append(f"\\draw[step={u},white,thin] (0,0) grid ({(amax + 1) * u:.2f},{qmax * u:.2f});")
    edge = []
    for q in range(1, qmax + 1):
        good = [a for a in range(amax + 1) if flag(cell[a, q]["all_compatible_schedules_realizable"])]
        x = (max(good) + 1) * u if good else 0.0
        edge += [(x, (q - 1) * u), (x, q * u)]
    s.append("\\draw[very thick] " + "--".join(f"({x:.2f},{y:.2f})" for x, y in edge) + ";")
    for a in range(0, amax + 1, 2):
        s.append(f"\\node[font=\\footnotesize] at ({(a + 0.5) * u:.2f},-0.22) {{{a}}};")
    for q in range(1, qmax + 1):
        s.append(f"\\node[font=\\footnotesize] at (-0.22,{(q - 0.5) * u:.2f}) {{{q}}};")
    s.append(f"\\node[font=\\footnotesize] at ({(amax + 1) * u / 2:.2f},-0.62) {{Source age $a$ (ticks)}};")
    s.append(f"\\node[font=\\footnotesize,rotate=90] at (-0.68,{qmax * u / 2:.2f}) {{Cooldown $q$ (ticks)}};")
    s.append(f"\\node[font=\\footnotesize] at ({3.6 * u:.2f},{7.0 * u:.2f}) {{all realizable}};")
    s.append(f"\\node[draw=figamber,line width=1.6pt,circle,inner sep=3.4pt] (ch) at ({4.5 * u:.2f},{0.5 * u:.2f}) {{}};")
    s.append(f"\\node[draw=figamber,line width=1.6pt,circle,inner sep=3.4pt] at ({(amax + 1) * u + 0.85:.2f},{1.2 * u:.2f}) {{}};")
    s.append(f"\\node[font=\\footnotesize,anchor=west,align=left] at ({(amax + 1) * u + 1.1:.2f},{1.2 * u:.2f}) {{chamber replay setting\\\\($q=1$, $a=4$)}};")
    s.append(f"\\draw[->,thick] ({2.5 * u:.2f},{qmax * u:.2f})--({2.5 * u:.2f},{qmax * u + 0.35:.2f});")
    s.append(f"\\node[font=\\footnotesize,anchor=south] at ({2.5 * u:.2f},{qmax * u + 0.33:.2f}) {{NFT replay settings: $q=38$, $a\\leq4$}};")
    # source-age repair strip
    rep = rows("source_age_repair.csv")
    x0 = (amax + 1) * u + 0.95
    y1, y2 = 4.0, 3.3
    s.append(f"\\node[font=\\footnotesize,anchor=west,align=left] at ({x0:.2f},{y1 + 0.75:.2f}) {{$p=2$, $q=4$, $U=\\langle2,8,12,16\\rangle$}};")
    w = 0.3
    for r in rep:
        a = int(r["a"])
        for y, key in ((y1, "specific_schedule_feasible"), (y2, "all_compatible_schedules_realizable")):
            style = "draw=figblue,fill=figblue" if flag(r[key]) else "draw=figblue"
            s.append(f"\\node[{style},rectangle,inner sep=2pt] at ({x0 + 1.05 + a * w:.2f},{y:.2f}) {{}};")
        if a % 2 == 0:
            s.append(f"\\node[font=\\scriptsize] at ({x0 + 1.05 + a * w:.2f},{y2 - 0.32:.2f}) {{{a}}};")
    s.append(f"\\node[font=\\footnotesize,anchor=east] at ({x0 + 0.9:.2f},{y1:.2f}) {{this $U$}};")
    s.append(f"\\node[font=\\footnotesize,anchor=east] at ({x0 + 0.9:.2f},{y2:.2f}) {{every $U$}};")
    s.append(f"\\node[font=\\footnotesize] at ({x0 + 1.05 + 6 * w:.2f},{y2 - 0.68:.2f}) {{Source age $a$ (ticks)}};")
    return wrap("region", "\n".join(s),
                "Left: the timer boundary of Corollary~\\ref{cor:timerboundary} for $p=2$. Left of the thick line (blue), every timer-compatible schedule is realizable. Right of it (purple), the schedule must be checked with Proposition~\\ref{prop:held}, and the number in a cell is the number of requests that one accepted reading forces (darker for more). The marked settings are those of our replays and not of deployed controllers. Right: the source ages at which the schedule of Fig.~\\ref{fig:timing}(b) and every timer-compatible schedule are realizable (filled).")


def windows():
    sol = [d for d in json.load(open(SRC / "window_solutions.json")) if d["example"] == "finite_age_choice"][0]
    cand = [r for r in rows("window_candidates.csv") if r["example"] == "finite_age_choice"]
    u, T = 0.5, sol["T"]
    n = len(sol["windows"])
    s = ["% finite_age_choice: window_candidates.csv and window_solutions.json"]
    for i in range(1, n + 1):
        y = -(i - 1) * 0.5
        s.append(f"\\node[font=\\footnotesize,anchor=east] at (-0.25,{y:.2f}) {{$W_{i}$}};")
        s.append(f"\\draw[gray!45] (0,{y:.2f})--({T * u:.2f},{y:.2f});")
        ticks = [int(r["tick"]) for r in cand if int(r["target"]) == i]
        s.append(f"\\fill[figamber!45,rounded corners=2pt] ({min(ticks) * u - 0.22:.2f},{y - 0.18:.2f}) rectangle ({max(ticks) * u + 0.22:.2f},{y + 0.18:.2f});")
    for r in cand:
        x, y = int(r["tick"]) * u, -(int(r["target"]) - 1) * 0.5
        if flag(r["selected"]):
            s.append(f"\\node[draw=figpurple,fill=figpurple,rectangle,inner sep=2.6pt] at ({x:.2f},{y:.2f}) {{}};")
        elif flag(r["globally_supported"]):
            s.append(f"\\node[draw,rectangle,inner sep=2.6pt] at ({x:.2f},{y:.2f}) {{}};")
        else:
            s.append(f"\\node[draw=figred,fill=white,rectangle,inner sep=2.6pt] at ({x:.2f},{y:.2f}) {{}};")
            s.append(f"\\node[cross out,draw=figred,thick,inner sep=2.6pt] at ({x:.2f},{y:.2f}) {{}};")
    y = -n * 0.5 - 0.1
    s.append(f"\\node[font=\\footnotesize,anchor=east] at (-0.25,{y:.2f}) {{Accepted}};")
    s.append(f"\\draw[gray!45] (0,{y:.2f})--({T * u:.2f},{y:.2f});")
    for lo, hi in sol["solution"][1]:
        for t in range(lo, hi + 1):
            s.append(f"\\node[fill=figblue,rectangle,inner sep=2pt] at ({t * u:.2f},{y:.2f}) {{}};")
    for t in range(0, T + 1, 2):
        s.append(f"\\node[font=\\scriptsize] at ({t * u:.2f},{y - 0.35:.2f}) {{{t}}};")
    s.append(f"\\node[font=\\footnotesize] at ({T * u / 2:.2f},{y - 0.72:.2f}) {{Tick}};")
    lx = T * u + 0.5
    s.append(f"\\node[draw=figpurple,fill=figpurple,rectangle,inner sep=2.6pt] at ({lx:.2f},0) {{}};\\node[font=\\footnotesize,anchor=west] at ({lx + 0.15:.2f},0) {{Selected}};")
    s.append(f"\\node[draw=figred,fill=white,rectangle,inner sep=2.6pt] at ({lx:.2f},-0.5) {{}};\\node[cross out,draw=figred,thick,inner sep=2.6pt] at ({lx:.2f},-0.5) {{}};\\node[font=\\footnotesize,anchor=west,align=left] at ({lx + 0.15:.2f},-0.5) {{In no feasible schedule}};")
    s.append(f"\\fill[figamber!45,rounded corners=2pt] ({lx - 0.18:.2f},-1.13) rectangle ({lx + 0.18:.2f},-0.87);\\node[font=\\footnotesize,anchor=west] at ({lx + 0.15:.2f},-1) {{Window}};")
    return wrap("windows", "\n".join(s),
                "The window problem $W_1=\\{2\\}$, $W_2=\\{6,8\\}$, $W_3=\\{12\\}$ and $W_4=\\{16\\}$ for $p=2$, $q=4$, $a=6$ and $T=20$ under permanent quiescence. \\textsc{WindowGate} selects the tick 6 for the second target, because no feasible schedule contains the tick 8.")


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
    colors = {"out": "figteal", 4: "figteal", 5: "figorange", 6: "figblue"}
    styles = {"out": "figteal,very thick", 5: "figorange,very thick,densely dashed", 6: "figblue,very thick,densely dotted"}

    def steps(points, x0, style, area=False):
        path = f"({x0 + points[0][0] * sx:.2f},{points[0][1] * sy:.2f})"
        for n, v in points[1:]:
            path += f" -| ({x0 + n * sx:.2f},{v * sy:.2f})"
        if area:
            return f"\\fill[{style}] {path} |- ({x0 + points[0][0] * sx:.2f},0) -- cycle;"
        return f"\\draw[{style}] {path};"

    def axes(x0, ymax, ylabel, tag):
        o = [f"\\draw[->] ({x0:.2f},0)--({x0 + 24 * sx + 0.3:.2f},0);\\draw[->] ({x0:.2f},0)--({x0:.2f},{ymax * sy + 0.35:.2f});"]
        for n in range(0, 25, 4):
            o.append(f"\\draw ({x0 + n * sx:.2f},0)--({x0 + n * sx:.2f},-0.06) node[below,font=\\scriptsize] {{{n}}};")
        for c in range(0, ymax + 1, 4):
            o.append(f"\\draw ({x0:.2f},{c * sy:.2f})--({x0 - 0.06:.2f},{c * sy:.2f}) node[left,font=\\scriptsize] {{{c}}};")
        o.append(f"\\node[font=\\footnotesize] at ({x0 + 12 * sx:.2f},-0.6) {{Reference ticks $n$}};")
        o.append(f"\\node[font=\\footnotesize,rotate=90] at ({x0 - 0.78:.2f},{ymax * sy / 2:.2f}) {{{ylabel}}};")
        o.append(f"\\node[font=\\footnotesize,anchor=west] at ({x0 + 0.1:.2f},{ymax * sy + 0.3:.2f}) {{{tag}}};")
        return o

    s = ["% p=q=2, D=6, B=2 family of results/isa_review_r7/retention/retention_plot_values.csv"]
    s += axes(0, 16, "Guaranteed requests", "(a)")
    s.append(steps([(n, val[0, n][1]) for n in ns], 0, styles["out"]))
    for a in (5, 6):
        s.append(steps([(n, val[a, n][0]) for n in ns], 0, styles[a]))
    for a, anchor in ((4, "south east"), (5, "north west"), (6, "north west")):
        v = val[a, 8][0]
        s.append(f"\\node[fill={colors[a]},circle,inner sep=1.6pt] at ({8 * sx:.2f},{v * sy:.2f}) {{}};\\node[font=\\scriptsize,anchor={anchor}] at ({8 * sx:.2f},{v * sy:.2f}) {{{v}}};")
    x1 = 24 * sx + 1.7
    for a in (6, 5):  # the smaller area on top
        s.append(steps([(n, val[a, n][1] - val[a, n][0]) for n in ns], x1, f"{colors[a]}!18", area=True))
    s += axes(x1, 16, "Lost requests", "(b)")
    for a in (5, 6):
        s.append(steps([(n, val[a, n][1] - val[a, n][0]) for n in ns], x1, styles[a]))
    ly = 16 * sy + 1.0
    for k, (key, text) in enumerate((("out", "Output selection, and gate for $a\\leq4$"), (5, "Gate, $a=5$"), (6, "Gate, $a=6$"))):
        lx = [-0.6, 6.9, 9.5][k]
        s.append(f"\\draw[{styles[key]}] ({lx:.2f},{ly:.2f})--({lx + 0.5:.2f},{ly:.2f});\\node[font=\\footnotesize,anchor=west] at ({lx + 0.55:.2f},{ly:.2f}) {{{text}}};")
    return wrap("staircase", "\n".join(s),
                "(a) The guaranteed count of Proposition~\\ref{prop:service} for $p=q=2$, $D=6$ and $B=2$, against the number $n$ of reference ticks. The dots mark $n=8$, at which the source ages 4, 5 and 6 give 6, 4 and 2 requests. (b) The number of requests that are lost by placing the gate before the timers. For $a=6$, the gate can guarantee only one final burst.")


def num(value):
    return f"{value:,}".replace(",", "{,}")


def panel(x0, W, H, xs, ys, xlabel, ylabel, tag, log=False):
    """Axes with a faint dashed grid. xs, ys: (low, high, ticks). Returns (code, x map, y map)."""
    t = math.log10 if log else float

    def X(v):
        return x0 + W * (v - xs[0]) / (xs[1] - xs[0])

    def Y(v):
        return H * (t(v) - t(ys[0])) / (t(ys[1]) - t(ys[0]))

    o = []
    for v, text in ys[2]:
        o.append(f"\\draw[gray!45,densely dashed,very thin] ({x0:.2f},{Y(v):.3f})--({x0 + W:.2f},{Y(v):.3f});")
        o.append(f"\\node[font=\\scriptsize,anchor=east] at ({x0 - 0.04:.2f},{Y(v):.3f}) {{{text}}};")
    for v in xs[2]:
        o.append(f"\\draw ({X(v):.3f},0)--({X(v):.3f},-0.07) node[below,font=\\scriptsize] {{{v}}};")
    o.append(f"\\draw ({x0:.2f},{H:.2f})--({x0:.2f},0)--({x0 + W:.2f},0);")
    o.append(f"\\node[font=\\footnotesize] at ({x0 + W / 2:.2f},-0.72) {{{xlabel}}};")
    o.append(f"\\node[font=\\footnotesize,rotate=90] at ({x0 - 1.12:.2f},{H / 2:.2f}) {{{ylabel}}};")
    o.append(f"\\node[font=\\footnotesize,anchor=south west] at ({x0 - 0.1:.2f},{H + 0.02:.2f}) {{{tag}}};")
    return o, X, Y


MARKS = {"c": "circle,inner sep=1.25pt", "s": "rectangle,inner sep=1.7pt", "d": "diamond,inner sep=1.15pt",
         "o": "circle,thick,inner sep=2.2pt", "t": "regular polygon,regular polygon sides=3,inner sep=0.85pt"}


def curve(points, color, mark, X, Y, style="", bars=()):
    """Line with markers; bars holds optional (x, low, high) intervals."""
    o = [f"\\draw[{color},thick{',' + style if style else ''}] " + "--".join(f"({X(x):.3f},{Y(y):.3f})" for x, y in points) + ";"]
    o += [f"\\draw[{color}] ({X(x):.3f},{Y(lo):.3f})--({X(x):.3f},{Y(hi):.3f});" for x, lo, hi in bars]
    if mark:
        fill = "none" if mark == "o" else color
        o += [f"\\node[{MARKS[mark]},draw={color},fill={fill}] at ({X(x):.3f},{Y(y):.3f}) {{}};" for x, y in points]
    return o


def legend(entries, x, y):
    o = []
    for (label, color, mark, style, width) in entries:
        o.append(f"\\draw[{color},thick{',' + style if style else ''}] ({x:.2f},{y:.2f})--({x + 0.6:.2f},{y:.2f});")
        if mark:
            o.append(f"\\node[{MARKS[mark]},draw={color},fill={'none' if mark == 'o' else color}] at ({x + 0.3:.2f},{y:.2f}) {{}};")
        o.append(f"\\node[font=\\footnotesize,anchor=west] at ({x + 0.62:.2f},{y:.2f}) {{{label}}};")
        x += width
    return o


PERCENT = [(v / 100, f"{v}\\%") for v in (0, 25, 50, 75, 100)]


def runtime():
    """Times on the saved R8 problems: scripts 95 (integer program), 99 (depth-first search) and 111 (WindowGate)."""
    dfs = [r for r in rows("depth_first.csv", R9.with_name("isa_eval_r9_obstruction"))
           if (r["p"], r["q"], r["age"], r["width"]) == ("2", "4", "6", "8")]
    milp = {(r["family"], int(r["N"])): float(r["milp_s_median"]) for r in rows("controller/restricted_solver_summary.csv", R8)
            if (r["p"], r["q"], r["age"], r["width"], r["permanent"]) == ("2", "4", "6", "8", "True")}
    gate = {(r["family"], int(r["N"])): float(r["linear_median_s"]) for r in rows("linear/timing_summary.csv", R13)
            if (r["p"], r["q"], r["age"], r["width"], r["permanent"]) == ("2", "4", "6", "8", "True")}
    assert len(dfs) == 8 and len(milp) == 8 and len(gate) == 8
    yt = (0.01, 1e5, [(10.0 ** e, f"$10^{{{e}}}$") for e in range(-2, 6)])
    s = ["% results/isa_eval_r9_obstruction/depth_first.csv, isa_review_r8/controller/restricted_solver_summary.csv and isa_review_r13/linear/timing_summary.csv"]
    for x0, family, tag in ((0, "multiblock_feasible", "(a) Feasible problems"),
                            (7.9, "pinned_obstruction", "(b) Obstruction in the middle")):
        o, X, Y = panel(x0, 5.6, 3.5, (0, 50, (6, 12, 24, 48)), yt, "Number of targets $N$", "Running time (ms)", tag, log=True)
        s += o
        data = sorted((int(r["N"]), gate[family, int(r["N"])] * 1e3, float(r["depth_first_s"]) * 1e3, r["depth_first_status"])
                      for r in dfs if r["family"] == family)
        s += curve([(n, milp[family, n] * 1e3) for n, *_ in data], "figorange", "s", X, Y, "densely dashed")
        s += curve([(n, d) for n, _, d, _ in data], "figblue", "t", X, Y, "densely dotted")
        s += curve([(n, g) for n, g, *_ in data], "figpurple", "c", X, Y)
        hit = [n for n, *_, status in data if status == "limit"]
        if hit:
            s.append(f"\\node[font=\\scriptsize,anchor=east] at ({X(sum(hit) / len(hit)) - 0.12:.2f},{Y(3e4):.2f}) {{stopped at 30~s}};")
    s += legend([("\\textsc{WindowGate}", "figpurple", "c", "", 3.6), ("Search without stored states", "figblue", "t", "densely dotted", 5.2),
                 ("Integer program", "figorange", "s", "densely dashed", 3)], 0.6, 4.4)
    return wrap("runtime", "\n".join(s),
                "Running time of \\textsc{WindowGate}, of the depth-first search without stored states and of the integer program for $(p,q,a)=(2,4,6)$ and windows of eight ticks. (a) Without an obstruction, the depth-first search is the fastest method. (b) With an obstruction in a middle block, it tries every combination of the earlier targets, whereas \\textsc{WindowGate} stays below 0.3~ms. The three methods were timed in separate runs on the same problems and the same computer. The times of \\textsc{WindowGate} and of the integer program are medians, and those of the depth-first search are single runs.").replace("[!tbp]", "[!htbp]")


def scaling():
    """Both WindowGate versions on all 288 paired timing problems (script 111); supplement only."""
    data = rows("linear/timing_summary.csv", R13)
    assert len(data) == 288 and all(r["status"] == "complete" for r in data)
    xs = (0.9, 3.6, ())
    s = ["% results/isa_review_r13/linear/timing_summary.csv: medians of five paired repetitions"]
    looks = {"True": ("figblue", "c"), "False": ("figorange", "s")}
    for x0, tag, ylabel, ys in (
            (0, "(a) Running time", "Running time (ms)", (0.005, 1e3, [(10.0 ** e, f"$10^{{{e}}}$") for e in range(-2, 4)])),
            (7.9, "(b) Speedup of the article version", "Earlier / article version", (0.7, 700, [(v, str(v)) for v in (1, 10, 100)]))):
        o, X, Y = panel(x0, 5.6, 3.5, xs, ys, "Allowed ticks $K$", ylabel, tag, log=True)
        s += o
        s += [f"\\draw ({X(e):.3f},0)--({X(e):.3f},-0.07) node[below,font=\\scriptsize] {{$10^{{{e}}}$}};" for e in (1, 2, 3)]
        for r in data:
            x, (color, mark) = X(math.log10(int(r["K"]))), looks[r["feasible"]]
            new, old = float(r["linear_median_s"]) * 1e3, float(r["quadratic_median_s"]) * 1e3
            points = [(old, "none"), (new, color)] if x0 == 0 else [(old / new, color)]
            s += [f"\\node[{MARKS[mark]},scale=0.7,draw={color},fill={fill}] at ({x:.3f},{Y(v):.3f}) {{}};" for v, fill in points]
        if x0:
            s.append(f"\\draw[thick] ({x0:.2f},{Y(1):.3f})--({x0 + 5.6:.2f},{Y(1):.3f});")
    y = 4.45
    for x, mark, color, fill, label in ((0, "c", "figblue", "figblue", "Article, feasible"), (3.2, "s", "figorange", "figorange", "Article, infeasible"),
                                        (6.7, "c", "figblue", "none", "Earlier, feasible"), (9.9, "s", "figorange", "none", "Earlier, infeasible")):
        s.append(f"\\node[{MARKS[mark]},scale=0.7,draw={color},fill={fill}] at ({x:.2f},{y}) {{}};\\node[font=\\footnotesize,anchor=west] at ({x + 0.1:.2f},{y}) {{{label}}};")
    return wrap("scaling", "\n".join(s),
                "The version of \\textsc{WindowGate} in the article and the earlier version, which stores all reachable states, on the same 288 problems. Each mark is the median of five repetitions. (a) Running time against the number of allowed ticks. (b) Time of the earlier version divided by that of the article version. Marks below the line at 1 are the 24 problems on which the earlier version was faster. The problems are designed instances.").replace("[!tbp]", "[!htbp]")


def share():
    data = {(int(r["age"]), int(r["width"])): r for r in rows("exact_share/exact_probabilities.csv", R10)}
    selector = {int(r["width"]): float(r["probability"]) for r in rows("evidence/selector_exact.csv", R13)}
    assert len(selector) == 8
    assert len(data) == 104 and all(r["status"] == "exact" for r in data.values())
    s = ["% results/isa_review_r10/exact_share/exact_probabilities.csv; selector from results/isa_review_r13/evidence/selector_exact.csv"]
    o, X, Y = panel(0, 5.6, 3.5, (0, 12, range(0, 13, 2)), (0, 1, PERCENT), "Source age $a$ (ticks)", "Feasible plans", "(a)")
    s += o
    looks = [(1, "figamber", "d", "densely dotted"), (2, "figorange", "s", "densely dashed"), (4, "figblue", "t", ""), (8, "figpurple", "c", "")]
    for w, color, mark, style in looks:
        s += curve([(a, float(data[a, w]["probability"])) for a in range(13)], color, mark, X, Y, style)
    s += legend([(f"$w={w}$", c, m, st, 1.85) for w, c, m, st in looks], -0.95, 4.35)
    o, X, Y = panel(7.9, 5.6, 3.5, (1, 8, range(1, 9)), (0, 1, PERCENT), "Window width $w$ (ticks)", "Feasible plans", "(b)")
    s += o
    looks = [(5, "figorange", "s", "densely dashed"), (6, "figblue", "t", ""), (10, "figpurple", "c", "")]
    for a, color, mark, style in looks:
        s += curve([(w, float(data[a, w]["probability"])) for w in range(1, 9)], color, mark, X, Y, style)
    s += curve(sorted(selector.items()), "figteal", "d", X, Y, "densely dotted")
    s += legend([("$a=5$", "figorange", "s", "densely dashed", 1.75), ("$a=6$", "figblue", "t", "", 1.75), ("$a=10$", "figpurple", "c", "", 1.95),
                 ("Selector", "figteal", "d", "densely dotted", 2)], 6.75, 4.35)
    return wrap("share", "\n".join(s),
                "Share of the random plans with $p=2$, $q=4$ and $N=12$ targets that can be realized. (a) The acceptance gate, against the source age, for four window widths $w$. (b) The acceptance gate at three source ages and the output selector, against the window width. The shares are exact, over all $9^{11}$ gap sequences of the generator for the gate and over $9^{12}$ for the selector, which also depends on the first offset. The plans are synthetic.")


def clock():
    """Wall-time scoring on the recorded timestamps (script 101)."""
    data = [r for r in rows("comparison/arm_summary.csv", R10) if r["clock"] == "recorded"]
    looks = [("index_compiled", "Schedule by sample number", "figorange", "s", "densely dashed", 5.1), ("time_compiled", "Schedule by time", "figblue", "t", "", 3.6),
             ("output_selector", "Output selector", "figteal", "d", "densely dotted", 3), ("predetermined_lateness_gate", "Fixed window gate", "figamber", "o", "", 5.1),
             ("elapsed_time_gate", "Elapsed-time gate", "figpurple", "c", "", 3.6)]
    xt = (0, 136, (16, 32, 48, 64, 96, 128))
    s = ["% recorded clock of results/isa_review_r10/comparison/arm_summary.csv"]
    left, X1, Y1 = panel(0, 5.6, 3.5, xt, (0, 1, PERCENT), "Allowed lateness (s)", "Targets served", "(a)")
    right, X2, Y2 = panel(7.9, 5.6, 3.5, xt, (0, 2000, [(v, num(v)) for v in (0, 500, 1000, 1500, 2000)]), "Allowed lateness (s)", "Extra requests", "(b)")
    s += left + right
    bound = [(int(r["allowance_s"]), int(r["reachable"]) / int(r["targets"])) for r in data if r["arm"] == "elapsed_time_gate"]
    top = "--".join(f"({X1(x):.3f},{Y1(y):.3f})" for x, y in bound)
    s.append(f"\\fill[gray!18] {top}--({X1(bound[-1][0]):.3f},{Y1(1):.3f})--({X1(bound[0][0]):.3f},{Y1(1):.3f})--cycle;")
    s += curve(bound, "gray", "", X1, Y1)
    for arm, _, color, mark, style, _ in looks:
        pts = [r for r in data if r["arm"] == arm]
        assert len(pts) == 6, arm
        s += curve([(int(r["allowance_s"]), float(r["share"])) for r in pts], color, mark, X1, Y1, style)
        s += curve([(int(r["allowance_s"]), int(r["extra"])) for r in pts], color, mark, X2, Y2, style)
    s.append(f"\\node[font=\\scriptsize,anchor=south east] at ({X1(136):.2f},{Y1(0.79):.2f}) {{no sample in time}};")
    entries = [(label, color, mark, style, width) for _, label, color, mark, style, width in looks]
    s += legend(entries[:3], 0.2, 4.85) + legend(entries[3:], 0.2, 4.4)
    return wrap("clock", "\n".join(s),
                "Five interfaces on the 121,244 recorded timestamps of our NFT log with a declared sustained demand and 2,790 targets in elapsed time. (a) Share of all targets with a request within the allowed lateness. The gray area is the share of the targets without a sample in time, which no method can serve. (b) Requests that match no target. The curves of the fixed window gate (rings) and the elapsed-time gate nearly coincide. The counts are software outputs and not delivered doses.")


def mycodo():
    """Requests of the Mycodo dosing function in the primary cases and on the recorded clock (script 104)."""
    cases = {(r["scenario"], r["arm"]): r["case_id"] for r in rows("cases.csv", MYCODO)
             if (r["phase"], r["verification_phase"], r["invocation_pattern"]) == ("10", "0", "nominal")}
    recorded = {r["arm"]: r for r in rows("recorded_clock.csv", MYCODO)}

    def events(name, case):
        with gzip.open(MYCODO / name, "rt", newline="") as handle:
            return [r for r in csv.DictReader(handle) if r["case_id"] == case]

    looks = [("healthy15", "direct", "Healthy sensor"), ("stopped", "withhold", "Later readings withheld"),
             ("stopped", "verification", "Verification, 360~s"), ("stopped", "verification_short", "Verification, 299~s"),
             ("stopped", "origin", "Original time, 360~s"), ("stopped", "origin_short", "Original time, 299~s")]
    end, W, x1, W1, step = 700, 6.4, 7.6, 3.2, 0.52

    def X(v):
        return W * v / end

    def B(v):
        return x1 + W1 * v / 125

    y0, bottom = 0, -step * 5 - 0.3
    s = ["% results/mycodo_study/controller/{cases,requests,publications,recorded_clock}"]
    s.append("\\node[font=\\footnotesize,anchor=south west] at (-0.1,0.3) {(a) Requests after the first reading};")
    s.append(f"\\node[font=\\footnotesize,anchor=south west] at ({x1 - 0.1:.2f},0.3) {{(b) Requests with an old reading}};")
    s.append(f"\\draw[gray,densely dashed] ({X(360):.3f},0.3)--({X(360):.3f},{bottom:.2f});")
    s.append(f"\\draw ({x1:.2f},0.25)--({x1:.2f},{bottom:.2f});")
    for i, (scenario, arm, label) in enumerate(looks):
        y = y0 - step * i
        case = cases[scenario, arm]
        s.append(f"\\node[font=\\footnotesize,anchor=east] at (-0.2,{y:.2f}) {{{label}}};")
        s.append(f"\\draw[gray!45] (0,{y:.2f})--({W:.2f},{y:.2f});")
        if scenario == "healthy15":
            stored = range(0, end + 1, 15)
        elif arm == "withhold":
            stored = [0]
        else:
            stored = sorted({float(r["timestamp"]) for r in events("publications.csv.gz", case)})
        s += [f"\\draw[figblue,thick] ({X(v):.3f},{y - 0.09:.2f})--({X(v):.3f},{y + 0.09:.2f});" for v in stored]
        seen = set()
        for r in events("requests.csv.gz", case):
            if r["allowed"] != "True" or float(r["time"]) > end:
                continue
            if float(r["source_age"]) > 360:
                mark = "cross out,draw=figred,very thick,inner sep=2.1pt"
            elif r["raw_id"] in seen:
                mark = "circle,draw=figpurple,fill=white,thick,inner sep=1.9pt"
            else:
                mark = "circle,draw=figpurple,fill=figpurple,inner sep=1.9pt"
            seen.add(r["raw_id"])
            s.append(f"\\node[{mark}] at ({X(float(r['time'])):.3f},{y:.2f}) {{}};")
        n, total = int(recorded[arm]["source_age_over_360"]), int(recorded[arm]["requests_in_horizon"])
        if n:
            s.append(f"\\fill[figred] ({x1:.2f},{y - 0.14:.2f}) rectangle ({B(n):.3f},{y + 0.14:.2f});")
        s.append(f"\\node[font=\\scriptsize,anchor=west] at ({B(n) + 0.05:.3f},{y:.2f}) {{{n} of {num(total)}}};")
    s.append(f"\\draw (0,{bottom:.2f})--({W:.2f},{bottom:.2f});")
    for v in range(0, end, 120):
        s.append(f"\\draw ({X(v):.3f},{bottom:.2f})--++(0,-0.07) node[below,font=\\scriptsize] {{{v}}};")
    s.append(f"\\node[font=\\footnotesize] at ({W / 2:.2f},{bottom - 0.65:.2f}) {{Time (s)}};")
    key = bottom - 1.15
    s.append(f"\\draw[figblue,thick] (-2.9,{key - 0.09:.2f})--(-2.9,{key + 0.09:.2f}) node[midway,anchor=west,font=\\footnotesize,black] {{Stored time}};")
    for x, mark, text in ((-0.55, "circle,draw=figpurple,fill=figpurple,inner sep=1.9pt", "Request, new reading"),
                          (3.25, "circle,draw=figpurple,fill=white,thick,inner sep=1.9pt", "Request, reused reading"),
                          (7.45, "cross out,draw=figred,very thick,inner sep=2.1pt", "Request, reading older than 360~s")):
        s.append(f"\\node[{mark}] at ({x:.2f},{key:.2f}) {{}};\\node[font=\\footnotesize,anchor=west] at ({x + 0.1:.2f},{key:.2f}) {{{text}}};")
    return wrap("mycodo", "\n".join(s),
                "The dosing function of Mycodo in simulated time with an imposed demand. (a) Requests in the first 700~s. The healthy sensor is read every 15~s, and the other rows use only the reading at time zero. The labels give the age limit, which is 360~s in the first two rows. (b) Requests that use a reading older than 360~s when the same policies run on our 121,244 recorded timestamps. The first row then uses every reading directly.")


def solver():
    """Solver times on the restricted-region problems (script 95); supplement only."""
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
        s.append(f"\\node[font=\\footnotesize] at ({x0 + PW / 2:.2f},{PH + 0.22:.2f}) {{$(p,q,a)=({cfg[0]},{cfg[1]},{cfg[2]})$}};")
        for e in range(-4, 2):
            s.append(f"\\draw[gray!40] ({x0:.2f},{y(10 ** e):.2f}) -- ({x0 + PW:.2f},{y(10 ** e):.2f});")
            if i == 0:
                s.append(f"\\node[font=\\scriptsize,anchor=east] at ({x0 - 0.03:.2f},{y(10 ** e):.2f}) {{$10^{{{e}}}$}};")
        for col, style in (("windowgate_s", "draw=figpurple,fill=figpurple"), ("milp_s", "draw=figorange,fill=white,thick")):
            med = []
            for k, n in enumerate(ns):
                xs = x0 + PW * (k + 0.5) / len(ns)
                vals = sorted(float(r[col]) for r in data if (r["p"], r["q"], r["age"]) == cfg and int(r["N"]) == n)
                assert len(vals) == 3, (cfg, n)
                for v in vals:
                    s.append(f"\\draw[{style}] ({xs:.2f},{y(v):.3f}) circle (1.4pt);")
                med.append((xs, y(vals[1])))
                if col == "windowgate_s":
                    s.append(f"\\node[font=\\scriptsize] at ({xs:.2f},-0.2) {{{n}}};")
            s.append("\\draw[thick," + ("figorange,dashed" if col == "milp_s" else "figpurple") + "] " + " -- ".join(f"({a:.2f},{b:.3f})" for a, b in med) + ";")
        s.append(f"\\node[font=\\footnotesize] at ({x0 + PW / 2:.2f},-0.55) {{targets $N$}};")
    s.append(f"\\node[font=\\footnotesize,rotate=90] at (-1.05,{PH / 2}) {{Time (s)}};")
    s.append(f"\\draw[figpurple,fill=figpurple] (0.3,{PH + 0.75:.2f}) circle (1.4pt) node[font=\\footnotesize,anchor=west,black] {{\\ \\textsc{{WindowGate}}, earlier version}};")
    s.append(f"\\draw[figorange,thick,fill=white] (5.3,{PH + 0.75:.2f}) circle (1.4pt) node[font=\\footnotesize,anchor=west,black] {{\\ integer program (model construction and all solves)}};")
    return wrap("solver", "\n".join(s),
                "Times of the earlier version of \\textsc{WindowGate} and of the integer program on the feasible problems with several request blocks, for windows of eight ticks under the finite-horizon contract. Each mark is one of three repetitions and the lines join the medians. The horizon grows with $N$ and differs between the settings, so the panels are not comparisons at equal size. The problems are designed instances and the integer program is one encoding in one solver.").replace("[!tbp]", "[!htbp]")


def wrap(slug, body, caption):
    # shrink only if wider than the text block
    return ("\\begin{figure}[!tbp]\n\\centering\n\\resizebox{\\ifdim\\width>\\linewidth\\linewidth\\else\\width\\fi}{!}{%\n"
            "\\sffamily" + COLORS + "\\begin{tikzpicture}[>=Stealth]\n" + body +
            "\n\\end{tikzpicture}}\n\\caption{" + caption + "}\n\\label{fig:" + slug + "}\n\\end{figure}\n")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = {"fig-timing": timing(), "fig-region": region(), "fig-windows": windows(),
            "fig-staircase": staircase(), "fig-interface": interface(), "fig-clock": clock(),
            "fig-solver": solver(), "fig-runtime": runtime(), "fig-scaling": scaling(), "fig-share": share(), "fig-mycodo": mycodo()}
    for name, text in made.items():
        (OUT / f"{name}.tex").write_text(text)
        print(name, len(text))


if __name__ == "__main__":
    main()
