# -*- coding: utf-8 -*-
import sys, io, json
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

with open("final_full_20260529_023042.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("=== items schema ===")
item = data["items"][0]
for k, v in item.items():
    if isinstance(v, str):
        print("  %s: str = \"%s\"" % (k, v[:60]))
    elif isinstance(v, list):
        print("  %s: list[%d]" % (k, len(v)))
    elif isinstance(v, int):
        print("  %s: int = %s" % (k, "{:,}".format(v)))
    elif v is None:
        print("  %s: null" % k)
    else:
        print("  %s: %s = %s" % (k, type(v).__name__, str(v)[:60]))

print()
print("=== users schema ===")
user = data["users"][0]
for k, v in user.items():
    print("  %s: %s = %s" % (k, type(v).__name__, str(v)[:60]))

print()
print("=== interactions schema ===")
inter = data["interactions"][0]
for k, v in inter.items():
    print("  %s: %s = %s" % (k, type(v).__name__, str(v)[:60]))
