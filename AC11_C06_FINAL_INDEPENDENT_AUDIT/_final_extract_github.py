import zipfile, shutil
from pathlib import Path
src = Path(r'D:\ft_userdata\GITHUB\AC11_C06_FINAL_INDEPENDENT_AUDIT\AC11_C06_SANDWICH_CORRECTION_PACKAGE.zip')
dst = Path(r'C:\Users\HYBRID_Research\AppData\Local\Temp\opencode\ac11_github_final')
if dst.exists():
    shutil.rmtree(dst)
dst.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(src) as z:
    z.extractall(dst)
print("Extracted to:", dst)
