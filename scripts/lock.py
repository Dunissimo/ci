from pathlib import Path
import subprocess

root = Path(__file__).resolve().parents[1]
for project in ["Core/Core.csproj", "Web/Web.csproj", "Tests/Tests.csproj", "ApiTests/ApiTests.csproj"]:
    subprocess.run(["dotnet", "restore", project, "--use-lock-file"],
                   cwd=root, check=True)
print("Сохраните packages.lock.json и точную версию SDK в Git.")
