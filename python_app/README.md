# 《育儿补贴第一年：能否托住下降的出生率？》Python 工程版

本目录为数据新闻的**纯 Python 零依赖重构实现**（仅使用 Python 3 标准库，无需 `pip install` 任何第三方包），完整保留原网页全部 24 页内容、羊毛毡绘本视觉设计与全部交互体验。

## 项目模块结构

| 文件 | 职责说明 |
| :--- | :--- |
| `data_pipeline.py` | **数据层**：集中管理官方统计、育娲成本、31 省成本、天门样本及 4,146 条 B站/豆瓣词云数据；用 Python 自动核算 31 省 3600 元覆盖率、养育成本折合收入年数、天门分孩次增速与增量贡献，内置零依赖 `.xlsx` 读取与 GeoJSON 边界解析器。 |
| `svg_engine.py` | **Python 矢量绘图与词云算法引擎**：面向对象的 `SVGCanvas` 构建器、三次贝塞尔平滑曲线生成器，以及 **8 瓣积云掩码 + 黄金角阿基米德螺旋零重叠词云排布算法**。 |
| `charts.py` | **17 幅数据可视化图表纯 Python 生成器**：用 Python 直接计算坐标与路径并渲染 `图1—图17` 全部内联 SVG（含 31 省 Albers 中国国家地图、云朵造型三视角词云、天门桑基图、宁波/嘉兴极坐标花瓣玫瑰图、复合图图例高亮结构等）。 |
| `templates.py` | **网页样式与 24 页幻灯片组装器**：将 Python 渲染生成的全部 17 幅 SVG 图表与数据注入页面模板，仅保留轻量浏览器端翻页、悬停浮窗与微件交互。 |
| `app.py` | **Python 本地 Web 服务入口**：基于 `http.server` 实时运行 Python 渲染管线并在 `http://127.0.0.1:8000` 启动预览服务。 |
| `build.py` | **Python 静态站点构建脚本**：一键输出可直接部署到 GitHub Pages / Netlify 的 `dist/index.html` 与精简 `dist/assets/`。 |

## 快速运行

```powershell
# 方式一：启动 Python 本地 Web 服务（自动打开浏览器预览）
cd python_app
python app.py

# 方式二：用 Python 一键构建静态网页到 dist/index.html
cd python_app
python build.py
```
