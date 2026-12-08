"""把 papers/ 下已有 index.html 的目录登记进 papers.json（dir + status=page）。"""
import json, pathlib
R = pathlib.Path(__file__).parent
ps = json.load(open(R / "papers.json"))
for d in (R / "papers").iterdir():
    if not (d / "index.html").exists() or not (d / "meta.json").exists(): continue
    mid = json.load(open(d / "meta.json")).get("id", "").replace("arXiv:", "").strip()
    for p in ps:
        if p["id"] == mid:
            p["dir"] = f"papers/{d.name}"
            if p.get("status", "todo") == "todo": p["status"] = "page"
json.dump(ps, open(R / "papers.json", "w"), ensure_ascii=False, indent=1)
print(sum(1 for p in ps if p["dir"]), "papers have pages")
