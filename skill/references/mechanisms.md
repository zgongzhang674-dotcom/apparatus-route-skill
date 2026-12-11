# 来源化机制网络

适用于蛋白/转录本状态、区室、激活/抑制与反馈；不是通路数据库，也不推断科学关系。
手工图形与物理剖面继续用 scene.py。完整 SBGN 要使用并验证正式 SBGN 工具，本模块不声称合规。

`python -B "$S/scripts/network.py" --spec /app/work/network.json --out /app/output/mechanism`

沿用 scene 的 `case_id, canvas, sources, evidence, claims`。其他字段：

- `nodes`: `{id,label,box:[x,y,w,h],kind,claims:[...],evidence:[...]}`，单位 mm。
  kind 可取 protein（圆角矩形）、rna（下角圆弧）、complex（切角）、small_molecule（椭圆）、
  process（矩形过程节点，可空 label）、sink（椭圆）；形状只是图的约定，不能凭名字猜实体类别。
  可选 `font_pt`（默认 8）、`fill`、`compartment`。`label` 用 `\n` 明确换行，过小容器拒绝而不缩字。
- `links`: `{id,source,target,kind,claims,evidence,source_port:"E",target_port:"W",via:[[x,y],...]}`。
  source/target 是节点 ID；端口 N/E/S/W 可改为 `{side:"E",offset:0.25}`。端点随节点位置联动。
  线从源端口向外离开、从外侧接近目标。复杂路径请明确 via；没有承诺自动排版。
  kind：conversion 实心箭头、transport 虚线实心箭头、stimulation 空心三角、inhibition 平端帽、
  association 无箭头。类型必须由原文支持；抑制不等于逆向转运，促进反应也不等于物料被消耗。
  `label` 需同时指定 `label_at:[x,y]`。抑制端帽默认离边界 1 mm，避免被节点边框覆盖。
- `compartments`: `{id,label,box,claims,evidence,fill?,label_at?}`；声明的成员必须在范围内。
- `legend`: `{x,y,items:[{kind,label,at?:[x,y]}]}`；图例与关系用同一绘制定义。
- `annotations`: scene 原生图元，用于真实条件、未知说明、图注。纯标题/版式标 presentation_only。

`network-geometry.json` 检查连接穿过实体、线段重叠和交叉。重叠先改路由，不能解释成无连接。
若平面布局确实需要交叉，给后绘制的线指定 `bridge_over:[较早线的ID]`，仅在交点清出小段
底色（默认白色，可指定 bridge_background）。先确认那里是对应均匀底色，实际打开渲染查看；
区室边界或多色背景处应手工排线。保留交叉报告与“无接点”图面线索。它不自动推断接合。

输出 `network.source.json` 是紧凑、可修改的事实与布局；`figure.source.json` 是展开后的
可编辑图元；真实 SVG/PDF/PNG、对象来源和复现脚本同时保存。移动节点后要重新检查折点、
标签和区室，端口联动不意味着全部布局自动正确。

保留原文的科学复杂度。若任务指定完整反应图，不能拿只含主反馈的概览替代；所有省略都应
有任务依据。本文档和合成例提供画法，不预设正式案例的对象、反应或数据。
