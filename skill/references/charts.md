# 配套图表：实际源数据到可编辑标记

优先保留输入的原生脚本、表格和图稿，再做题目指定的编辑。数据只从真正读取的源文件获取。
小规模直接值柱图/折线可写 plot.json：

```json
{
  "case_id":"actual-case-id",
  "kind":"bar",
  "source":{"path":"actual.csv","version":"actual supplied version"},
  "x_column":"sample",
  "series":[{"column":"value","label":"Measured quantity","unit":"unit from source","unit_column":"unit","color":"#0072B2"}],
  "x_label":"Sample",
  "y_label":"Quantity (actual unit)",
  "width_mm":180,"height_mm":112,"dpi":300
}
```

调用：`python -B "$S/scripts/plot_csv.py" --spec /app/work/plot.json --out /app/output/chart`。
每个 mark 有行/列/原值绑定；图例与数据系列共享定义；保留 `data-mapping.json`、CSV 副本、
`plot.source.json` 和复现脚本，输出真实 SVG/PDF/PNG。
line 保持原始序列且要求 x 严格增加；bar 用零基线，支持正负值。不会补缺失值或统计聚合。
源表存在单位列时必须绑定 unit_column；显示单位与实际列不一致会拒绝。单位在论文图注而非列中时，省略 unit_column 并另存对应证据。
单位不同拆面板，不挤到同一 y 轴。长类别标签或复杂图例可能需要改横向图/自定义原生布局。

这是小型确定性辅助模板，不支持误差条、拟合、显著性、热图或任意复合版式。
这些需求使用实际环境中的 Matplotlib 等工具，根据**已有统计结果**绘制，保留原始数据和
重绘脚本；不要自行推断原数据未给的统计量。Matplotlib 的 SVG 设置 svg.fonttype='none'
以保留文字，PDF 设置 pdf.fonttype=42 并核实实际字体。最后用真实渲染检查。
数据标签、单位、误差条含义、对数刻度、类别顺序和截断范围应有来源或任务依据。
不得为示意“更好看”而改变数据、趋势或图表类型。
