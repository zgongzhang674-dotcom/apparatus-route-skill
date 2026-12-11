# 调研与方案选择

核验日期：2026-12-11；对应题目公开版本 ARMI:2611.000061v3。
已阅读下面关键来源的正文/实现说明，不仅依赖搜索标题。正式案例未提供，以下均是方法依据，
不把文献表现、示例表现或源码检查写成正式评分。

|独立来源|实际阅读及借鉴|局限与本题调整|
|---|---|---|
|[PaperBanana / PaperVizAgent](https://github.com/dwzhu-pku/PaperBanana)，论文 [2601.23265](https://arxiv.org/abs/2601.23265)|README 的检索、规划、风格、可视化、批评流程；本地 planner/critic 代码的分工|需要模型/API及参考库；不能直接保证实体可编辑或接口正确。本题采用先语义表、后画图、再分开事实和版面审阅；不复制其生成图作为事实|
|[AutoFigure-Edit](https://github.com/ResearAI/AutoFigure-Edit)|README 的生成→SAM3 分割→SVG 模板→装配流程|分割/背景去除有额外依赖，图标可能仍是栅格。本题直接保留已有 SVG 对象，或从结构化事实生成矢量；严格区分底图与可编辑层|
|[AutoIllustrate](https://github.com/SakanaAI/AutoIllustrate)|实际 README 与 panel_geometry.py：可编辑源、确定性预览、几何检查|默认外部 API/draw.io 和重绘预算不适合 900 秒环境。复用 Apache-2.0 几何库，改用明确 mm 阈值，保留来源化 JSON/SVG；不使用图像美化替换科学内容|
|[Graphviz dot](https://www.graphviz.org/docs/layouts/dot/) 和 [splines](https://graphviz.org/docs/attrs/splines/)|分层有向布局；正交布线的端口/标签限制|依赖 DAG 布局不能表达全部硬件接口。本题显式 named ports 与 via，区分主序列和回流，检查端点方向|
|[SBGN Process Description L1 V2](https://sbgn.github.io/downloads/specifications/pd_level1_version2.pdf)|第 2.7–2.8 节，区分消耗/产出/调制，尤其抑制端的横杠|生物过程语义不能直接套到所有装置。本题仅借鉴类型化关系和明确未知，非完整 SBGN 校验；保留真实生物原文含义|
|[Ten Simple Rules for Better Figures](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1003833)|Rule 3–6：媒介尺寸、图注、不要信任默认值、颜色编码|属于设计原则，不能证明本 Skill 的科学准确性。落实为物理尺寸、可读字号、一致图例和真实预览检查|
|[CairoSVG](https://cairosvg.org/documentation/) 与 [Inkscape CLI](https://wiki.inkscape.org/wiki/Using_the_Command_Line)|实际导出参数、物理单位、字体/CSS/ICC 限制、对象查询|CairoSVG 的高级字体、滤镜、ICC 有限制。本题记录实际后端，尺寸独立验证，必要时换 Inkscape，保留编辑源而非只给转曲输出|

## 整合后的可验证边界

最小研究问题：如何降低从已审阅来源关系到最终图稿时发生的方向、接口、步骤和版本漂移。
不是声称自动判断实验科学合理性，也不是把引文匹配当作科学理解。
来源事实表绑定带类型的图；图连接派生自 claim；接口和介质独立核对；显示颜色/图例共享映射；
运行期留存原材料、源文件与真实渲染；修改任务保留原对象并检查未改区域。

提交前检查将使用自建非正式示例，包含分流/回流、并行阶段、中文、生物关系、局部修改、
实际 CSV 映射、重复和搬移后重建，以及错误方向/单位/证据/端口/步骤等故障注入。
能对源码几何与确定性渲染做本地实测；对其他项目完整 Agent 流程只能定性比较，
因为其模型、预算和正式输入并未相同。不会给出虚构质量/效率分数。
平台负责固定案例、基础 Agent 对照、三次重复和评分；本地通过不等于正式得分。

## 1.1 版：从方法比较补充到真实成品比较

旧版调研与本地测试侧重可追溯性和可靠性，对成品质量的证据不足。1.1 版实际查看
Bell & Molloy (2020) Fig.1J–K 和 Povlsen, Bentzen et al. (2023) Fig.1A，
分别用相同的高层事实制作模块版与新矢量版，比较对象表达、主线、布局、字体、颜色、
图例和目标尺寸。来源和取舍见 [quality.md](quality.md)。不据此自称优于原论文。

由对照促成的实现：scene.py 原生图元保留空间关系与身份；scene_api.py 缩短绘制代码；
事实覆盖与对象来源绑定；质量审阅独立于导出验收，并纳入完成状态检查。
绘制中曾发现管路看似穿过容器壁、身份仅靠颜色传递，实际修正后再看真实渲染。
新图仍是选定范围的简化解释图，原文的全部实验细节、复杂制造步骤和真实读者测试未覆盖。
# 1.2 追加依据与实现范围

- [Jaruszewicz-Błońska et al., 2023](https://doi.org/10.1371/journal.pone.0286416),
  实际查看 Fig.1A/B、图注与缩减模型定义。借鉴状态池、调控反应和核定位的区分；
  新 network 模块提供命名接口、端帽和交叉检查，不内置该通路。局部改绘是反馈概览，
  省略基础周转和速率常数，不能替代完整反应图；图稿只存在开发评估目录。
- [Kamat, Robbings et al., 2021](https://doi.org/10.7554/eLife.66716),
  实际查看 Fig.8 与图注，读取对应原始 XLSX 的实际工作表/单元格。图表 helper
  扩展散点、密集路径、条件说明和来源链；只直接显示源值，不拟合或生成统计量。
- [openpyxl 读取文档](https://openpyxl.readthedocs.io/en/stable/tutorial.html#loading-from-a-file)：
  data_only 读取最后保存的公式缓存，不能证明缓存新鲜。实现保留原公式和缓存，缺缓存拒绝。

沿用下述调研的图形语义、迭代审阅和编辑来源策略。新代码没有复制上述论文的图稿几何，
没有把论文或本地测试答案打包到 Skill；第三方代码归属仍以 NOTICE.md 为准。

