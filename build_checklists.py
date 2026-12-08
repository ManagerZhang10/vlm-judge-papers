"""从 checklists/data/*.json 生成 checklists/index.html：各论文 checklist / rubric 原文对照页。"""
import json, html, pathlib, re
R = pathlib.Path(__file__).parent
D = R / "checklists" / "data"
papers = {p["id"]: p for p in json.load(open(R / "papers.json"))}
css = (R / "_shared/base.css").read_text(); js = (R / "_shared/page.js").read_text()
def e(x): return html.escape(str(x if x not in (None, "") else "原文未给出")).replace("\n", "<br>")
def bl(x):
    """分号分隔的长句拆成分点。"""
    if x in (None, ""): return "原文未给出"
    parts = [t.strip() for t in re.split(r"[；;]\s*", str(x)) if t.strip()]
    if len(parts) < 2: return e(x)
    return '<ul class="bl">' + "".join(f"<li>{e(t)}</li>" for t in parts) + "</ul>"
def pre(x): return f'<div class="ex">{html.escape(str(x))}</div>' if x else '<span class="fine">原文未给出</span>'
cks = []
for f in D.glob("*.json"):
    try: cks.append(json.load(open(f)))
    except Exception as ex: print("bad json", f, ex)
DM = R / "checklists" / "dims"
dims = {}
for f in DM.glob("*.json"):
    try: d = json.load(open(f)); dims[d["id"]] = d
    except Exception as ex: print("bad dims", f, ex)
DIMS = [("source_train","清单怎么来·训练时"),("source_infer","清单怎么来·推理时"),("dims","分哪几类"),("usage","怎么用"),("ck_input","清单的输入是什么"),("judge_agg","清单的输出是什么"),("quality_ctrl","质量怎么保证")]
DIMS_ALL = DIMS + [("grounding","指到位置吗"),("worth","值不值")]
def cell(x):
    if not isinstance(x, dict): return '<span class="fine">原文未给出</span>'
    pts = "".join(f"<li>{e(t)}</li>" for t in (x.get("points") or []))
    return f'<div class="sm">{e(x.get("summary"))}</div>' + (f'<ul class="bl">{pts}</ul>' if pts else "")
cks.sort(key=lambda c: papers.get(c["id"], {}).get("pub", "0000"), reverse=True)
cn = "一二三四五六七八九十"
def anchor(c): return "p" + c["id"].replace(".", "_")
def plink(c):
    p = papers.get(c["id"], {})
    return f'../{p["dir"]}/index.html' if p.get("dir") else f'https://arxiv.org/abs/{c["id"]}'
rows = "".join(
    f'<tr><td class="n">{e(papers.get(c["id"],{}).get("pub"))}</td><td><a href="#{anchor(c)}"><b>{e(c.get("short"))}</b></a></td>'
    f'<td>{bl(c.get("who_writes"))}</td><td>{bl(c.get("size"))}</td><td>{bl(c.get("item_format"))}</td>'
    f'<td>{bl(c.get("judge_format"))}</td><td>{bl(c.get("aggregate"))}</td><td>{bl(c.get("usage"))}</td></tr>' for c in cks)
dcks = [c for c in cks if c["id"] in dims]
drows = "".join(
    f'<tr><td><a href="#{anchor(c)}"><b>{e(dims[c["id"]].get("short") or c.get("short"))}</b></a><div class="fine">{e(papers.get(c["id"],{}).get("pub"))}</div><div class="ol">{e(dims[c["id"]].get("one_line"))}</div></td>'
    + f'<td><div class="sm">{e(dims[c["id"]].get("trains"))}</div><div class="fine">{e(dims[c["id"]].get("trains_note") or "")}</div></td>'
    + "".join(f"<td>{cell(dims[c['id']].get(k))}</td>" for k, _ in DIMS) + "</tr>" for c in dcks)
dhead = "".join(f"<th>{t}</th>" for _, t in DIMS)
V2C=[("writer","谁写清单"),("format","清单格式"),("m_in","模型输入"),("m_out","模型输出"),("signal","模型监督信号"),("downstream","产出交给谁")]
def v2rows(c):
    v=dims[c["id"]]["v2"]; st=v["stages"]; n=len(st); out=""
    for i,x in enumerate(st):
        out+="<tr>"
        if i==0: out+=f'<td rowspan="{n}" class="pc"><a href="#{anchor(c)}"><b>{e(dims[c["id"]].get("short") or c.get("short"))}</b></a><div class="fine">{e(papers.get(c["id"],{}).get("pub"))}</div><div class="tk">{e(v.get("task"))}</div><div class="ol">{v.get("one_line") or ""}</div><div class="exq">清单长这样：{e(v.get("example"))}</div>{('<div class="mf">⚠ 套不进三步：'+v["misfit"]+'</div>') if v.get("misfit") else ""}</td>'
        out+=f'<td class="stg">{"①②③④"[i]} {e(x["name"])}<div class="mdl">{x.get("model","")}</div></td>'+"".join(f"<td>{x.get(k) or '无'}</td>" for k,_ in V2C)+"</tr>"
    return out
v2c=[c for c in dcks if "v2" in dims[c["id"]]]
v2body="".join(v2rows(c) for c in v2c)
v2head="".join(f"<th>{t}</th>" for _,t in V2C)
secs, toc = [], ['<a href="#v2">一、清单对比表</a>', '<a href="#ov">附：原文要素表</a>']
for c in cks:
    p = papers.get(c["id"], {})
    items = c.get("items") or []
    groups = []
    for it in items:
        g = it.get("group", "")
        if not groups or groups[-1][0] != g: groups.append((g, []))
        groups[-1][1].append(it)
    tb = "".join(
        (f'<tr class="grp"><td colspan="3"><b>{e(g)}</b></td></tr>' if g else "") +
        "".join(f'<tr><td class="n">{i+1}</td><td class="en">{html.escape(str(it.get("en","")))}</td><td>{e(it.get("zh"))}</td></tr>' for i, it in enumerate(its))
        for g, its in groups)
    fe = c.get("full_example")
    fe_html = ""
    if isinstance(fe, dict):
        fe_html = ('<h4>完整样例：输入 → 清单 → 逐条判决 → 结果</h4><div class="kv">'
                   f'<b>输入</b><div>{pre(fe.get("input"))}</div><b>清单 / rubric</b><div>{pre(fe.get("rubric"))}</div>'
                   f'<b>逐条判决</b><div>{pre(fe.get("verdicts"))}</div><b>最终结果</b><div>{pre(fe.get("final"))}</div>'
                   f'<b>出处</b><div class="fine">{e(fe.get("source"))}</div></div>')
    figs = c.get("figs") or []
    figs_html = ""
    if figs:
        figs_html = '<h4>原文配图</h4><div class="figs">' + "".join(
            f'<figure><a href="{html.escape(g["file"])}" target="_blank"><img src="{html.escape(g["file"])}" loading="lazy"></a>'
            f'<figcaption>{e(g.get("caption"))} <span class="fine">（{e(g.get("source"))}）</span></figcaption></figure>' for g in figs) + '</div>'
    meta = (f'<span class="chip">{e(p.get("pub"))}</span> <span class="chip a">{e(p.get("venue") or "")}</span> '
            f'<span class="chip">引用 {e(p.get("cites"))}</span> <a href="{plink(c)}">精读页 / arXiv →</a>')
    sid = anchor(c)
    dd = dims.get(c["id"])
    dim_html = ""
    if dd:
        dim_html = '<h4>逐列展开</h4>' + "".join(
            f'<details class="dd"><summary><b>{t}</b>：{e((dd.get(k) or {}).get("summary"))}</summary>{cell(dd.get(k))}<div class="dt">{e((dd.get(k) or {}).get("detail"))}</div></details>'
            for k, t in DIMS_ALL)
    toc.append(f'<a href="#{sid}" class="s">{e(c.get("short"))}</a>')
    secs.append(f'''<section id="{sid}"><h3>{e(c.get("short"))}</h3><div>{meta}</div>
<p class="concl-s"><b>最值得抄：</b>{bl(c.get("takeaway"))}</p>
{dim_html}
<div class="kv"><b>谁写清单</b><div>{bl(c.get("who_writes"))}</div><b>粒度与条数</b><div>{bl(c.get("size"))}</div>
<b>每条结构</b><div>{bl(c.get("item_format"))}</div><b>每条怎么判</b><div>{bl(c.get("judge_format"))}</div>
<b>聚合</b><div>{bl(c.get("aggregate"))}</div><b>用途</b><div>{bl(c.get("usage"))}</div></div>
<h4>清单原文（{len(items)} 条）</h4><p class="fine">{e(c.get("items_note"))} · 出处：{e(c.get("source"))}</p>
<div class="tw"><table class="items"><thead><b>#</th><th>原文</th><th>中文</th></tr></thead><tbody>{tb}</tbody></table></div>
{figs_html}{fe_html}
<details><summary>judge prompt 模板原文</summary>{pre(c.get("prompt_template"))}</details></section>''')
out = f'''<!doctype html><html lang="zh"><head><meta charset="utf-8"><title>Checklist / Rubric 原文对照</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600;700&family=Noto+Sans+SC:wght@400;600;700&display=swap">
<style>{css}
.ex{{margin:4px 0;padding:8px 10px;background:var(--bg);border:1px solid var(--line);border-radius:6px;font-family:var(--mono);font-size:12px;white-space:pre-wrap;overflow-wrap:anywhere}}
.kv{{display:grid;grid-template-columns:110px minmax(0,1fr);gap:0;margin:8px 0;border:1px solid var(--line);border-radius:8px;background:var(--card)}}.kv>b{{padding:7px 10px;color:var(--sub);font-size:12px;border-bottom:1px solid var(--line)}}.kv>div{{padding:7px 10px;border-bottom:1px solid var(--line);min-width:0;overflow-wrap:anywhere}}
table.items{{table-layout:fixed}}table.items th:first-child{{width:36px}}table.items td.en{{font-family:var(--mono);font-size:12px;width:52%;overflow-wrap:anywhere}}
tr.grp td{{background:var(--bg)}}section>h3{{font-size:20px;margin-top:36px;padding-top:12px;border-top:2px solid var(--line)}}
.concl-s{{margin:10px 0;padding:8px 12px;border-left:3px solid var(--accent);background:var(--bg)}}
#ov td{{overflow-wrap:anywhere}}.tw{{overflow:visible}}.tw thead th{{position:sticky;top:0;z-index:3;background:var(--card);box-shadow:0 1px 0 var(--line)}}.figs{{display:flex;flex-direction:column;gap:14px;margin:8px 0}}.figs figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px}}.figs img{{max-width:100%;display:block;margin:0 auto}}.figs figcaption{{margin-top:6px;font-size:13px}}.layout{{max-width:none}}.wrap{{max-width:none;padding:24px 20px 80px}}nav.toc{{display:none;position:fixed;left:0;top:0;z-index:20;background:var(--card);width:220px;box-shadow:2px 0 12px rgba(0,0,0,.12)}}body.tocon nav.toc{{display:flex}}#tocbtn{{position:fixed;right:16px;bottom:16px;z-index:21;padding:6px 12px;border-radius:16px;border:1px solid var(--line);background:var(--card);cursor:pointer;font-size:13px;box-shadow:0 1px 4px rgba(0,0,0,.1)}}.dmt{{table-layout:fixed;font-size:12.5px;line-height:1.55}}.dmt th,.dmt td{{padding:10px 9px}}.dmt ul.bl{{padding-left:13px}}.dmt ul.bl li{{margin:3px 0}}.dmt td:not(:first-child){{border-left:1px solid var(--line)}}.dmt tbody tr:nth-child(even) td{{background:color-mix(in srgb,var(--bg) 55%,var(--card))}}.dmt td{{overflow-wrap:anywhere}}.dmt .sm{{font-weight:600;margin-bottom:4px;line-height:1.5}}.dmt .ol{{margin-top:6px;font-size:12px;color:var(--sub)}}details.dd{{margin:6px 0;padding:6px 10px;border:1px solid var(--line);border-radius:6px;background:var(--card)}}details.dd .dt{{margin-top:6px;font-size:13px;color:var(--sub)}}ul.bl{{margin:0;padding-left:16px}}ul.bl li{{margin:2px 0}}.v2t td.pc{{background:var(--card)!important;vertical-align:top}}.v2t .tk{{display:inline-block;margin:4px 0;padding:1px 8px;border-radius:10px;background:var(--accent);color:#fff;font-size:12px}}.v2t .exq{{margin-top:6px;font-size:12px;padding:6px 8px;background:var(--bg);border-radius:6px}}.v2t td.stg{{font-weight:600}}.v2t u.ck{{text-decoration:none;color:#2b8a3e;font-weight:600}}.v2t .mf{{margin-top:6px;font-size:12px;color:#b35c00}}.v2t .mdl{{margin-top:4px;font-weight:400;font-size:12px;color:var(--accent)}}.v2t tbody tr:nth-child(even) td{{background:var(--card)}}</style></head><body><div class="layout"><nav class="toc"><div class="toct">目录</div>{"".join(toc)}<a href="#papers">二、各篇展开与原文</a></nav><div class="wrap">
<header><h1>Checklist / Rubric 原文对照</h1><div class="sub">{len(cks)} 篇论文的评分清单、检查问题、rubric、标注细则原文（英文逐字照抄 + 中文翻译），找不到的写「原文未给出」。<a href="../roadmap/index.html">← 路线图</a> · <a href="../index.html">索引</a></div></header>
<section id="v2"><h2>一、清单对比表（{len(v2c)} 篇）</h2><p class="fine">只收给模型用的清单（模型输入或输出），从新到旧；点论文名跳到原文清单、样例和提示词。标「套不进三步」的论文另有说明。</p><p class="concl-s" style="font-size:13px"><b>读法：</b>每篇拆三步，每一步的主角是不同的模型——① 造清单：教师判官 ② 训判官：学生判官 ③ 用判官：生成模型（或只做评测）；没有的步骤写「无」。「模型输入 / 模型输出 / 模型监督信号」都指这一行的主角模型；<b style="color:#2b8a3e">绿色文字</b>＝清单出现的位置（没有绿字的格子里就没有清单）。<b>教师判官</b>＝写标准答案的大模型（多为闭源或大参数）；<b>学生判官</b>＝被训练的小判官；生成模型只被训练。<b>问题清单</b>＝还没答案、交给判官去答（如「是否出现画面畸变？」）；<b>事实清单</b>＝已带答案（如「人脸有严重色偏」）。清单格式写「类型 · 范围（全局固定 / 按任务固定 / 每个样本动态）· 分几类 · 每条长啥样」。模型输入分「原始输入」（提示词，或原图+指令）和「生成结果」。</p>
<div class="tw dmw"><table class="dmt v2t"><thead><tr><th style="width:150px">论文</th><th style="width:130px">阶段 · 主角模型</th>{v2head}</tr></thead><tbody>{v2body}</tbody></table></div></section>

<section id="ov"><h2>附：原文要素表（全部 {len(cks)} 篇，含人工标注细则类）</h2><p class="fine">谁写清单、多细、每条怎么判、怎么汇总。点论文名跳到原文。</p><div class="tw"><table style="table-layout:fixed"><thead><tr><th style="width:70px">首发</th><th style="width:120px">论文</th><th>谁写清单</th><th>粒度与条数</th><th>每条结构</th><th>每条怎么判</th><th>聚合</th><th>用途</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section id="papers"><h2>二、各篇展开与原文</h2>{"".join(secs)}</section>
</div></div><button id="tocbtn" onclick="document.body.classList.toggle('tocon')">☰ 目录</button><script>{js}document.querySelectorAll(".toc a").forEach(a=>a.addEventListener("click",()=>document.body.classList.remove("tocon")));</script></body></html>'''
(R / "checklists" / "index.html").write_text(out)
print("checklists:", len(cks))
