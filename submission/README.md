# 课程提交材料

- Scitrail-MAS.pdf：六页双栏课程报告。
- Scitrail-MAS.pptx：七页主讲加一页问答附录，讲稿在备注页。
- cost-quality.png、metrics.csv 与 metrics.json：统一口径的成本与效果数据，原始轨迹在仓库的 runs/formal。
- rehearsal-timing.json：使用普通话语音独立朗读讲稿所得的实测时间，加上翻页时间。主讲人试讲属于人工检查点。
- analysis.json 保存从正式轨迹抽取的失败解读，report.html 是报告的可编辑来源。

费用按阿里云百炼北京公开忙时原价统一折算。缓存输入仍按普通输入计，便于组间比较。用户确认工作空间包含免费额度，据实验用量预计应付为零。实际发生额以账户账单为准。

结果可用项目 README 的 aggregate 命令从轨迹重新计算。交付完整性可用 `python scripts/verify_delivery.py` 检查。PDF 页数检查依赖 Poppler 的 pdfinfo。

Windows 上可以使用 `scripts/build_submission.ps1` 以最新轨迹重新构建全部材料。参数 `-RuntimeDependencies` 指向含 Python/Pillow、Node 和 Artifact Tool 的运行时，参数 `-PresentationSkill` 指定 PPTX 校验器。Edge 渲染六页 PDF，Windows SAPI 负责计时朗读。修改报告署名可更新 analysis.json 中的 credits，再重新构建。
