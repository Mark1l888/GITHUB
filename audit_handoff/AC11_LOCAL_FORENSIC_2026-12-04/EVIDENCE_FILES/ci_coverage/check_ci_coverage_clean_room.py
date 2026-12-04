import json, os

base = 'D:/ft_userdata/research_staging/HYBRID_AUTONOMOUS_AC_TO_AD_AE_20261125/AC/results/validation_A'

files_with_ci = []
files_without_ci = []
ci_methods_summary = {}

for fname in sorted(os.listdir(base)):
    if not (fname.startswith('dgp_AC-') and fname.endswith('.json')):
        continue
    with open(os.path.join(base, fname)) as f:
        d = json.load(f)
    methods = d.get('methods', {})
    ci_methods = [m for m, v in methods.items() if isinstance(v, dict) and 'ci_coverage' in v]
    if ci_methods:
        files_with_ci.append(fname)
        ci_methods_summary[fname] = ci_methods
    else:
        files_without_ci.append(fname)

print(f'Files with ci_coverage: {len(files_with_ci)}')
for f, methods in ci_methods_summary.items():
    print(f'  {f}: {methods}')
print(f'Files without ci_coverage: {len(files_without_ci)}')
