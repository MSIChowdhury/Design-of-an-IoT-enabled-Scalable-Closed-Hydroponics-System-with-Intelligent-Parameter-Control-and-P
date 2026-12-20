"""Maximum guaranteed exact-time service under the finite-horizon contract.

Regular ticks, empty state, sustained executable demand, p>=1 and inclusive
source expiry are required. A freeze's onset sample is excluded. The guarantee
is a minimum over histories, not a pointwise upper bound on adaptive gates.
"""
from aasvr.finite_age_windows import realize_requests
from aasvr.window_gate import _integer


def _terms(p, q, T, D, B, age):
    p, q, T, D, B, age = (
        _integer(value, name, lower) for value, name, lower in
        ((p, "p", 1), (q, "q", 1), (T, "T", 0), (D, "D", 1),
         (B, "B", 0), (age, "age", 0))
    )
    n = 0 if T < p else 1 + (T - p) // q
    d = (D + q - 1) // q
    rho = max(1, (p + 2 + q - 1) // q - 1)
    r = max(1, 1 + (age - p) // q)
    h = (age + 2 + q - 1) // q
    return p, q, B, n, d, r, max(d, B + rho, h)


def retention_count(p, q, T, D, B, age=0):
    """Return max_gate min_history retained count through inclusive tick T.

    Requests are restricted to p+j*q. This does not impose permanent
    quiescence: when B is smaller than the minimum nonfinal block size,
    the optimizer uses a terminal suffix and can request again after T.
    """
    _, _, B, n, d, r, period = _terms(p, q, T, D, B, age)
    if B == 0:
        return 0
    if B >= d:
        return n
    if B < r:
        return min(n, B)
    return B * (n // period) + min(n % period, B)


def retention_schedule(p, q, T, D, B, age=0):
    """Return an attaining (request ticks, inclusive acceptance intervals).

    The finite horizon is known to this construction. The returned gate is
    independent of sensor values and fault onset, so it attains its count on
    every sustained-demand history. Output size is linear in retained ticks.
    """
    p, q, B, n, d, r, period = _terms(p, q, T, D, B, age)
    if B == 0:
        indices = range(0)
    elif B >= d:
        indices = range(n)
    elif B < r:
        indices = range(max(0, n - B), n)
    else:
        indices = (j for start in range(0, n, period)
                   for j in range(start, min(start + B, n)))
    requests = [p + j * q for j in indices]
    intervals = realize_requests(p, q, T, requests, age)
    assert intervals is not None, "retention construction violates finite-age realizability"
    return requests, intervals
