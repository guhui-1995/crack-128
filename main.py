#!/usr/bin/env python3
"""Factor up to 128 integers below 2^62 into primes, fast, in pure Python.

Input (stdin, or /input/<id>.in files): line 1 is N, then N integers.
Output: N lines, each the prime factors in non-decreasing order,
separated by single spaces.

Method: trial division by small primes, deterministic Miller-Rabin for
64-bit integers, and Brent's variant of Pollard's rho with batched gcd.
Results are memoised across the batch.
"""
import sys
from math import gcd
from random import Random

def _sieve(limit=1000):
    flags = bytearray(b"\x01") * (limit + 1)
    flags[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if flags[i]:
            flags[i * i :: i] = b"\x00" * ((limit - i * i) // i + 1)
    return tuple(i for i, f in enumerate(flags) if f)


SMALL_PRIMES = _sieve()
# Deterministic Miller-Rabin bases for n < 3,317,044,064,679,887,385,961,981
# (covers every 64-bit integer).
MR_BASES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
_rng = Random(0xC0FFEE)
_cache = {}


def is_prime(n):
    if n < 2:
        return False
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in MR_BASES:
        if a % n == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def pollard_brent(n):
    """Return a non-trivial factor of composite n."""
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    while True:
        y = _rng.randrange(1, n)
        c = _rng.randrange(1, n)
        m = 128
        g = r = q = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                for _ in range(min(m, r - k)):
                    y = (y * y + c) % n
                    q = q * abs(x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(abs(x - ys), n)
        if g != n:
            return g
        # unlucky polynomial; retry with fresh constants


def _factor(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    d = pollard_brent(n)
    _factor(d, out)
    _factor(n // d, out)


def factor(n):
    if n in _cache:
        return _cache[n]
    out = []
    m = n
    for p in SMALL_PRIMES:
        while m % p == 0:
            out.append(p)
            m //= p
        if p * p > m:
            break
    if m > 1:
        _factor(m, out)
    out.sort()
    _cache[n] = out
    return out


def solve_text(text):
    nums = [int(t) for t in text.split()]
    if not nums:
        return ""
    n, values = nums[0], nums[1:]
    if len(values) < n:  # tolerate input without the leading count
        values = nums
        n = len(values)
    lines = [" ".join(map(str, factor(v))) for v in values[:n]]
    return "\n".join(lines) + ("\n" if lines else "")


def main():
    data = sys.stdin.read()
    if data.strip():
        sys.stdout.write(solve_text(data))
        return
    # File mode: /input/<id>.in -> /output/<id>.out
    import glob
    import os

    for path in sorted(glob.glob("/input/*.in")):
        with open(path) as fh:
            result = solve_text(fh.read())
        os.makedirs("/output", exist_ok=True)
        out_path = "/output/" + os.path.basename(path)[:-3] + ".out"
        with open(out_path, "w") as fh:
            fh.write(result)


if __name__ == "__main__":
    main()
