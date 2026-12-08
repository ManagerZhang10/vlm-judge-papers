"""把 papers.json 里每篇论文的 PDF 下到本地 pdf/<首发>_<简称>.pdf（pdf/ 不进 git）。"""
import json, pathlib, re, subprocess, concurrent.futures as cf
R = pathlib.Path(__file__).parent; D = R / "pdf"; D.mkdir(exist_ok=True)
def name(p): return f'{p["pub"]}_{re.sub(r"[^A-Za-z0-9.+-]+", "-", p["short"]).strip("-")}.pdf'
def get(p):
    f = D / name(p)
    if f.exists() and f.stat().st_size > 50_000: return f"skip {f.name}"
    r = subprocess.run(["curl", "-sL", "--max-time", "900", "--retry", "3", "-o", str(f), f"https://arxiv.org/pdf/{p['id']}"])
    ok = f.exists() and f.read_bytes()[:4] == b"%PDF"
    return f"{'ok  ' if ok else 'FAIL'} {f.name}"
ps = json.load(open(R / "papers.json"))
with cf.ThreadPoolExecutor(3) as ex:
    for line in ex.map(get, ps): print(line, flush=True)
