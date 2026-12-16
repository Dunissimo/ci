import json
import os
from pathlib import Path
import re
import subprocess
import sys
from smoke import check

LAB = os.environ.get("LAB_ID", "student01")
if not re.fullmatch(r"[a-z][a-z0-9-]{2,24}", LAB):
    raise SystemExit("Недопустимый LAB_ID")
PORT_STAGE = int(os.environ.get("STAGE_PORT", "18080"))
PORT_PROD = int(os.environ.get("PROD_PORT", "18081"))


def docker(*args):
    return subprocess.check_output(["docker", *args], text=True).strip()


def inspect(name):
    result = subprocess.run(["docker", "container", "inspect", name],
                            text=True, capture_output=True)
    if result.returncode:
        # Отличаем отсутствие контейнера от недоступного Docker daemon.
        docker("info", "--format", "{{.ServerVersion}}")
        return None
    obj = json.loads(result.stdout)[0]
    if (obj["Config"].get("Labels") or {}).get("ci-lab.owner") != LAB:
        raise RuntimeError("Чужой контейнер: " + name)
    return obj


def remove(name):
    if inspect(name) is not None:
        docker("rm", "-f", name)


def start(name, image, port, fail=False):
    args = ["run", "-d", "--name", name,
            "--label", "ci-lab.owner=" + LAB,
            "-p", f"127.0.0.1:{port}:8080"]
    if fail:
        args += ["-e", "LAB_FAIL_READY=true"]
    docker(*args, image)


def image_commit(image):
    return docker("image", "inspect", image, "--format",
                  '{{index .Config.Labels "org.opencontainers.image.revision"}}')


def record(data):
    Path("out").mkdir(exist_ok=True)
    Path("out/deployment.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def stage(image, commit):
    name = LAB + "-stage"
    remove(name)
    start(name, image, PORT_STAGE)
    check(f"http://127.0.0.1:{PORT_STAGE}", commit)
    record({"operation": "stage", "image": image,
            "commit": commit, "status": "passed"})


def production(image, commit, inject=False):
    current, backup = LAB + "-prod", LAB + "-previous"
    old = inspect(current)
    remove(backup)
    if old is not None:
        docker("stop", current)
        docker("rename", current, backup)
    try:
        start(current, image, PORT_PROD, fail=inject)
        check(f"http://127.0.0.1:{PORT_PROD}", commit)
    except Exception as error:
        data = {"operation": "production", "image": image,
                "commit": commit, "status": "failed", "error": str(error)}
        try:
            if inspect(current) is not None:
                Path("out/logs").mkdir(parents=True, exist_ok=True)
                Path("out/logs/failed-production.log").write_text(
                    docker("logs", current), encoding="utf-8")
            remove(current)
            if old is not None:
                docker("rename", backup, current)
                docker("start", current)
                previous_commit = image_commit(old["Image"])
                check(f"http://127.0.0.1:{PORT_PROD}", previous_commit)
                data["rollback"] = "passed"
                data["restored_image"] = old["Image"]
            else:
                data["rollback"] = "no-previous-version"
        except Exception as rollback_error:
            data["rollback"] = "failed"
            data["rollback_error"] = str(rollback_error)
        record(data)
        raise
    record({"operation": "production", "image": image,
            "commit": commit, "status": "passed",
            "previous_image": old["Image"] if old else None})


def rollback():
    current, backup = LAB + "-prod", LAB + "-previous"
    old = inspect(backup)
    if old is None:
        raise RuntimeError("Предыдущая версия отсутствует")
    remove(current)
    docker("rename", backup, current)
    docker("start", current)
    commit = image_commit(old["Image"])
    check(f"http://127.0.0.1:{PORT_PROD}", commit)
    record({"operation": "rollback", "image": old["Image"],
            "commit": commit, "status": "passed"})


if __name__ == "__main__":
    operation = sys.argv[1]
    if operation == "stage":
        stage(sys.argv[2], sys.argv[3])
    elif operation == "production":
        production(sys.argv[2], sys.argv[3],
                   os.environ.get("INJECT_PROD_FAILURE") == "true")
    elif operation == "rollback":
        rollback()
    else:
        raise SystemExit("Неизвестная операция")
