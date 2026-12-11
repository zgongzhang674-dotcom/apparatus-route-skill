# 配套图表：实际源数据到可编辑标记

优先保留输入的原生脚本、表格和图稿，再做题目指定的编辑。数据只从真正读取的源文件获取。
直接值柱图/折线/散点可写 plot.json：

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

series 可加 `marker:circle/square/triangle/none`、`marker_radius_mm:0.6` 与 `dash:"1.8 1"`。
线和图例共享样式；多系列默认使用不同点型/线型。密集线用 none，所有值仍保留为 SVG 路径
顶点与映射，不能删点或平滑冒充原始数据。scatter 不排序、不连线，适用于非单调横坐标。
`x_limits/y_limits` 需 `axis_range_reason`，不能裁掉数据；bar 仍保留零基线。
可选 x_ticks；默认数值刻度采用整洁间隔。紧凑面板最小 80×65 mm，字号不随画布缩小。
`legend:false, condition_notes:["实际条件", "来源/范围说明"]` 最多两行；不能只保留曲线而丢失条件。

XLSX 读取路径（不修改工作簿，不执行宏、不计算公式）：

```json
{"source":{"path":"actual.xlsx","version":"supplied"},"sheet":"实际工作表名","first_row":3,"last_row":10,
 "selection_reason":"指定图表对应的数据行",
 "columns":[{"column":"C","name":"time","type":"number","header_cell":"C2","expected_header":"Time, min","unit":"min","meaning_source":"C2 表头"},
 {"column":"D","name":"value","type":"number","header_cell":"D2","expected_header":"Value","unit":"源单位","meaning_source":"实际图注页码/单位"}]}
```

`python -B "$S/scripts/extract_table.py" --spec /app/work/extract.json --out /app/output/data`
只选实际看过的 sheet/范围；空值默认拒绝，不能补零。公式使用原文件缓存并保留公式；无缓存
就报告缺失，需要原生计算引擎重算。`data.csv`、`cell-mapping.json`、原 XLSX 与复现配置一起保存。
plot source 中加 `upstream_mapping` 指向 cell-mapping.json、`upstream_source` 指向原 XLSX，
生成器核对两个哈希和每个单元格的值，并把原材料、逐 mark 单元格映射带入交付目录。

这是确定性辅助模板，不支持误差条、拟合、显著性、热图或任意复合版式。
这些需求使用实际环境中的 Matplotlib 等工具，根据**已有统计结果**绘制，保留原始数据和
重绘脚本；不要自行推断原数据未给的统计量。Matplotlib 的 SVG 设置 svg.fonttype='none'
以保留文字，PDF 设置 pdf.fonttype=42 并核实实际字体。最后用真实渲染检查。
数据标签、单位、误差条含义、对数刻度、类别顺序和截断范围应有来源或任务依据。
不得为示意“更好看”而改变数据、趋势或图表类型。
