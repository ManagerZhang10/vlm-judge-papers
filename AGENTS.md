# vlm-judge-papers

「VLM as a Judge」论文解读专项：视觉生成（图像生成 / 图像编辑 / 视频）里用 VLM / 奖励模型当评测裁判的论文精读。**公开仓库**。

## 硬约束
- 公开仓库：不得出现公司名、内部项目名、内部链接、同事姓名、内部数据。
- 页面里的数字、模型版本、数据规模必须能在原文找到，找不到写「原文未给出」。
- 提交身份：`30391848+ManagerZhang10@users.noreply.github.com`（仓库级，已设）。

## 结构
- `papers.json`：全部论文清单（唯一事实来源）。字段：id / short / title / pub / cites / cites_date / stage / tags / status(`todo`|`page`|`read`) / must_read / dir。
- `papers/<YYYY-MM>_<简称>/`：一篇一个目录，`index.html` + `fig/` + `meta.json`。
- `roadmap/index.html`：发展路线图。
- `index.html`：由 `python3 build_index.py` 从 `papers.json` + 各 `meta.json` 生成，不手改。
- `_shared/`：页面样式（base.css / page.js）和精读页写作规范 `PAGE_SPEC.md`。

## 加一篇论文
1. 在 `papers.json` 加一条（status=todo）。
2. 按 `_shared/PAGE_SPEC.md` 写 `papers/<YYYY-MM>_<简称>/`，status 改 page。
3. `python3 build_index.py` 重建索引。
