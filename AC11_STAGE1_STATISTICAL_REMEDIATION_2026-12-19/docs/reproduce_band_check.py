import math
try:
    from scipy.stats import binom
    HAVE_SCIPY = True
except Exception as e:
    HAVE_SCIPY = False
    print("no scipy:", e)

N = 10000
LEVELS = (0.90, 0.95, 0.99)

def band_counts(l):
    hw = 1.96 * math.sqrt(l * (1.0 - l) / N)
    return math.ceil(N * (l - hw)), math.floor(N * (l + hw))

def acceptance(c, l):
    lo, hi = band_counts(l)
    if HAVE_SCIPY:
        return float(binom.cdf(hi, N, c) - binom.cdf(lo - 1, N, c))
    mu = N * c
    sd = math.sqrt(N * c * (1 - c))
    from statistics import NormalDist
    nd = NormalDist()
    return nd.cdf((hi + 0.5 - mu) / sd) - nd.cdf((lo - 0.5 - mu) / sd)

print("scipy:", HAVE_SCIPY)
for l in LEVELS:
    lo, hi = band_counts(l)
    print(f"nominal={l:.2f} band_counts=[{lo},{hi}] P(accept|exact nominal)={acceptance(l,l):.6f}")

print("\nF-07 idealized DeltaC = -2C/(B+1), B=2000:")
for l in LEVELS:
    dc = -2.0 * l / (2000 + 1)
    c = l + dc
    print(f"nominal={l:.2f} DeltaC={dc:.8f} hypothetical c={c:.8f} "
          f"P(accept|c)={acceptance(c,l):.6f} P(accept|nominal)={acceptance(l,l):.6f}")

print("\nMC band width in counts at each level:")
for l in LEVELS:
    lo, hi = band_counts(l)
    print(f"nominal={l:.2f} width_counts={hi-lo} halfwidth={1.96*math.sqrt(l*(1-l)/N):.9f}")
