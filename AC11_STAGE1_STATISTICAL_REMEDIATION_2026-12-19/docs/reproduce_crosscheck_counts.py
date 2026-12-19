"""Independent read-only cross-check of eligibility aggregate counts. No RNG."""
import ast, json, os, collections

# Repository-relative paths with optional environment overrides.
# The script lives at <repo>/AC11_STAGE1_STATISTICAL_REMEDIATION_2026-12-19/docs/.
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO_ROOT = os.path.dirname(os.path.dirname(_HERE))
SRC = os.environ.get(
    "AC11_STAGE1_V2_PACKAGE",
    os.path.join(_REPO_ROOT, "AC11_STAGE8_FINAL_TEST_CORRECTION_V2_2026-12-19"),
)
BASE = os.environ.get(
    "AC11_PRIMARY_EVIDENCE",
    os.path.join(_REPO_ROOT, "AC11_PASS_RECOVERY_AUDIT_PACKAGE", "C_statistical_evidence"),
)

# Parse DGP_SIZE_VALID_CI by AST (no execution of candidate code).
src = open(SRC + r"\corrected_candidate\ac11_inventory.py", encoding="utf-8").read()
tree = ast.parse(src)
assign = next(n for n in tree.body if isinstance(n, ast.Assign)
              and any(getattr(t, "id", "") == "DGP_SIZE_VALID_CI" for t in n.targets))
table = ast.literal_eval(assign.value)

BRIDGE = {
    "block_bootstrap_studentized": "block_bootstrap",
    "stationary_bootstrap_studentized": "stationary_bootstrap",
    "wild_bootstrap_studentized_rademacher": "wild_bootstrap_rademacher",
    "wild_bootstrap_studentized_mammen": "wild_bootstrap_mammen",
    "dependent_wild_bootstrap_studentized_rademacher": "dependent_wild_bootstrap_rademacher",
    "dependent_wild_bootstrap_studentized_mammen": "dependent_wild_bootstrap_mammen",
    "block_wild_bootstrap_studentized_rademacher": "block_wild_bootstrap_rademacher",
    "block_wild_bootstrap_studentized_mammen": "block_wild_bootstrap_mammen",
    "subsampling_studentized": "subsampling_regression",
}
tot = mismatch = disagree = size_disagree = missing = 0
by_beta = collections.Counter()
examples = []
for (dgp, kind, beta), methods in table.items():
    fname = f"dgp_{dgp}.json" if beta == 0.0 else f"dgp_{dgp}_beta1_{beta:.1f}.json"
    docs = {}
    for s in ("validation_A", "validation_B"):
        p = os.path.join(BASE, s, fname)
        if not os.path.exists(p):
            missing += 1
            docs[s] = None
        else:
            docs[s] = json.load(open(p, encoding="utf-8"))
    for m in methods:
        tot += 1
        vm = BRIDGE.get(m, m)
        ra = docs["validation_A"] and docs["validation_A"]["methods"].get(vm)
        rb = docs["validation_B"] and docs["validation_B"]["methods"].get(vm)
        if ra is None or rb is None:
            missing += 1
            continue
        pa, pb = bool(ra["pass_primary"]), bool(rb["pass_primary"])
        if not pa or not pb:
            mismatch += 1
            by_beta[str(beta)] += 1
        if pa != pb:
            disagree += 1
            examples.append((dgp, beta, m, pa, pb))
        if bool(ra["size_valid"]) != bool(rb["size_valid"]):
            size_disagree += 1

print("total entries:", tot)
print("mismatch (either series pass_primary=false):", mismatch)
print("by beta:", dict(by_beta))
print("A/B pass_primary disagreements:", disagree)
print("A/B size_valid disagreements:", size_disagree)
print("missing primary files/records:", missing)
print("first 6 A/B disagreements:", examples[:6])
