import os
import re

lab = os.environ.get("LAB_ID", "")
if not re.fullmatch(r"[a-z][a-z0-9-]{2,24}", lab):
    raise SystemExit("LAB_ID: 3–25 символов, строчные буквы/цифры/дефис")
ports = [int(os.environ.get(name, default)) for name, default in
         [("STAGE_PORT", "18080"), ("PROD_PORT", "18081")]]
if any(port < 1024 or port > 65535 for port in ports):
    raise SystemExit("Требуются непривилегированные порты 1024–65535")
if ports[0] == ports[1]:
    raise SystemExit("Порты сред должны различаться")
print("Параметры стенда допустимы")
