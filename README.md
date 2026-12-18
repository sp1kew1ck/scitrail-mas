# Scitrail-MAS

面向科研代码仓库的实验链路追踪与文档生成。《高级人工智能》课程大作业。

给定固定提交、目标运行参数和论文方法条目，系统通过 15 个相互依赖的阶段梳理配置、数据、模型、损失和输出。勘查、核验、文档三个角色共享带作用域、证据和版本的事实表。主要输出为事实表、说明、运行指南、Mermaid 关系图和关键代码解释。

## 复算已存档的结果

要求 Python 3.12 和 uv。复算、探针与单元测试均可离线运行。

~~~powershell
uv run --no-sync python -m unittest discover -s tests -v
uv run --no-sync python -m scitrail probe --split formal
uv run --no-sync python -m scitrail score --split formal --out runs/formal --mode mixed --case nano-stale
uv run --no-sync python -m scitrail aggregate --split formal --out runs/formal --prices submission/prices.json
~~~

用例与代码快照说明见 [bench/README.md](bench/README.md)。每个组的轨迹目录保存在 `runs/formal/<mode>/`。组级 `trace.json` 汇总阶段分派和事件，详细的可见源码、原始模型回复、版本快照和输出文档见每例目录。开发轨迹单独存放。汇总的每例分数可由评分器重新计算。

课程报告、PPT、图表和独立计时彩排记录见 [submission](submission/README.md)。故障案例可从报告中的路径定位到具体阶段。例如 [配置修订后的陈旧关系图](runs/formal/ablation/nano-resume/architecture.mmd) 和 [Transformer 论文映射](runs/formal/mixed/wlm-override/trace.json)。

## 实际运行

本地服务默认在 `http://127.0.0.1:27878/v1` 提供 `qwen3.8-27b`。可通过 `SCITRAIL_LOCAL_URL` 修改本地端点。强模型默认按 `deepseek-v4.1-flash-1017`、`deepseek-v4.1-flash-1214` 的顺序使用。先在运行进程中设置 `DASHSCOPE_API_KEY`，并确认账户额度。每款云模型的额度上限由 `--limit` 指定，默认 1,000,000 Token。各次运行使用同一个 `--ledger` 可共享额度记录。

~~~powershell
uv run --no-sync python -m scitrail run --split dev --out runs/new-dev --mode small --case dev-nano
uv run --no-sync python -m scitrail run --split formal --out runs/new-formal --mode large --mode mixed --mode small --mode ablation --workers 3 --prices submission/prices.json
~~~

重复执行同一个运行命令会恢复对应目录的已完成阶段。正式运行前检查 `bench/frozen.json`。研究用例从固定提交中提取有限源码，探针读取 AST、重建配置解析并检查目标选项。运行指南明确标注这一验证级别。

## 实验读数

- 整例成功要求入口、生效配置、数据、模型、前向、损失、论文映射和命令验证均通过，且关键图边及文档引用一致。
- 记忆一致性为第 3、6、9、12、15 步作用域、事实键、有效值的集合 F1 宏平均。
- 成本图用统一的百炼北京忙时公开原价折算，缓存输入按普通输入单价作统一上界估计。免费额度实际扣费以账单为准。本地硬件和电费不计入云 API 成本，另报告本地 Token 与模型响应时间。
- 一次、12 个配对场景的结果说明这套任务上的权衡。代码族之间共享框架，报告按代码族保留结果。
