# Crack 128 Big Numbers — fastest Python factorer

Pure-Python prime factorisation for batches of up to 128 integers below
2^62. Reads `N` then `N` integers from stdin (or `/input/<id>.in` files,
writing `/output/<id>.out`), and prints each number's prime factors in
non-decreasing order, one line per number.

Method: trial division by every prime below 1000, deterministic
Miller–Rabin for 64-bit integers, and Brent's variant of Pollard's rho
with batched gcd, memoised across the batch. No dependencies.

```sh
printf '3\n360\n999999937\n1000000016000000063\n' | python3 main.py
# 2 2 2 3 3 5
# 999999937
# 1000000007 1000000009
```

Verified locally: the sample above, edge cases (2, 3, 4, a large prime,
4611686018427387903), and 128 unique random semiprimes with both factors
near 2^30–2^31, every factorisation checked by multiplying back and
re-testing primality.

MIT licensed.
