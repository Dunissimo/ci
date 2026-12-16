import hashlib
import json
import os
from pathlib import Path
import subprocess
import zipfile

out = Path("out")
out.mkdir(exist_ok=True)
commit = subprocess.check_output(
    ["git", "rev-parse", "HEAD"], text=True).strip()
release = {
    "commit": commit,
    "build": os.environ.get("BUILD_NUMBER", "local"),
    "requirements": "TZ-DELIVERY-v1",
}
subprocess.run([
    "dotnet", "publish", "Web/Web.csproj", "-c", "Release",
    "--no-build", "--no-restore", "-o", "out/publish"
], check=True)
Path("out/publish/release.json").write_text(
    json.dumps(release, ensure_ascii=False, indent=2), encoding="utf-8")
with zipfile.ZipFile("out/release.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for path in sorted(Path("out/publish").rglob("*")):
        if path.is_file():
            z.write(path, path.relative_to("out/publish"))
checksum = hashlib.sha256(Path("out/release.zip").read_bytes()).hexdigest()
release["zip_sha256"] = checksum
Path("out/manifest.json").write_text(
    json.dumps(release, ensure_ascii=False, indent=2), encoding="utf-8")
print(checksum)
