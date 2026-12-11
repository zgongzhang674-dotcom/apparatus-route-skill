# 最小调用示例（合成数据，不是正式答案）

输入 source.txt 定义了六个模块、物料分流、废液出口、连续回流和能量线；
apparatus.json 是人工核对这些陈述后形成的中间表示，不是“自动从任意文本解析”的承诺。
Agent 的职责是读新案例、建事实表并写对应的新 JSON。

```bash
S=/skills/weekly-skill
python -B "$S/scripts/figure.py" build --spec "$S/examples/apparatus.json" --out /app/work/example --formats pdf,png
```

成功时示意输出：figure.svg（可编辑节点/接口/文字/图例）、figure.pdf、figure.png、
figure-pdf-preview-1.png、figure.source.json、provenance.json、validation.json、
export-checks.json、sources/、reproduce/、REPRODUCE.txt。具体预览命名取决于实际 PDF 后端。
这个示例包含中文，运行前要确认 Noto Sans CJK SC 或换成实际覆盖字符的字体。

图的预期拓扑（仅说明接口，不是预生成正式图）：

```text
Feed F --> Pump P --> Reactor R --> Collector C
              ^          |   |
              |--return--|   +--> Waste W
Heater H --energy-------> Reactor R
```

必须实际打开输出 PNG 和 PDF 预览，核对六个模块和六条有向连接。
图例应含 material/energy/waste/recycle 四种语义；中文不能显示方框。
尝试修改 step/接口名/坐标或源材料后重建，检查报告是否捕获不一致。

在未提供 output_contract 的普通调用中，可用以下结果结构；**正式 case 要用自己的原字段**：

```json
{"case_id":"synthetic-apparatus-demo","status":"partial","artifacts":["figure.svg","figure.pdf","figure.png"],"sources":["provenance.json"],"uncertainty":["Pending source and rendered-preview review"],"changes":[]}
```

这只是初次保存结构的示意，不能照抄 pending 状态或 artifacts 路径冒充完成。
审阅后填写真实 findings 和状态，再运行 audit.py。
# Native vector illustration demo

`python -B examples/scene_demo.py --out /app/work/scene-demo` uses short primitive
calls and source-linked groups. It is a synthetic authoring example, not a paper
quality reference. Open the rendered PNG/PDF and complete the quality review.

## Anchored mechanism example

`python -B examples/network_demo.py --out /app/work/network-demo` uses fictitious
A, B, P, R: three entities and one process, with two conversion edges and one
inhibitory connection. Check the inhibitory end bar stays visible, then change R's
box position and rebuild. Routes follow the chosen ports; large moves still need
new waypoints and visual review. This is an interface example, not biology evidence.

