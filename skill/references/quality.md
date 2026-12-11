# 成品质量对照：没有错误只是起点

质量与可靠性分开验收。导出成功、方向正确、文件可编辑、测试通过，不能单独支持
“论文级”“适合提交”或“比基础 Agent 更好”。使用目标物理尺寸比较真实渲染。

## 参考图与可比范围

优先原材料中相同用途的优秀图；需要外部参考时实际打开论文图/公开汇报页，记录来源、
图号/页码和观察。只读标题、摘要、工具 README 不算成品对标。不要把参考图内容当作
当前案例事实，不抄未经授权的图元。拿不到实际参考时如实记录 unavailable，不虚构看过。

本版本开发时实际查看的两类作品：

- [Bell & Molloy, PLOS ONE 2020](https://doi.org/10.1371/journal.pone.0244103)，
  PDF 第 3 页 Fig.1J–K：结构剖面与液面高度联系起来，读者可直接理解驱动力。
  借鉴空间解释和功能配色；不复制原图几何，不凭示意图推算尺寸。
- [Povlsen, Bentzen et al., eLife 2023](https://doi.org/10.7554/eLife.81810)，
  Fig.1A：样本身份通过混样、单细胞捕获到测序关联保持一致。
  借鉴跨阶段身份和多种输出共用条码的表达；简化时明确删掉了哪些实验细节。

开发阶段同材料改绘仅是定性图稿对照：没有运行独立基础 Agent，也没有证明正式案例增益。
优秀原图可能信息更完整；自己的图更整洁并不意味着全面胜出。

## 七个维度逐项观察

|维度键|必须有的观察；不能只写“通过”|
|---|---|
|scientific_objects|对象是否可辨认；剖面/边界/接口/状态是否解释科学；是否有凭空添加的结构|
|narrative|主线是否立即可见；输入—处理—输出及分支/汇合是否明确；关键机制能否从图上读出|
|layout|视线顺序、主次、对齐、留白和信息密度；相同对象重复是否有必要；注释是否邻近对象|
|typography|目标尺寸下字号、层级、换行、上下标；不要只有一档文字和满框长句|
|color|颜色有没有明确含义、前后一致；灰度下能否靠形状/字母/线型理解；不以颜色独自编码身份|
|legend|必要符号与缩写是否有解释；图例是否与实际对象一致，是否过度占用空间|
|readability|目标尺寸真实 PNG/PDF、局部细节及缩小版本；若单栏太小，应重新布局而非整体硬缩|

针对选定参考，每项写“参考如何表达 / 我图哪里不足 / 修改动作 / 修改后观察 / 剩余局限”。
优先修复让读者难以理解的结构，不以新增装饰替代。审阅者为 Agent 时明确标注；不要自编
总分、用户阅读速度、审美偏好调查或独立专家意见。

## review.json 的质量部分

在现有事实/预览审阅外增加 `quality_review`：

```json
{
  "status": "partial",
  "target_width_mm": 180,
  "references": [{"source": "actual source URL or file", "locator": "Fig. / page / region", "observed_quality": "concrete observation"}],
  "comparison_scope": "same facts or qualitative comparison, and differences in scope",
  "dimensions": {
    "scientific_objects": {"status": "partial", "finding": "observed difference and remaining work"}
  },
  "reader_questions": [{"question": "What must the reader understand?", "visual_evidence": "specific visible object IDs/region", "status": "passed"}],
  "remaining_gaps": ["specific remaining limitation"]
}
```

实际填写全部七个维度；状态 passed/partial/failed/unavailable，不适用可用 not_applicable
并解释。reader_questions 是 Agent 的图面核对，不能宣称是真实读者实验。
没有未解决关键质量问题时才将质量 status 改为 passed；完成状态还要满足事实审阅与交付。
`audit.py` 只检查记录完整性，不是自动审美打分器。低影响局部编辑可限定比较范围，但必须
检查其对整体层级、图例、信息一致性的影响。
