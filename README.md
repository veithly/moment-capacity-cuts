# Moment capacity cuts

A solver-independent lower bound for scheduling or assignment problems. You
need a fixed number of integer-valued jobs, their total is prescribed, each
distinct value has a common capacity. The inputs may be negative or large.

The maximum sum is obtained by filling the largest values first. Its certificate
uses the smallest selected value t: each job contributes at most t plus its
positive excess over t. Each excess can be charged only up to the capacity.
Negate for a lower cut. A cardinality obstruction is returned separately.
No cut means only that the first moment is consistent, not that an allocation
exists.

    >>> from moment_capacity import Spectrum, verify
    >>> values = [1, 2, 7, 8]
    >>> cert = Spectrum(values).cut(count=3, total=19, cap=1)
    >>> verify(values, 3, 19, 1, cert)
    True
    >>> Spectrum(values).least_uncut(3, 19)
    2

Preprocess n distinct values in O(n log n), then O(1) arithmetic operations per
cut, O(log(count+1)) for the first uncut capacity. Verification uses one
unsorted pass over distinct values. Run under Python 3.10 or later:

    python -m unittest
    python -m doctest README.md moment_capacity.py
