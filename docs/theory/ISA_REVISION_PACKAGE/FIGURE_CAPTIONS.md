# Optional Mycodo figures: captions and extraction instructions

Prepared 2026-12-22 from completed saved results. **No figure was rendered or
edited.** M1, S-M1 and S-M2 are working aliases, not manuscript figure numbers.
Prefer one compact M1 in the engineering case and the other two in the
supplement, if the authors later authorize integration. None replaces the
existing R11 figures. This file refines the saved
[MYCODO_FIGURE_INSTRUCTIONS.md](../MYCODO_FIGURE_INSTRUCTIONS.md).

Full file paths below are repository-relative; abbreviated `controller/` and
`support/` paths are relative to `results/mycodo_study/`. Use only that full-run
directory, not either development smoke. Values to milliseconds
are rounded from saved floating-point fields. Source-backed function execution
is not a full installed-stack evaluation, physical dosing experiment or proof
that this interface is mandatory in a deployment.

## M1 — Main-text candidate: acquisition age versus publication age

**Proposed caption**

> **Acquisition age and publication age at a retained-reading interface.**
> The pinned Mycodo v8.20.3 pH dosing and Verification functions execute with
> adapted framework services, clocks, storage and output calls. Dosing has a
> 300 s period and 360 s row-age limit unless marked 299 s; Verification has
> a 60 s period and 360 s input-age limit. Loops execute 1 ms after their
> nominal slots, with dosing phase 10 s and Verification phase 0. (a) One
> acquisition at 0 s yields direct requests at 10.001 and 310.001 s.
> Verification republishes it six times and permits another request at
> 610.001 s: its selected row is 310 s old, but its acquisition is 610.001 s
> old. Shortening row age to 299 s still permits two requests from that
> acquisition. Preserving acquisition timestamps with age 299 s permits one
> request in this example. Once-per-acquisition output inhibition also admits
> one, but uses additional output authority; blocked attempts are marked
> separately. (b) With new equal-valued acquisitions every 15 s, all six
> non-withholding policies produce six requests through 1,800 s using distinct
> acquisitions. These are software request counts, not measured doses or
> evidence of chemical harm.

**Layout and extraction**

Use a 0–700 s event timeline in panel (a), with full-horizon counts beside
each row. Show acquisitions, publications and requests with distinct markers;
connect requests to their original acquisition. Distinguish acquisition age
from stored-row age in labels. Panel (b) can be a compact count/control strip
rather than a second full timeline. Withholding must remain visible as an
exposure probe that suppresses healthy updates, not a fault detector.

Join `controller/cases.csv` to `controller/requests.csv.gz` and
`controller/publications.csv.gz` on `case_id`; restrict `phase=10`,
`verification_phase=0`, `invocation_pattern=nominal`. Use `scenario=stopped`
and `scenario=healthy15` separately. Request fields: `time`, `allowed`,
`raw_id`, `raw_time`, `timestamp`, `source_age`, `stored_age`. Publication
fields: `publication_time`, `timestamp`, `raw_id`, `raw_time`. Count only
`allowed=True` as admitted requests.

| Policy label | Saved arm | Stopped case | Stopped admitted times (s) | Healthy case | Healthy count through 1,800 s |
|---|---|---|---|---|---:|
| Direct | `direct` | `grid_0672` | 10.001, 310.001 | `grid_0042` | 6 |
| Withhold later updates | `withhold` | `grid_0673` | 10.001, 310.001 | `grid_0043` | 2 |
| Verification, age 360 | `verification` | `grid_0674` | 10.001, 310.001, 610.001 | `grid_0044` | 6 |
| Verification, age 299 | `verification_short` | `grid_0675` | 10.001, 310.001 | `grid_0045` | 6 |
| Preserve origin, age 360 | `origin` | `grid_0676` | 10.001, 310.001 | `grid_0046` | 6 |
| Preserve origin, age 299 | `origin_short` | `grid_0677` | 10.001 | `grid_0047` | 6 |
| Once per acquisition | `once_per_raw` | `grid_0678` | 10.001 | `grid_0048` | 6 |

In `grid_0674`, publications occur at 0.001, 60.001, 120.001, 180.001,
240.001 and 300.001 s; every one refers to `A:0`. For origin preservation,
the same six publication events retain timestamp 0 and upsert one stored row.
At 310.001 s, shorter-age Verification uses the row published at 300.001 s,
whose stored age is 10 s. The output-inhibition arm blocks the later attempts
at 310.001 and 610.001 s. Healthy non-withholding requests have maximum original
age 10.001 s, so equal numerical values alone do not imply repeated acquisition.

No later requests occur in these stopped cases through 3,000 s. Healthy inputs
cease at 1,800 s and have tail requests; do not infer healthy quiescence from
the six-request counts. Also keep the late-invocation counterexample beside
any configuration advice: age 299 s is not a universal one-use guarantee
when actual request opportunities can be closer than 300 s.

## S-M1 — Supplement candidate: original-source reuse on recorded arrivals

**Proposed caption**

> **Stored-row freshness does not by itself enforce original-source
> freshness.** Seven function-level policies use the same 121,244 recorded
> NFT arrival times over 2,544,419 s, with imposed pH value 5 for both inputs;
> measured pH values are not used. Dosing and Verification clocks use the
> phases and invocation offsets of M1. (a) Repeated admitted requests are
> counted separately by original acquisition and stored-row identity, as
> requests after the first use of each identity. (b) Requests whose original
> age exceeds the stated 360 s contract are shown with total request counts
> retained. Verification with a 299 s row-age limit has zero stored-row repeats
> but 119 original-source repeats and 99 requests older than 360 s. Timestamp
> preservation with age 299 s has none of these in this scenario. The
> once-per-acquisition arm uses output-level authority. No required target
> schedule is imposed, so these totals are neither service rates nor measured
> dosing benefits. Post-horizon requests are reported separately.

**Layout and extraction**

Use aligned horizontal bars for raw versus row reuse and age-budget counts.
Print the total admitted count rather than making smaller totals look
inherently favorable. Include all seven policies; withholding is the negative
control for indiscriminate suppression. Maximum original age and tail count
can appear in an adjacent table rather than an additional graphic.

Data: `results/mycodo_study/controller/recorded_clock.csv`. Columns are
`requests_in_horizon`, `repeated_raw_requests`, `repeated_stored_requests`,
`source_age_over_360`, `max_source_age`, `pending_after_horizon`. Use the saved
arm labels mapped in M1.

| Arm | In-horizon requests | Raw repeats | Row repeats | Original age >360 s | Maximum original age (s) | Tail requests |
|---|---:|---:|---:|---:|---:|---:|
| `direct` | 6,721 | 30 | 30 | 0 | 354.001 | 1 |
| `withhold` | 2 | 1 | 1 | 0 | 310.001 | 0 |
| `verification` | 6,835 | 141 | 22 | 121 | 665.001 | 2 |
| `verification_short` | 6,813 | 119 | 0 | 99 | 609.001 | 2 |
| `origin` | 6,714 | 20 | 20 | 0 | 354.001 | 1 |
| `origin_short` | 6,684 | 0 | 0 | 0 | 296.001 | 1 |
| `once_per_raw` | 6,694 | 0 | 0 | 0 | 309.001 | 1 |

Repeats are summed `count(identity)-1` over identities used more than once,
restricted to admitted in-horizon requests. They are not faulty-sensor counts,
duplicate database-record counts or proportions of the 121,244 arrivals.
Do not add tail requests to any in-horizon numerator. Timestamp-preserving
Verification has its own acquisition/publication opportunities and need not
match the direct policy's total. A once-per-source rule does not guarantee
freshness on the first use of that source in general.

## S-M2 — Supplement candidate: source phase and imposed freshness

**Proposed caption**

> **Feasibility of one isolated request under a stated freshness ceiling.**
> In the ideal source-preserving, fixed-opportunity model, decisions occur
> at 300, 600, 900, 1,200, 1,500 and 1,800 s and only the 600 s request is
> desired. With common source age 360 s, an available source must have age
> `60 < delta <= 300` at the desired opportunity and meet the imposed
> freshness ceiling. The right endpoint is included because a source
> timestamped exactly at the preceding query is excluded from that query.
> The 96 displayed cells cross 16 acquisition interval/phase pairs with six
> freshness ceilings; feasible cells show the minimum eligible source age.
> All ceilings at most 60 s are infeasible, but a ceiling above 60 s is
> insufficient unless a source exists at the required phase. This is a
> conditional timing-design calculation, not a deployed freshness requirement,
> a full Mycodo-stack phase diagram or the manuscript's cooldown model.

**Layout and extraction**

Use a categorical heatmap, without interpolation, from
`results/mycodo_study/support/isolated_service.csv`. Primary panel:
`age_s=360`. Rows are the 16 `(interval_s,phase_s)` pairs grouped by acquisition
interval 15, 60, 300 and 600 s. Columns are
`imposed_freshness_s={30,60,61,75,300,360}`. Fill from `feasible`; annotate
feasible cells with `minimum_source_age_s`. Separate optional facets for
`age_s=299` and `300` show all 288 saved cells. The aggregate 159/288 feasible
cells is a designed-grid count, not a deployment probability.

| Interval / phase (s) | Freshness ceiling (s) | Feasible | Minimum source age (s) |
|---|---:|---|---:|
| 15 / 0 | 60 | No | — |
| 15 / 0 | 61 | No | — |
| 15 / 0 | 75 | Yes | 75 |
| 15 / 14 | 61 | Yes | 61 |
| 60 / 0 | 75 | No | — |
| 60 / 0 | 300 | Yes | 120 |
| 300 / 0 | 300 | Yes | 300 |
| 300 / 299 | 360 | No | — |
| 600 / 300 | 300 | Yes | 300 |

Keep the negative cells at 60 s and the healthy 15 s acquisition rows visible.
The latter do not assert that healthy acquisition always creates a restriction:
the obstruction here arises from the deliberately imposed isolated target and
freshness contract. Mark open/closed endpoints accurately and do not recommend
older measurements in general. Finite-horizon versus supplied-tail assumptions
come from [MYCODO_FIXED_OPPORTUNITY.md](../MYCODO_FIXED_OPPORTUNITY.md).

## Shared implementation and disclosure notes for later integration

Keep an implementation caveat adjacent to M1/S-M1, not hidden by their captions:
in the pinned release, a missing-row result `[None,None]` can reach a dosing
comparison and raise `TypeError`. The harness records that behavior and follows
the inspected outer wrapper's continuation. Request suppression after expiry
is therefore not evidence of a graceful missing-data path. For the seven
recorded-clock arms in table order, `controller_exceptions` is
1,764 / 8,484 / 1,649 / 1,671 / 1,771 / 1,801 / 1,649, including the observation
tail. Detailed events are in `controller/controller_errors.csv.gz`.

The primary phases avoid simultaneous Verification/dosing publication. In
aligned phases, a new row at exact query time is excluded, while an older
origin timestamp may already be visible; do not transfer the primary contrast
to every phase without this event-order qualification. Real InfluxDB checks
support the declared query convention, not asynchronous application behavior.

These draft captions and layouts received AI assistance; no image generation
occurred. If adopted, record the actual tools and human verification used for
the final graphic. The current [Elsevier policy](https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals),
checked 2026-12-22, distinguishes explanatory-image caption disclosure from
methods disclosure for reproducible data visualizations. Complete the applicable
disclosure after the actual rendering workflow is known; do not preclaim that
the authors have verified an unmade figure. See
[AUTHOR_VERIFICATION.md](AUTHOR_VERIFICATION.md) for the tool inventory and
blank human signoff.
