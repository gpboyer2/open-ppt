# open-kimi-ppt

AI 驱动的 PPT 制作与导出技能 —— 基于 Moonshot AI 的 PPTD 格式和浏览器端 PPTX 导出器，支持创建、编辑、复刻演示文稿，默认同时交付可编辑 PPTD 项目和带淡入淡出转场的 PPTX 文件。

## 功能概览

- **创建 PPT**：从零开始或基于模板创建新演示文稿
- **编辑 PPT**：对已有的 PPTX 进行局部修改、单页美化等
- **复刻 PPT**：将非 PPTX 格式（图片、PDF 等）的演示文稿复刻为 PPTD 格式
- **导出 PPTX**：通过 Kimi 公共编辑器的浏览器端 OOXML 写入器导出 PPTX
- **可视化 QA**：导出页面图片进行多轮视觉审查
- **本地可视化编辑**：通过 `npx open-kimi-ppt-skills serve` 启动本地编辑器持续维护

## 安装方式

### 方式一：安装到 Codex 技能目录（推荐）

```bash
git clone https://github.com/gpboyer2/open-ppt.git ~/.codex/skills/open-kimi-ppt
```

克隆完成后，重启 Codex 即可自动发现并使用该技能。

### 方式二：安装到 agents 技能目录

```bash
git clone https://github.com/gpboyer2/open-ppt.git ~/.agents/skills/open-kimi-ppt
```

## 环境要求

使用 PPTX 导出和本地可视化编辑功能需要以下本地工具链：

1. **Node.js 18+**：运行 `node --version` 检查
2. **npm / npx**：随 Node.js 安装
3. **Python 3**：运行 `python3 --version` 检查
4. **Chrome / Chromium / Edge**：用于 PPTX 导出和视觉 QA

以下依赖在脚本运行时会自动安装（如果缺失）：
- **PyYAML**
- **agent-browser**（≥0.33.2，通过 npm 安装）
- **Pillow** + **websocket-client**（用于图片 QA）

导出时需要网络访问 `www.kimi.com` 和 `statics.moonshot.cn`。

## 目录结构

```
open-kimi-ppt/
├── SKILL.md                    # 技能定义与完整工作流
├── agents/
│   └── openai.yaml             # Codex/agent 接口配置
├── reference/
│   ├── pptd.md                 # PPTD 格式定义
│   ├── fonts.md                # 字体参考
│   ├── shapes.md               # 形状参考
│   ├── general-poster.md       # 海报/信息图参考
│   ├── slides_categories.md    # 幻灯片分类指南
│   ├── slides_categories/      # 各场景设计指南
│   └── design_system/          # 预设设计系统
└── scripts/
    ├── export_pptx.py          # PPTX 导出脚本
    ├── export_images.py        # 页面图片导出（视觉 QA）
    ├── export_image_pptx.py    # 兼容模式 PPTX 导出（图片转 PPTX）
    └── export_host.html        # 本地 SDK 宿主页面
```

## 使用方式

安装后，直接向你的 AI 助手下达 PPT 相关指令即可，例如：

- "帮我做一个关于 XX 主题的 PPT"
- "把这份文档转成演示文稿"
- "复刻这个 PPT 的风格"

AI 会自动识别并调用本技能完成 PPTD 创建、视觉 QA、PPTX 导出和本地交付。

## 许可证

MITNC-1.0（MIT + NO CLAUDE）—— 见 [LICENSE](LICENSE)。
