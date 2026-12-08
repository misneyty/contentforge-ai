# ContentForge AI

**One topic brief in → a scored, multi-platform content package out.**

A Python CLI pipeline for solo creators: take a single topic idea, score it with a
transparent weighted model, then generate platform-ready drafts for Xiaohongshu,
Douyin, Bilibili, X/Twitter, and an English short-video channel — from the *same*
brief, in seconds, with **no API keys and no dependencies** beyond the Python
standard library.

![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)
![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)
![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)

---

## The problem

Student and solo creators don't lack ideas — they lack *throughput*. One good topic
has to be re-written five times for five platforms, each with different formats,
hooks, and audience expectations. Most ideas die in a notes app, and the ones that
get published are chosen by gut feeling, not by whether they can actually earn money.

ContentForge attacks both halves of that problem:

1. **Decide** — a documented scoring model ranks topics by audience size,
   monetization potential, production cost, and trend heat, so effort goes to
   topics that can pay back.
2. **Produce** — one structured brief becomes five platform-native drafts, so a
   week's content starts from a single sitting.

## What it does

| Stage | Input | Output |
|---|---|---|
| Score | 4 ratings (0–10) in the brief | `score.md` + `score.json`: weighted total, per-dimension breakdown, plain-language verdict |
| Repurpose | The same brief | `xiaohongshu.md` （图文 post), `douyin-script.md` (shot-by-shot script), `bilibili-outline.md` (chaptered long-form outline), `x-thread.md`, `english-short.md` |
| Package | — | `index.md` tying the package together |

### The scoring model

```
total = 0.30·audience + 0.35·monetization + 0.15·(10 − production_cost) + 0.20·trend_heat
```

Monetization is weighted highest on purpose: reach without revenue is a hobby.
Verdicts: ≥ 8.0 *Priority*, ≥ 6.5 *Strong*, ≥ 5.0 *Viable*, otherwise *Park it*.

## Quick start

Requires Python 3.10+. Nothing to install.

```bash
git clone https://github.com/misneyty/contentforge-ai.git
cd contentforge-ai

# Run the bundled example end to end (offline, no API keys):
python -m contentforge demo

# Score one of the worked examples:
python -m contentforge score --brief examples/brief-01-ai-english.json

# Generate a full package from your own brief:
python -m contentforge generate --brief examples/brief-02-budget-pc.json --out my-package/

# Self-check:
python tests/self_check.py
```

A brief is a small JSON file — see `examples/brief-01-ai-english.json` for the
schema (topic, audience, hook, key points, monetization angles, CTA, and the four
score ratings).

### Optional: LLM hook polishing

Templates are the default and always work. If `CONTENTFORGE_API_KEY` is set
(optionally with `CONTENTFORGE_API_BASE` / `CONTENTFORGE_MODEL`, any
OpenAI-compatible endpoint), hooks additionally get an AI-polished variant line.
Any API failure silently falls back to the template output.

## Example output

From `examples/brief-01-ai-english.json` — *"5 AI prompts that replaced my English
tutor"* (full package in `examples/output/ai-english-prompts/`):

```
# Topic Score — 5 AI prompts that replaced my English tutor (a broke student's guide)

**Total: 8.5 / 10**
**Verdict: Priority — produce this week**

| Dimension | Rating | Weight | Contribution |
|---|---|---|---|
| audience_size | 9 | 0.30 | 2.70 |
| monetization | 8 | 0.35 | 2.80 |
| cost_efficiency | 8 | 0.15 | 1.20 |
| trend_heat | 9 | 0.20 | 1.80 |
```

And the Douyin draft opens with a timed shot list — hook in the first 3 seconds,
one shot per key point, CTA in the closing shot — ready to film from.

## Architecture

```
contentforge/
├── cli.py         argparse CLI: demo / generate / score
├── pipeline.py    brief -> score -> drafts -> files on disk
├── scoring.py     the weighted model (weights documented in-module)
├── generator.py   one template function per platform
├── llm.py         optional OpenAI-compatible hook polishing (env-gated)
└── data/
    └── example_brief.json   bundled brief used by `demo`
examples/
├── brief-01-ai-english.json / brief-02-budget-pc.json
└── output/        real packages produced by running the CLI
tests/
└── self_check.py  dependency-free checks for scoring, generation, pipeline
```

Design choices: standard library only (clone-and-run anywhere), deterministic
templates (same brief → same package, diffable in git), and every score is
explainable from the printed breakdown.

## Roadmap

- [ ] Trend-heat auto-fetch from public platform signals instead of manual rating
- [ ] Cover-image / infographic generation for the Xiaohongshu draft
- [ ] Scheduled weekly pipeline: score a backlog of briefs, package the top 3
- [ ] Performance feedback loop: feed real view/revenue data back into the weights
- [ ] Direct publishing integrations where platform APIs allow it

## Author

Built by **misneyty** — final-year mechanical engineering student at Shanghai
Jiao Tong University, building content systems that pay for themselves.

## License

MIT — see [LICENSE](LICENSE). Copyright (c) 2026 misneyty.

---

# 中文说明

## 这是什么

**ContentForge AI** 是一个给个人创作者用的 Python 命令行流水线：一份选题简报
（brief）进来，一整套多平台内容包出去。

- **先打分，再动手**：用一套权重完全公开的模型给选题打分——受众规模（0.30）、
  变现潜力（0.35，权重最高，因为没有收入的流量只是爱好）、制作成本（0.15，
  成本越低分越高）、趋势热度（0.20），并给出明确结论：本周必做 / 排期 / 可做 /
  先搁置。
- **一份简报，五个平台**：从同一份 JSON 简报生成小红书图文、抖音分镜脚本、
  B 站长视频大纲、X 英文推文串、英文短视频脚本，全部是可直接开拍/发布的成稿。
- **零依赖、免 API Key**：只用 Python 标准库，模板模式完全离线运行；可选地设置
  `CONTENTFORGE_API_KEY` 后，会用 LLM 额外润色钩子文案，失败自动回退模板。

## 快速开始

```bash
python -m contentforge demo                                        # 跑内置示例
python -m contentforge score --brief examples/brief-01-ai-english.json   # 只打分
python -m contentforge generate --brief examples/brief-02-budget-pc.json # 生成内容包
python tests/self_check.py                                         # 自检
```

`examples/output/` 里是真实运行生成的两个完整内容包，可以直接打开看效果。

## 背景

作者是上海交通大学机械工程专业大四学生，目标是把内容生产做成一套能自我造血的
系统：选题用数据决策、生产用流水线降本，再把省下的时间投入到真正需要人来做的
部分——出镜、判断和与观众的连接。

## 许可证

MIT，版权所有 (c) 2026 misneyty，详见 [LICENSE](LICENSE)。
