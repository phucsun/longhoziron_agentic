# Bản tham chiếu do Codex (lượt 37) viết độc lập từ đặc tả, chép nguyên văn. Không sửa.
from fractions import Fraction

def ref(prior, reads, g):
    zero, one = Fraction(0), Fraction(1)
    n = len(prior) - 1
    posterior = [zero] * (n + 1)
    readable = zero
    evidence = zero
    reads = list(reads)
    g = Fraction(g)

    for L, p in enumerate(prior):  # L == n represents absence
        for G in (0, 1):
            mass = Fraction(p) * (g if G else one - g)
            for A, a, f, Y in reads:
                a, f = Fraction(a), Fraction(f)
                for j in A:
                    r = a if G and L == j else f
                    mass *= r if j in Y else one - r
            posterior[L] += mass
            evidence += mass
            if G:
                readable += mass

    if not evidence:
        return None
    return ([p / evidence for p in posterior],
            readable / evidence,
            evidence)
