"""Exact first-moment capacity cuts for finite integer assignments."""

from dataclasses import dataclass
from itertools import accumulate


@dataclass(frozen=True)
class Cut:
    """A contradiction to count, lower bound, or upper bound."""

    sense: str
    threshold: int | None
    actual: int
    limit: int


class Spectrum:
    """Admissible integer values with a common multiplicity cap.

    >>> Spectrum([1, 2, 7, 8]).cut(3, 19, 1)
    Cut(sense='upper', threshold=2, actual=19, limit=17)
    >>> Spectrum([1, 2, 7, 8]).least_uncut(3, 19)
    2
    """

    def __init__(self, values):
        self.values = tuple(sorted(set(values)))
        if any(type(v) is not int for v in self.values):
            raise TypeError('integer values required')
        self.prefix = tuple(accumulate(self.values, initial=0))

    def cut(self, count: int, total: int, cap: int) -> Cut | None:
        """Return a checkable obstruction, or None if moments permit the input.

        None is not an existence claim: gaps inside the sum interval may persist.
        """
        if any(type(v) is not int for v in (count, total, cap)):
            raise TypeError('integer parameters required')
        if min(count, cap) < 0:
            raise ValueError('count and cap must be nonnegative')
        n = len(self.values)
        if count > n * cap:
            return Cut('count', None, count, n * cap)
        if not count:
            return None if not total else Cut('zero', None, total, 0)
        r = (count - 1) // cap
        copies = count - cap * r
        lower = cap * self.prefix[r] + copies * self.values[r]
        upper = cap * (self.prefix[n] - self.prefix[n-r]) + copies * self.values[n-1-r]
        if total < lower:
            return Cut('lower', self.values[r], total, lower)
        if total > upper:
            return Cut('upper', self.values[n-1-r], total, upper)
        return None

    def least_uncut(self, count: int, total: int) -> int | None:
        """Smallest cap surviving both sharp moment bounds, if one exists."""
        if self.cut(count, total, count) is not None:
            return None
        lo, hi = 0, count
        while lo < hi:
            mid = (lo + hi) // 2
            if self.cut(count, total, mid) is None:
                hi = mid
            else:
                lo = mid + 1
        return lo


def verify(values, count: int, total: int, cap: int, cert: Cut) -> bool:
    """Replay a cut by the pointwise hinge inequality, without sorting."""
    z = set(values)
    if any(type(x) is not int for x in (*z, count, total, cap)):
        return False
    if min(count, cap) < 0:
        return False
    if cert.sense == 'count':
        return cert == Cut('count', None, count, len(z) * cap) and count > cert.limit
    if cert.sense == 'zero':
        return cert == Cut('zero', None, total, 0) and count == 0 and total != 0
    t = cert.threshold
    if type(t) is not int or cert.actual != total:
        return False
    if cert.sense == 'upper':
        h = count * t + cap * sum(max(v-t, 0) for v in z)
        return cert.limit == h and total > h
    if cert.sense == 'lower':
        h = count * t - cap * sum(max(t-v, 0) for v in z)
        return cert.limit == h and total < h
    return False
