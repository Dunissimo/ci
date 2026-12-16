import json
import sys
import time
import urllib.error
import urllib.request


def get_json(url):
    with urllib.request.urlopen(url, timeout=2) as response:
        return json.load(response)


def check(base_url, commit, attempts=30):
    last = None
    for _ in range(attempts):
        try:
            if get_json(base_url + "/health")["status"] == "ok":
                break
        except (OSError, ValueError, KeyError) as error:
            last = error
        time.sleep(1)
    else:
        raise RuntimeError(f"Сервис не готов: {last}")

    actual = get_json(base_url + "/version")["commit"]
    if actual != commit:
        raise AssertionError(f"Коммит {actual}, ожидался {commit}")

    for amount, pickup, expected in [
        (9999, "false", 300), (10000, "false", 0),
        (10001, "false", 0), (0, "true", 0)
    ]:
        url = f"{base_url}/api/delivery?amount={amount}&pickup={pickup}"
        fee = get_json(url)["fee"]
        if fee != expected:
            raise AssertionError(f"{url}: {fee} вместо {expected}")

    try:
        get_json(base_url + "/api/delivery?amount=-1&pickup=false")
    except urllib.error.HTTPError as error:
        if error.code != 400:
            raise
    else:
        raise AssertionError("Неверная сумма не отклонена")


if __name__ == "__main__":
    check(sys.argv[1].rstrip("/"), sys.argv[2])
    print("Контрольные проверки пройдены")
