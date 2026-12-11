# 运行与导出

版本 1.2.0；Python 3.10+。生成/定位/接口检查/修改核心使用标准库；无需服务账户、模型权重或网络。
优先环境现有工具。读取实际 environment/resources.yaml，而非假定本地版本就是评测版本。

建议可选依赖：CairoSVG>=2.7,<3、Pillow>=10、PyMuPDF>=1.24、jsonschema>=4、PyYAML>=6。
XLSX 只读提取另需 openpyxl>=3.1,<4；CSV 路径不依赖它。真实像素保护需 Pillow。
若环境缺少且允许安装：`python -m pip install -r "$S/requirements.txt"`。
Linux CairoSVG 还需要 libcairo2，PDF/字体检查建议 Poppler 和 fontconfig，中文需 Noto CJK。
运行期不要耗时装重型模型或整个桌面软件栈；已有 Inkscape/librsvg 可作为替代后端。

实际本地测试版本记录在项目提交前评估中。运行自己通过 `inspect_source.py --probe` 探测，
将工具版本、命令、结果保存，不宣称未知的正式环境版本。

```bash
python -B "$S/scripts/export_figure.py" --help
python -B "$S/scripts/export_figure.py" --source /app/output/custom.svg --out /app/output --dpi 300 --formats pdf,png
```

CairoSVG 保持 96 CSS px/in 解释 SVG，仅对 PNG 指定目标像素，避免将 PDF 物理尺寸错误放大。
PNG 像素 = round(mm/25.4×DPI)，并保存 DPI 元数据；PDF 重开读尺寸、渲染预览；pdffonts 检查嵌入。
`export-checks.json` 的 ok 仅表示所请求的导出生成且尺寸检查未失败，**不是整体任务完成**。
字体缺失/替换、未验证 ICC、未完成视觉检查仍需单独处理或在 result 中标 partial。
文本提取正常不能证明中文 glyph 渲染正常；必须读真实预览上的字。

对于复杂 CSS、滤镜、SVG 字体等，CairoSVG 有限制。选择真实可用且正确渲染的 Inkscape 后端，
例如 `inkscape input.svg --export-type=pdf --export-filename=output.pdf`，再重新检查。
保留原 SVG 的可编辑文字，不能用文字转曲后的文件替代唯一编辑源。
ICC/CMYK 只有实际指定配置并经过检查才能声称满足；默认仅为 SVG/RGB 工作流。

若导出工具缺失，保留真实可编辑 SVG 和事实表，具体报告缺失导出及原因。报告中不虚构截图或软件状态。
重复输出使用不同目录；发现 failure.json 时只使用本次成功产物，不能把旧 PNG 当作本次导出。

评测包最多 50 个 UTF-8 文本文件、每个 500 KB、总计 2 MB，无符号链接。二进制图稿只能运行时产生。
本地校验：`python -B "$S/scripts/audit.py" --package "$S"`。正式测试、白板和平台评分不在包内。
