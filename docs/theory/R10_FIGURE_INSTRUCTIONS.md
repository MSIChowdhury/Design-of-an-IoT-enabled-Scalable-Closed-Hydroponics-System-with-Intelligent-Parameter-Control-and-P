# R10 figure and table instructions — no graphics generated

All paths below are relative to the repository. These are instructions for a
later authorized manuscript/figure revision. The current images and their
generators remain unchanged. Keep the main paper compact by replacing the
existing comparison rather than adding many new panels.

## Figure 9: fair recorded-clock comparison

Use `results/isa_review_r10/comparison/arm_summary.csv`, filtering
`clock=recorded`.
Use `allowance_s` on the x-axis and include all five `arm` values. Suggested
two aligned panels: overall service `100*share` and unmatched requests `extra`.
Show 16,32,48,64,96,128 s, without dropping unfavorable settings. The fixed and
elapsed curves nearly coincide, so use distinct markers and a small table of
counts rather than hiding one behind the other. Do not use a broken axis that
conceals 1,201 extras at 16 s.

At 64 s annotate both strongest policies as 2,136/2,790, 76.56%, 13 extras.
The old time-compiled policy is 1,074 served/83 extras and index-compiled is
128/1,524. The output selector is 251/0 and has different intervention rights.
Use labels describing the five policies, not “optimal” or “feedback benefit.”

An inset or compact table may show sample coverage: 2,155 covered, 635 without
a sample, 19 covered misses. If a conditional service panel is retained, use
`service_given_sample` and label it “service among sample-covered targets,”
not “fraction of feasible targets.” The legacy column `reachable` means
sample-covered in this output and should not be used as an axis label.

Caption must state existing 121,244 timestamps, sustained demand imposed in
software, P=32/L=600/A=64 s, inclusive fixed acceptance windows, 2,790 targets,
one-to-one matching and no physical dosing validation. State that the two
primary served-target sets agree, while request times need not. Link the
saved paired table for exact differences rather than claiming universal
fixed-policy dominance.

Files: `feedback_fixed_pairs.csv`, `target_records.csv.gz` and
`request_events.csv.gz` support any target-level illustration. A useful optional
trace compares a 16 s deadline with a later held-source request; choose and
record an actual saved target ID, show the deadline, acceptance and expiry,
and label it an illustrative case rather than a representative average.

## Figure 8 / supplement: exact source-age sensitivity

Use `results/isa_review_r10/exact_share/exact_probabilities.csv`: `age`,
`width`, `percent`, `numerator`, `denominator`, `status`. There are 104 exact
cells, all resolved. Replace the Monte Carlo-only impression with exact
curves or an age-by-width heatmap and optionally retain R9 Monte Carlo markers
from `monte_carlo_comparison.csv`. Exact values have no sampling confidence
interval; any Wilson intervals belong only to the 1,000-draw estimates and
are pointwise, correlated across cells, not simultaneous evidence.

Highlight width 4: 100% at age 5 and 1.4527065% at age 6. Width 8/age 6 is
62.3613812%; width 1/age 4 is 31.8965084%. Include a small logarithmic inset or
table for width 1/age 6, 113,993/31,381,059,609 = 0.0003632541%, instead of
rendering its zero Monte Carlo count as impossibility. Distinguish exact zero
from positive-but-small probabilities.

Caption must name p=2, q=4, N=12, G=8, independent uniform gap increments 0..8,
permanent-quiescence contract, ordered separated window starts and integer
tick units. The denominator counts gap sequences; the initial translation
does not change feasibility. Reference the rounding proof only for this
generator, not arbitrary overlapping windows of width q.

## Equation 19 coverage: preferably a supplement table

Use `results/isa_review_r10/elapsed/recorded_coverage_summary.csv` and
`recorded_coverage_categories.csv`. A table by allowance showing certified,
served-certified, uncertified and served-uncertified is sufficient. If a
graphic is wanted, use a stacked count panel with separate certified-served,
uncertified-served and unserved groups. At 64 s these are 1,918, 217 and 654
across 2,789 transitions. Show the separately served first target outside this
denominator. Do not combine that count with 2,790-target rates silently.

Optional disjoint reason panel at 64 s: 654 previous-target-unserved (105 current
successes), 217 failed inequalities (112 successes), 0 missing endpoint coverage.
Failure flags overlap; never stack their raw totals as a partition. Label
uncertified as “outside sufficient conditions,” not infeasible. Note the
retrospective local maximum-gap calculation and whole-log maximum 32,295 s.
The nominal 16 s control serves all 2,128 targets despite zero certificates,
which demonstrates that the condition is not necessary.

## Proposed architecture illustration, not a deployment diagram

One simple left-to-right drawing would show sensor updates entering a
configurable measurement proxy, then a legacy controller's retained source,
persistence and cooldown, then its request output. Mark the proxy's only
actuation as accept/withhold. Draw firmware and request output outside its
authority. Expiry is a known controller semantic; do not imply the proxy can
reset it directly. The elapsed gate maintains a software mirror from times
and its own acceptance choices, not measured pump feedback. Fixed acceptance
is an alternative proxy policy.

Caption: “Proposed acceptance-only architecture; software model demonstrated
using recorded timestamps, not installed in the NFT deployment.” Do not draw
an actual actuator feedback arrow, volume sensor or crop-response loop absent
from the data. This can replace an existing schematic or be described in text
to avoid adding pages.

## Existing Figure 7 and verification table

Rename the nonmemoized comparator “depth-first search without memoization.”
Keep forward-only irreversible greedy separate. A caption must explain that
DFS changes storage/state merging as well as traversal, so this is not a pure
backward-pass ablation. Keep easy-case wins and recorded timeouts.

For the MILP table use the saved reconciliation CSV: 312 case instances/312 calls,
192/576 and 81/81. Footnote 585 case instances excluding timing repeats versus
969 solver calls. Do not repeat a timing count as a new feasibility sample.
State the N=32/N=64 feasible-case shortfalls when displaying scaling results.

## Final rendering checks for the later editor

Keep symbols and tick/second units consistent; source validity is inclusive
through age a. Check denominator labels, overlapping markers, rare positive
probabilities, readable legends and grayscale distinction. Confirm actual
page counts and bibliography rendering after the future build. No build,
image generation or pagination change is part of this R10 result package.
