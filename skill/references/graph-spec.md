# apparatus-route/1 输入约定

使用 UTF-8 JSON。参考 `examples/apparatus.json`。所有坐标为 mm，字号为 pt。
本接口是绘图中间表示，不替代原 case.json 或其 output_contract。

|字段|内容|
|---|---|
|case_id,title|保留本案例 ID；标题只描述本图|
|canvas|width_mm,height_mm,font_pt,font_family,dpi；默认 180×100 mm、9 pt、300 DPI 仅为初稿默认|
|sources|id,path,version,sha256；path 相对本 JSON；可省预期哈希但会警告并记录实测哈希|
|evidence|id,source,locator,excerpt；excerpt 是短原文，不是长段论文复制|
|claims|id,subject,predicate,object,evidence；先审阅原材料，再把科学关系填在这里|
|nodes|id,label,x,y,w,h,evidence；可选 shape、category、group、step、order、ports、data、certainty|
|groups|id,label,x,y,w,h,evidence；可选 parent；包含关系必须有 contains claim|
|edges|id,claim；可选 via、label、label_x、label_y、certainty；方向和类型从 claim 得到|
|categories|id,label,color,shape；颜色 #RRGGBB，由同一条记录生成节点与图例|
|legend|x,y，底部预留类别和关系线型两行或多行|
|notes|x,y,text,font_pt,evidence；纯编辑说明可用 presentation_only:true|
|omitted_claims|id,reason；不允许悄悄丢掉关系，注明遗漏并评估是否只能 partial|

关系类型：material、energy、signal、waste、recycle、sequence、dependency；也支持
flow、transport、conversion、activation、inhibition、association、binding、bidirectional、
unknown，以及 positive_influence/negative_influence/unknown_influence/necessary_stimulation。
这是便于绘图的类型集合，**不声称完全符合 SBGN**。contains 只用于容器。
association/binding 不自动加有向箭头；inhibition 是横杠。未知不冒充激活或物料传输。

## 证据定位

- 文本：`{"kind":"lines","start":2,"end":3}`，1 起始，包含末行。
- PDF：`{"kind":"page","page":4}`，1 起始实际页码，另存图页观察。
- CSV/TSV：`{"kind":"table","row":1,"column":"value"}`，row 1 为首条数据，不含表头。
- SVG：`{"kind":"svg_id","id":"pump-label"}`；无文字的形状需要视觉观察。
- 图像或扫描页：`{"kind":"visual","region":"page 4, upper-left apparatus panel"}`，
  同时给 `observation`，机器只检查文件存在，不把视觉观察当成已验证事实。

## 命名接口

矩形模块可用：

```json
"ports": {
  "inlet": {"side":"W", "offset":0.5, "direction":"in", "medium":"water", "evidence":["e1"]},
  "outlet": {"side":"E", "offset":0.5, "direction":"out", "medium":"water", "evidence":["e1"]}
}
```

side 是 N/E/S/W；offset 是沿边的相对位置（严格 0 到 1 之间）；direction 是 in/out/io/unknown。
source claim 增加 `source_port`、`target_port` 和 `medium`，edge 自动继承。
存在 ports 或 require_ports:true 时，流体/能量/信号等连接要求两个接口都存在、方向匹配。
只有原材料确定接口时才命名；未知不能为通关改成 io。
side/offset 是示意布局选择，可不同于真实物理接口朝向，必须明确本图是否按比例/真实空间定位。
接口圆点和连线是独立对象，`data-port` 可编辑和检查。

`via:[[x,y],...]` 是中间折点，不包括端点。端点吸附命名接口；没有命名接口的普通关系
吸附节点边界。路线必须从接口向外，避开其他模块和标签。回流显式给 `condition`
（如来源所述的持续回流/达到阈值前返回），显示在图上；不臆造终止条件。
分流与汇合只在有依据的接点/设备上发生；无连接的线交叉必须改线或用明确跨线图元。

## 步骤、并行与阶段

`step` 是原文编号（如 2a、2b），`order` 是布局前后次序的数值等级；并行分支可同等级。
step 自动显示在 label 前面，不要手写两遍。sequence/dependency 必须从较小等级指向较大等级，
且不得成环。物料回流用 recycle，不把循环伪装为主序列。决策分支在边上写真实条件。
阶段框既要有内容来源，也要用 contains claim 绑定其子节点；没有材料依据的视觉分区
应使用说明性分区而不要暗示科学区室。

## 直接数据绑定

节点 data 示例：

```json
{"source":"table","key_column":"id","key":"pump","value_column":"value","unit_column":"unit"}
```

key 必须唯一；源值原样加到标签，分类可通过 category_column 读入。严禁手抄值与源表分离。
图表使用 plot_csv.py 而不是把数字摆成节点。科学量是否能比较、单位是否正确由原材料审阅确定。

## 布局与限制

不自动推断接口，不自动找隐藏路径。先用 8–10 pt、0.35–0.5 mm 线宽和充分空隙；长标签扩框。
几何检测使用 AutoIllustrate 的真实代码，毫米阈值显式设定；文本范围是保守估计，需看真实渲染。
named ports 仅支持矩形模块，模板不模拟硬件尺寸、压力或守恒。不完整科学事实不能靠布局检查补足。
自绘复杂 SVG 仍须提供对象级来源、图例、原始数据与运行记录。
