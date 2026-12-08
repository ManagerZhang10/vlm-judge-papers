"""从 papers.json + papers/*/meta.json 生成 index.html。"""
import json, html, pathlib, re
R = pathlib.Path(__file__).parent
papers = json.load(open(R / "papers.json"))
css = (R / "_shared/base.css").read_text(); js = (R / "_shared/page.js").read_text()
e = html.escape
STAT = {"todo": ('<span class="chip">待读</span>'), "page": '<span class="chip a">有精读页</span>', "read": '<span class="chip g">已读</span>'}

def row(p):
    m = {}
    if p.get("dir") and (R / p["dir"] / "meta.json").exists():
        m = json.load(open(R / p["dir"] / "meta.json"))
    name = f'<a href="{p["dir"]}/index.html">{e(p["short"])}</a>' if p.get("dir") and (R / p["dir"] / "index.html").exists() else e(p["short"])
    star = "★ " if p.get("must_read") else ""
    if not m and p.get("why"): m = {"task": p["why"]}
    if p.get("priority") == 1: star += '<span class="chip a">P1</span> '
    return (f'<tr><td class="n">{e(p["pub"])}</td><td>{star}{name}<div class="dim">{e(p["title"])}</div></td>'
            f'<td>{e(m.get("task",""))}</td><td>{e(m.get("base_model",""))}</td><td>{e(m.get("benchmarks",""))}</td>'
            f'<td>{e(m.get("key_result",""))}</td><td>{e(p.get("venue",""))}</td><td class="n">{e(str(p.get("cites","?")))}</td>'
            f'<td><a href="https://arxiv.org/abs/{p["id"]}">{p["id"]}</a></td><td>{STAT.get(p.get("status","todo"),"")}</td></tr>')

stages = []
for p in papers:
    if p.get("stage") not in stages: stages.append(p.get("stage"))
secs, toc = [], []
cn = "一二三四五六七八九十"
must = sorted([p for p in papers if p.get("must_read")], key=lambda p: p["pub"], reverse=True)
groups = [("必读 5 篇", must)] + [(s, sorted([p for p in papers if p.get("stage") == s and not p.get("must_read")], key=lambda p: p["pub"], reverse=True)) for s in sorted(stages, key=lambda x: re.search(r"20\d\d", x or "").group(0) if re.search(r"20\d\d", x or "") else "", reverse=True)]
for k, (title, ps) in enumerate(groups):
    if not ps: continue
    sid = f"s{k}"; num = cn[len(secs)]
    toc.append(f'<a href="#{sid}">{num}、{e(title)}</a>')
    secs.append(f'<section id="{sid}"><h2>{num}、{e(title)}</h2><div class="tw"><table><thead><tr><th>首发</th><th>论文</th><th>任务</th><th>基座</th><th>评测集</th><th>核心结果</th><th>会议</th><th>会议</th><th>引用</th><th>arXiv</th><th>状态</th></tr></thead><tbody>'
                + "".join(row(p) for p in ps) + "</tbody></table></div></section>")
n_page = sum(1 for p in papers if p.get("status") in ("page", "read")); n_read = sum(1 for p in papers if p.get("status") == "read")
out = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>VLM as a Judge 论文精读索引</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600;700&family=Noto+Sans+SC:wght@400;600;700&display=swap">
<style>{css}
.tw{{overflow:visible}}.tw thead th{{position:sticky;top:0;z-index:3;background:var(--card);box-shadow:0 1px 0 var(--line)}}.dim{{color:var(--mute,#888);font-size:12px}}</style></head><body><div class="layout"><nav class="toc"><div class="toct">目录</div>{"".join(toc)}</nav><div class="wrap">
<header><h1>VLM as a Judge 论文精读索引</h1><div class="sub">共 {len(papers)} 篇 · 有精读页 {n_page} 篇 · 已读 {n_read} 篇 · 引用数来自 OpenAlex · <a href="roadmap/index.html">发展路线图 →</a> · <a href="checklists/index.html">Checklist / Rubric 原文对照 →</a></div></header>
{"".join(secs)}</div></div><script>{js}</script></body></html>'''
(R / "index.html").write_text(out)
print("index.html:", len(papers), "papers")
