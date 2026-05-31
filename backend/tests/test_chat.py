import urllib.request, json

def chat(query, ctx=None):
    body = {"query": query, "user_id": "U00001"}
    if ctx:
        body["context"] = ctx
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request("http://localhost:8001/chat", data=data, headers={"Content-Type": "application/json"})
    resp = json.loads(urllib.request.urlopen(req).read())
    return resp

# Test 1: co sach lap trinh khong
r = chat("co sach lap trinh khong")
print("Q: co sach lap trinh khong")
print("  Message:", r["message"])
print("  Results:", len(r["results"]))
if r["results"]:
    for x in r["results"][:3]:
        print(f"    - {x['title'][:45]}")
print()

# Test 2: co sach triet khong
r = chat("co sach triet khong")
print("Q: co sach triet khong")
print("  Message:", r["message"])
print("  Results:", len(r["results"]))
if r["results"]:
    for x in r["results"][:3]:
        print(f"    - {x['title'][:45]}")
print()

# Test 3: Full conversation
ctx = None
for q in ["Toi can laptop 8 trieu", "Toi la sinh vien CNTT", "Tim do gan Quan 10", "Cho toi mon re hon"]:
    r = chat(q, ctx)
    ctx = r["context"]
    print(f"Q: {q}")
    print(f"  Message: {r['message']}")
    print(f"  Parsed: {r['parsed']}")
    print(f"  Results: {len(r['results'])}")
    if r["results"]:
        top = r["results"][0]
        print(f"  First: {top['title'][:40]} | {top['price']}")
    print()
