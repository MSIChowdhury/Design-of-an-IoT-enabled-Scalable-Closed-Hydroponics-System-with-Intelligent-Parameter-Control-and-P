# R9 results: ablation, feasible share and the elapsed-time gate

Protocol: `R9_EVALUATION_PROTOCOL.md` (frozen in `2b011e7`; post hoc obstruction part added in a
later commit before it was run). Commands, in the project shell with `PYTHONPATH=src:.`:
`python scripts/98_isa_r9_evaluation.py` and `python scripts/99_isa_r9_obstruction.py`.
All checks declared in the protocol passed and no method disagreed with WindowGate.

| Question | Outcome |
|---|---|
| Is the backward pass needed for correct answers? | Yes. In the base setting the forward-only rule missed all 4,804 feasible problems with `a>=6` and 591 of 46,316 with `a<=5`. |
| Is WindowGate faster than backtracking? | **Not on random or feasible plans**: depth-first search was faster there. With an obstruction in a middle block it hit the 30 s limit on 6 of 48 problems; WindowGate stayed below 1.4 ms on every problem. This comparison is post hoc. |
| How often does the gate restrict a plan? | Base setting, `w=4`: 100% realizable to `a=5`, 1.6% at `a=6=p+q`. At `w=1`: 100% to `a=3`, 31.6% at `a=4`, 0% at `a=6`. The output selector serves every plan for `w>=q`. |
| Do the gates work on the recorded clock (64 s allowance, 2,790 targets, 2,155 reachable)? | Index-compiled 128 served / 1,524 extra; time-compiled 1,074 / 83; elapsed-time gate 2,136 / 13; output selector 251 / 0. |
| Weak point of the elapsed-time gate | With a 16 s allowance it serves 939 targets and issues 1,201 late requests; its bound needs about two sampling intervals. |

Limits: synthetic plans from one generator, declared sustained demand, one log, no delivered
dose. The time-compiled arm is a direct conversion and not a tuned design. The elapsed-time gate
opens one demand per target and does not serve targets inside one block. Its proposition and proof
are AI-assisted and await checking by the authors.
