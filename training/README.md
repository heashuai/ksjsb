# 锅具知识培训资源

本目录包含中文PPT《锅具知识培训》、测验题，以及用于再生成PPT/PDF的脚本与素材。

目录结构：
- ppt/
  - cookware_training_zh.pptx（主PPT）
  - cookware_training_zh.pdf（已导出的PDF）
- quiz/
  - quiz_20q_zh.md（20道选择题，含答案与解析，可打印）
- scripts/
  - generate_ppt.py（使用 python-pptx 生成/更新PPT，并可生成PDF）
- assets/
  - 简单示意图与图标占位（SVG），可替换为自有素材

快速开始：
1. 准备 Python 3.8+ 环境（建议使用虚拟环境）。
2. 创建并启用虚拟环境（推荐）：
   - Linux/macOS:
     python3 -m venv .venv
     source .venv/bin/activate
   - Windows (PowerShell):
     python -m venv .venv
     .venv\\Scripts\\Activate.ps1
3. 安装依赖：
   pip install python-pptx reportlab
4. 生成/更新PPT与PDF：
   python training/scripts/generate_ppt.py
   - 默认会在 training/ppt/ 目录生成 cookware_training_zh.pptx
   - 同时会生成简洁版 PDF：cookware_training_zh.pdf（基于脚本内容渲染，便于打印与预览）
   - 如本地安装了 LibreOffice，可通过以下命令将PPTX高保真导出为PDF：
     libreoffice --headless --convert-to pdf training/ppt/cookware_training_zh.pptx --outdir training/ppt

说明：
- 文稿全部为中文且不包含任何公司品牌元素。
- 合规章节覆盖 LFGB、(EU) 10/2011、FDA、Prop 65、REACH，并提供DoC样例结构。
- 每页均含讲稿备注（60–120字）。
- 该脚本可重复运行，支持更新内容并重新生成文件。

注意：
- 若要替换图片素材，请将图片放入 training/assets/ 并在脚本中相应位置替换文件名。
- 如果你要在阿里巴巴国际站使用，请参考“页面与素材要点”一页的建议，优化图文与关键词。
