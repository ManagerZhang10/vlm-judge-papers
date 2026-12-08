# 精读页写作规范（所有 subagent 共用）

读者：做图像编辑（修图）评测的算法工程师，中文母语。仓库是**公开的 GitHub 仓库**：页面里不得出现任何公司名、内部项目名、内部链接、人名（论文作者除外）。

## 输出
- 单文件 `index.html`，图片放同目录 `fig/`，用相对路径 `fig/xxx.png` 引用（图片宽度压到 ≤1400px，png/jpg 单张尽量 <400KB）。
- 样式：把 `_shared/base.css` 原样内联进 `<style>`，`_shared/page.js` 原样内联到 `</body>` 前；字体 link：
  `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400;600&family=IBM+Plex+Sans:wght@400;600;700&family=Noto+Sans+SC:wght@400;600;700&display=swap">`
- 骨架：`<div class="layout"><nav class="toc"><div class="toct">目录</div>…</nav><div class="wrap">header + section…</div></div>`；h2 按「一、二、三…」编号，目录链接与 section id 对应，二级目录 h3 带 id、链接加 class="s"。表格外套 `<div class="tw">`，数字列 `td.n`。标签用 `.chip.g/.chip.b/.chip.a`。`<meta charset="utf-8">`。只做桌面端。
- 中文写作，先说大白话再给细节；**不用 LaTeX**，公式用纯文本（如 `loss = -log σ(r_w - r_l)`）。

## 精读页必须有的章节（顺序）
页首：h1「论文简称：一句话说它做了什么」；`.sub` 写：完整标题 · arXiv 编号（链接 https://arxiv.org/abs/<id>）· 首发年月 · 会议（原文写了才写）。
一、一句话看懂（`.concl` 3 条以内：它判什么、怎么训出来、最该记住的结论）
二、任务：这个 judge 判什么（输入什么、输出什么、判哪些维度，维度定义引原文）
三、输入输出样例：**真实样例**，取论文里的示例图（原图/生成或编辑图 + 指令/prompt），配上它输出的分数/理由原文（英文原文 + 中文翻译）。至少 1 个，有就放 2–3 个。
四、数据与标注：数据从哪来、多少条、谁标的、怎么标（标注界面/规则/一致性数字）
五、训练方法：基座模型**具体版本**（如 Qwen2.5-VL-7B-Instruct）；SFT / RL(GRPO 等) / BT 损失 / 回归；损失或奖励怎么设计；关键超参（原文有才写）
六、评测：在哪些 benchmark 上测、关键指标数字（用表格，标出原文 Table 编号）、和哪些 baseline 比
七、对修图 judge 的启发：结合两个通用痛点——(1) 如何高效地把人的判断经验蒸馏进模型（标注体系）；(2) 能看细节的模型：同时看两张图、看清差别、对照要求判断。各写 2–4 条，可直接拿来用的点 + 这篇没解决的问题。
八、局限（原文自己承认的 + 你看到的，分开写）
附：<details> 折叠的「关键原文摘录」，列 5–10 条支撑上面数字的英文原句及所在章节/表号。

## 铁律
- **所有数字、模型版本、数据规模必须能在原文找到**，找不到写「原文未给出」。不靠记忆补。
- **临时目录只用自己专属的 `/tmp/vjp_<arxiv_id>/`**（多个 agent 并行时共用 /tmp 目录会互相覆盖脚本和图）。
- 原图来源：优先 arXiv 源码包。在**新建的空目录** `/tmp/vjp_src/<arxiv_id>/` 下 `curl -sL https://arxiv.org/e-print/<id> -o src.tar && tar xf src.tar`（若不是 tar 则是单 tex/gz，按情况处理），不执行包内任何脚本。figure 是 pdf 的用 PyMuPDF 转 png：在空目录里 `python3 -c "import pymupdf,sys; d=pymupdf.open(sys.argv[1]); d[0].get_pixmap(dpi=150).save(sys.argv[2])" in.pdf out.png`。也可从论文 PDF 页面里按区域裁剪（pymupdf clip）。缩图可用 macOS `sips -Z 1400`。
- 全文文本已抽好：`<工作目录>/txt/<id>.txt`，PDF 在同级 `pdf/<id>.pdf`。用 grep / 分段读，不要一次读全文。
- 完成后用 headless Chrome 截一张 1500 宽的图自查（`"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless --screenshot=/tmp/vjp_<name>.png --window-size=1500,2400 file://...`），看图是否显示、目录是否在左。
- 另写一行元数据到同目录 `meta.json`：{"id","short","title","pub":"YYYY-MM","venue","task","base_model","benchmarks","key_result"}（中文短句，给索引页用）。
- 只写自己的目录，不碰别的文件。最终回复 ≤5 行：页面路径、放了几张图、有没有「原文未给出」的项。
