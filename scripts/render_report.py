"""Build a six-page print report and a reproducible cost–quality chart."""

import html
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "submission"


def read(name):
    return json.loads((OUT / name).read_text(encoding="utf-8"))


def chart(metrics):
    im = Image.new("RGB", (1550, 590), "#FFFFFF")
    draw = ImageDraw.Draw(im)
    fonts = Path("C:/Windows/Fonts")
    def font(size, bold=False):
        for path in (fonts / ("msyhbd.ttc" if bold else "msyh.ttc"),
                     Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")):
            if path.exists():
                return ImageFont.truetype(str(path), size)
        return ImageFont.load_default(size=size)
    colors = {"small": "#64748B", "large": "#C96A39", "mixed": "#167C73", "ablation": "#6962AD"}
    max_cost = max(x["equivalent_cny"] for x in metrics)
    xmax = max(.05, max_cost * 1.15)
    for i, (key, title) in enumerate((("success_rate", "任务成功率"), ("memory_f1", "记忆一致性 F1"))):
        local_max = 1
        x0, x1 = 125 + i * 765, 690 + i * 765
        y0, y1 = 100, 445
        draw.text((x0, 37), title, font=font(31, True), fill="#12283D")
        for j in range(5):
            y = y1 - j * (y1 - y0) / 4
            draw.line((x0, y, x1, y), fill="#DCE5EC", width=2)
            draw.text((x0 - 14, y), f"{j * 25}%", font=font(20), fill="#4E6275", anchor="rm")
        for j in range(5):
            x = x0 + j * (x1 - x0) / 4
            draw.line((x, y1, x, y1 + 9), fill="#4E6275", width=2)
            draw.text((x, y1 + 15), f"{xmax*j/4:.2f}", font=font(20), fill="#4E6275", anchor="mt")
        draw.line((x0, y0, x0, y1, x1, y1), fill="#7590A1", width=2)
        for m in sorted(metrics, key=lambda row: row["mode"] != "ablation"):
            x = x0 + m["equivalent_cny"] / xmax * (x1 - x0)
            y = y1 - m[key] / local_max * (y1 - y0)
            color = colors[m["mode"]]
            shape = m["mode"]
            if shape == "large":
                draw.rectangle((x-11, y-11, x+11, y+11), fill=color, outline="white", width=2)
            elif shape == "ablation":
                draw.polygon([(x, y-16), (x+16, y), (x, y+16), (x-16, y)], outline=color, width=3)
            else:
                draw.ellipse((x-10, y-10, x+10, y+10), fill=color, outline="white", width=2)
            ox, oy = {
                "small": (16, 0), "large": (-17, -20), "mixed": (18, 19), "ablation": (19, -18),
            }[shape]
            if x > x1 - 80:
                ox = -17
            draw.text((x + ox, y + oy), m["name"], font=font(19, True), fill=color,
                      anchor="rm" if ox < 0 else "lm")
        draw.text(((x0+x1)/2, 540), "公开忙时价格折算（元）", font=font(23), fill="#12283D", anchor="mm")
    im.save(OUT / "cost-quality.png")


def e(s):
    return html.escape(str(s), quote=True)


def para(*items):
    return "".join(f"<p>{item}</p>" for item in items)


def section(title, *items):
    return f"<h2>{title}</h2>" + para(*items)


def page(n, title, intro, left, right, bottom=""):
    return (f'<section class="page"><header><span>Scitrail-MAS</span><span>高级人工智能课程大作业</span></header>'
            f'<h1>{title}</h1><p class="intro">{intro}</p>'
            f'<div class="columns"><div>{left}</div><div>{right}</div></div>{bottom}'
            f'<footer><span>实验链路追踪与证据化文档</span><span>{n} / 6</span></footer></section>')


def table(metrics):
    rows = "".join(
        f'<tr><td>{m["name"]}</td><td>{m["pass"]} / 12</td><td>{m["memory_f1"]:.3f}</td>'
        f'<td>{m["total_tokens"]:,}</td><td>{m["cloud_tokens"]:,}</td>'
        f'<td>{m["strong_call_ratio"]:.1%}</td><td>¥{m["equivalent_cny"]:.3f}</td></tr>'
        for m in metrics
    )
    return ('<table><thead><tr><th>组别</th><th>成功数</th><th>记忆 F1</th><th>总 Token</th>'
            '<th>云端 Token</th><th>强模型比例</th><th>折算</th></tr></thead><tbody>' + rows + '</tbody></table>')


def families(metrics):
    return "，".join(
        f'{r["name"]} {r["nano"]}/{r["wlm"]}/{r["pyg"]}' for r in metrics
    )


def report(metrics, analysis):
    m = {r["mode"]: r for r in metrics}
    mixed, large, small, ablation = (m[k] for k in ("mixed", "large", "small", "ablation"))
    saved = 1 - mixed["equivalent_cny"] / large["equivalent_cny"]
    ps = []
    ps.append(page(1, "科研代码仓库的实验链路追踪与文档生成",
        "大小模型多智能体协同与共享记忆管理",
        section("摘要",
            f'本实验构建了一个追踪科研代码实际运行链路的多智能体系统。它以固定源码提交、目标配置和论文方法条目为输入，在十五个有依赖的阶段中生成带证据的事实表、运行指南和模块图。十二个正式案例覆盖三个代码族，并对全小、全大、混合以及记忆消融四组进行配对比较。',
            f'在十二个案例中，混合组通过 {mixed["pass"]} 例，全小组通过 {small["pass"]} 例，全大组通过 {large["pass"]} 例。混合组的云端等价费用较全大组低 {saved:.1%}。各组在记忆、工程覆盖和失败方式上仍有差异，详见第四至五页。')
        + section("关键词", "仓库级代码理解、共享记忆、证据核验、强弱模型路由"),
        section("问题定义",
            "读者常从 README 或默认配置进入科研代码。真正采用的模型可能由命令行、启动模式或 checkpoint 覆盖。另一个常见错误是把仓库中存在的实现写成目标配置实际启用的方法。",
            "输入范围由固定 commit 与实验命令共同限定。每条事实需要对应源码或探针证据。文档从同一事实表生成，运行验证声明细化到静态核对或配置探针。")
        + section("相关任务",
            "CodeWiki 研究整仓文档与架构图生成。MemDocAgent 把文档任务表述为沿依赖读取和更新共享记忆。SciCoQA 研究论文与代码差异，SA-Bench 将复现要求拆成可核验条目。本任务将这些问题放在已存在仓库的一条具体实验链路上，评测由配置范围、源码和受控观测共同限定。")
        + section("研究问题",
            "RQ1 询问按冲突升级的混合协作能在多少云端成本下达到怎样的任务成功率和记忆一致性。",
            "RQ2 询问事实替换后自动使依赖失效，能否减少图表与文档继续引用旧值。"),
        '<aside class="call">一个典型问题：配置写了六层，命令要求两层，从 checkpoint 恢复时到底构造几层？</aside>'))
    ps.append(page(2, "任务与测试集", "固定代码版本和运行范围，让实验链路可以按证据评分。",
        section("十五步协议",
            "步骤 1～3 识别入口、脚本默认值和生效配置。步骤 4～6 沿加载、预处理和批次构造追踪模型输入。",
            "步骤 7～9 确认实际模型类、前向操作和损失。步骤 10～12 核对更新策略、输出路径及两条论文方法。步骤 13～15 验证命令、形成项目文档并回查引用。",
            "后续阶段沿命令和早期事实继续取证。配置变化可影响模型构造、论文映射和最终关系图。")
        + section("开发与正式集",
            "两个开发案例用于打通探针和验证评分器。nanoGPT 开发例中，脚本默认十二层、配置六层、命令两层。受控探针验证了两层的配置传播。三个手工样例覆盖正确、有效值错误、事实已更正但图残留旧值。"),
        section("十二个正式案例",
            "nanoGPT、PyTorch 词级语言模型与 PyTorch Geometric GCN 各四例。各自覆盖命令行覆盖、运行分支、过时说明和论文方法的启用条件。",
            "案例中的过时说明是显式受控扰动。checkpoint 恢复用例使用小型元数据夹具，以隔离恢复配置规则。PyG 保存固定提交中有关的示例、算子与变换源码。",
            "运行时只提供任务、源码和有限探针。评分器单独加载金标准和阶段预期。每例预定义关键字段、可接受证据、必要图边和命令验证级别。")
        + section("验证范围",
            "AST 探针重建参数声明或字面量配置，检查实际选择的路径。nanoGPT 另从模型 AST 找到 Block 构造，再以生效层数验证次数。该设计覆盖配置与代码链路，论文指标和完整训练的复现留待进一步实验。",
            "论文方法按两项区分启用、未启用、部分实现和证据不足。例如词级语言模型同时含循环类与 Transformer。嵌入与输出共享权重的判定须检查实际实例化类及其参数。阶段标签用于确定某项事实在何时已经可以询证。")))
    ps.append(page(3, "多智能体协作与实验设计", "同一证据协议下比较模型策略和记忆修订。",
        section("三个协作角色",
            "勘查读取当前阶段的源码窗口并输出候选事实。核验把回答与可见证据、配置范围及探针结果对照。文档角色在写解释时引用已有事实版本。",
            "控制器限制当前上下文中能看到的事实和证据，保留完整的外部历史。局部窗口由固定关键词、阶段目标与前一步模型的补查请求确定。小模型先处理每一步。格式、证据或探针出现实质冲突时可升级，每例最多三次额外复核。")
        + section("事实与版本",
            "事实键包含仓库提交、实验范围和字段，保存值、证据、版本和依赖。修订会撤销旧事实，并使依赖它的下游记录失效。消融关掉自动失效，保留相同事实写入和复核策略。",
            "配置先从代码求解，再在模型阶段引入受控探针。如果证据支持改值，控制器写入新版本，旧版本与失败候选仍可从轨迹找到。证据不足时保留待核验状态，后续产物回查引用版本。"),
        section("四组对照",
            "全小使用本地 qwen3.8-27b。全大使用百炼 DeepSeek V4.1 Flash。混合由小模型首答、按证据升级。消融保持相同的混合路由并关掉依赖失效。",
            "四组共享相同阶段、可读证据、探针、角色指令和每例复核预算。各用例只运行一次。控制器按模型记录费用，推理使用低随机性配置。")
        + section("量化指标",
            "任务成功要求关键事实与证据、图边、启动命令和跨文档引用同时合格。第 3、6、9、12、15 步用阶段金标准计算记忆 F1，按检查点和用例宏平均。另列核验通过比例、模型 Token 和过期引用。"),
        '<aside class="call">复核提示只提供目标、原始证据和需核验的问题。控制器再把独立答案与旧事实比较。</aside>'))
    ps.append(page(4, "实验结果与成本", "四组均完成相同的十二个正式用例。数值可从归档轨迹复算。",
        section("质量与费用",
            f'混合组共有 {mixed["calls"]} 次完成模型决策，其中 {mixed["strong_call_ratio"]:.1%} 由强模型处理。全大组云端用量为 {large["cloud_tokens"]:,} Token，混合组为 {mixed["cloud_tokens"]:,} Token。',
            f'全小、全大、混合、消融的记忆 F1 分别是 {small["memory_f1"]:.3f}、{large["memory_f1"]:.3f}、{mixed["memory_f1"]:.3f}、{ablation["memory_f1"]:.3f}。')
        + section("费用口径", "百炼北京忙时公开价统一按输入 2 元、输出 8 元每百万 Token 折算。缓存输入按普通输入计，形成同口径上界。本地硬件和电费另行考虑。"),
        section("配对观察",
            f'启用自动失效的混合组发现 {mixed["stale_refs"]} 处过期引用，消融组为 {ablation["stale_refs"]} 处。这里同时报告任务成功、事实和记忆，避免单项分数掩盖文档问题。',
            e(analysis["result_notes"]),
            f'所有正式云端请求使用 {e(analysis["models"])}。实验用量处于已确认的免费额度内，公开原价折算与账单应付额分别理解。'),
        table(metrics) + '<figure><img src="cost-quality.png" alt="四组开销与效果散点图"><figcaption>图 1　统一公开价下，云端开销与任务成功率、记忆一致性的关系</figcaption></figure>'))
    examples = []
    for case in analysis["failures"]:
        examples.append(
            section(e(case["title"]),
                    f'轨迹位置为 <code>{e(case["path"])}</code>，第 {case["step"]} 步。',
                    f'<b>观察到的错误</b>　{e(case["observed"])}',
                    f'<b>当时可见的证据</b>　{e(case["evidence"])}',
                    f'<b>复核与传播</b>　{e(case["propagation"])}',
                    f'<b>评分结果</b>　{e(case["score"])}')
        )
    ps.append(page(5, "真实失败及课程理论", "只从正式实验轨迹选取案例，保留原始候选事实、证据和扣分位置。",
        examples[0] + section("解释假设",
            "已有长上下文实验表明证据位置会影响检索与使用。本实验通过分阶段证据窗口和外部事实表减轻跨阶段信息丢失。单条轨迹无法区分证据窗口不足、概念理解偏差和模型先验。"),
        examples[1] + section("对齐和核验",
            "人类反馈可能奖励符合提问者预期的回答。为降低 Agent 沿用前序判断的机会，强模型独立读取证据。这里的错误轨迹可支持行为层解释。若要定位到 SFT 或 RLHF，需要额外做提示与训练变量的对照。")))
    ps.append(page(6, "局限、复现与参考文献", "任务聚焦固定仓库版本下的指定实验，构建了可复算的跨文件理解测试。",
        section("结论与局限",
            e(analysis["conclusion"]),
            "样本只有三个代码族、每例一次运行。结果受模型、证据检索窗口和案例口径影响。评分器对类型化字段和源码引用可自动复算，正文中的自由表述仍需要抽查。",
            f'按 nanoGPT、词级语言模型、PyG 顺序列成功数，各代码族分母为 4。{families(metrics)}。',
            "运行验证以配置探针为主。后续可增加真实 checkpoint 和 CPU 单批前向，扩大动态事实的验证范围。")
        + section("复现实验",
            "使用仓库 README 中的 uv 命令执行测试、单例评分和总表复算。四组归档各含组级轨迹与每例完整输出。源码快照和评分输入可通过冻结清单校验。")
        + section("组员分工", e(analysis["credits"])),
        section("参考文献",
            '[1] Hoang 等. CodeWiki. Findings of ACL, 2026. <a href="https://aclanthology.org/2026.findings-acl.288/">论文</a>',
            '[2] Bae 与 Lee. Remember Your Trace. 2026. <a href="https://arxiv.org/abs/2605.14563">预印本</a>',
            '[3] Baumgärtner 与 Gurevych. SciCoQA. ACL, 2026. <a href="https://aclanthology.org/2026.acl-long.1795/">论文</a>',
            '[4] Hu 等. SA-Bench. Findings of EMNLP, 2026. <a href="https://aclanthology.org/2026.findings-emnlp.170/">论文</a>',
            '[5] Liu 等. Lost in the Middle. TACL, 2024. <a href="https://arxiv.org/abs/2307.03172">论文</a>',
            '[6] Sharma 等. Towards Understanding Sycophancy in Language Models. <a href="https://arxiv.org/abs/2310.13548">论文</a>',
            '[7] Chen、Zaharia 与 Zou. FrugalGPT. <a href="https://arxiv.org/abs/2305.05176">论文</a>',
            '[8] 阿里云百炼. <a href="https://help.aliyun.com/zh/model-studio/model-pricing">模型价格</a>。北京忙时费率。',
            '[9] Kipf 与 Welling. Semi-Supervised Classification with Graph Convolutional Networks. <a href="https://arxiv.org/abs/1609.02907">论文</a>',
            '[10] Vaswani 等. Attention Is All You Need. <a href="https://arxiv.org/abs/1706.03762">论文</a>')))
    return """<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>Scitrail-MAS 课程报告</title>
<style>
@page {size:A4;margin:0}
*{box-sizing:border-box}body{margin:0;color:#142a3b;font:10.7pt/1.63 "Microsoft YaHei","Noto Sans CJK SC",sans-serif;background:#dbe5ea}
.page{width:210mm;height:297mm;padding:17mm 17mm 16mm;margin:0 auto;background:white;position:relative;break-after:page}
.page:last-child{break-after:auto}
header,footer{display:flex;justify-content:space-between;color:#506276;font-size:8.8pt;padding:2mm 0}
header{border-bottom:1.1px solid #137c74}footer{position:absolute;bottom:11mm;left:17mm;right:17mm;border-top:1px solid #bdcbd4}
h1{font-size:22pt;line-height:1.24;margin:13mm 0 3mm;letter-spacing:.015em}
.intro{font-size:11.7pt;color:#156761;margin:0 0 10mm}
.columns{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);column-gap:9mm}
h2{font-size:12.7pt;color:#126b64;margin:0 0 1.8mm}p{margin:0 0 3.7mm}h2:not(:first-child){margin-top:6mm}
aside{background:#eaf4f3;border-left:2px solid #137c74;padding:4mm 5mm;margin-top:9mm}
table{width:100%;border-collapse:collapse;margin-top:7mm;font-size:8.7pt}th,td{padding:1.8mm;border-bottom:1px solid #c9d6de;text-align:right}th{background:#eaf4f3;white-space:nowrap}td:first-child,th:first-child{text-align:left}
figure{margin:5mm auto 0;width:91%}img{width:100%;display:block}figcaption{font-size:8.6pt;color:#506276;text-align:center}
code{font-size:8.7pt;overflow-wrap:anywhere}a{color:#126b64}
@media screen{.page{margin:10mm auto;box-shadow:0 5px 30px #97aeb7}}
@media print{body{-webkit-print-color-adjust:exact;print-color-adjust:exact;background:white}}
</style><body>""" + "\n".join(ps) + "</body></html>"


if __name__ == "__main__":
    metrics, analysis = read("metrics.json"), read("analysis.json")
    chart(metrics)
    (OUT / "report.html").write_text(report(metrics, analysis), encoding="utf-8")
