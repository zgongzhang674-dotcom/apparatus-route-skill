# 让形状表达科学，而不只容纳文字

`figure.py` 适合抽象依赖、分支与模块图。设备结构、组织区室、混样、剖面和信息身份传递，
通常需要另一层图形表达。`scene.py` 将源事实绑定到可编辑 SVG 图元与嵌套对象，
`scene_api.py` 用短的 Python 调用构造它；不要为了调用某个脚本把所有实体都画成方框。

## 先做视觉方案

写 3–5 个读者必须能从图面回答的问题。例如装置为何产生流动、样品从何处进入、
控制信号与流体哪里分离；路线中何处混样、什么标记在后续保持、哪个阶段产生什么输出。
给每个问题指定一个可见图形线索。没有线索时先改构图，不能只补一句图注。

按需要选择视图：装置的侧视/俯视/剖面，制造步骤的前后状态，小面板与局部放大，
或技术路线中的物体状态迁移。只有来源支持才画具体结构；示意尺度必须说明。
图形细节以解释原理为限。灰色承载支撑结构；少量强调色编码材料、身份或信号，
同一意义跨面板一致，并使用文字/形状冗余。不要用装饰渐变、阴影或立体角度掩盖信息。

## scene/1

顶层 `case_id,title,description,canvas,sources,evidence,claims,objects`。
来源和证据定位与 [graph-spec.md](graph-spec.md) 相同。claim 为
`{id,statement,evidence}`，也可保留 subject/predicate/object。
canvas 提供 width_mm、height_mm、font_pt、font_family、dpi、min_font_pt。
默认字号下限 7 pt 不是通用期刊标准，按真实任务修改；不能为消除错误而任意降低。

每个对象有稳定 ASCII `id`、`tag`、`attrs`；tag 支持 g/rect/circle/ellipse/path/line/
polyline/polygon/text。g 的 children 保持原生对象层级。科学对象须提供 claims/evidence，
子对象默认继承。纯标题/分隔线/步骤徽标可用 presentation_only，但事实注释不能滥用此标记。
text 的 text/font_pt 与 attrs 的 x/y/text-anchor 独立；字号从物理 pt 转换为 mm。
path 的 d 是 SVG 路径；可用 arrow:end/start/both。连接用 relation 指明 claim/source/target。
对象可用 fill/stroke/stroke-width 等基础属性，不接收外部 CSS、字体 URL、脚本或图片。
完整支持属性见脚本 ATTRS；不支持的属性明确拒绝。

```python
from scene_api import group, rect, path, text, relation
# claims/evidence come from the actual input, not these names.
objects = [
    group('chamber', [rect('wall',20,30,40,12),
                     text('label',40,38,'Chamber',anchor='middle')],
          claims=['fact_chamber'], evidence=['ev1']),
]
```

将审核过的 spec 保存为 JSON，再执行：

```bash
python -B "$S/scripts/scene.py" --spec /app/work/scene.json --out /app/output/diagram
```

最小可运行合成示例：`python -B examples/scene_demo.py --out /app/work/scene-demo`。
它演示对象化绘制，不是论文质量标杆，不是实际实验方案。不要将示例事实用于正式输入。

## 绘制后必须看真实图

脚本检查事实引用、遗漏、对象 ID、文本字号与导出；不自动判断管路是否穿过容器壁，
光学器件是否遮挡，不验证曲线交点、文字间距、真实接口或物理可行性。
有重要接口的场景先用来源关系表/graph 的 named ports 核对，再逐段沿真实图追踪路径。
所有线必须实际落在相应对象接口，不能由元数据的 source/target 代替图面连接。

输出保留 figure.svg、figure.source.json、provenance.json、来源与 reproduce 脚本。
JSON 可搬移重建；若用 Python 写图，同时保留作者的 Python 文件便于批量编辑。
终稿质量按 [quality.md](quality.md) 对照真实参考图复核。程序输出的 pending 不是通过。
