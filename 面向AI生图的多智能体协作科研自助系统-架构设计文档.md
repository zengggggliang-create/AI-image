# 面向 AI 生图的多智能体协作科研自助系统架构设计文档

## 1. 项目概述

本项目是一个面向 AI 图像生成、参考图学习与本地自助创作的多智能体协作系统原型。系统以本地 FastAPI 服务为核心，集成 Diffusers 文生图模型、Transformers 视觉理解模型、参考图文件夹监听、Openverse 开放版权图像采集、结构化 Prompt 编排、历史生成管理和浏览器端交互界面。

系统目标是为科研人员、设计研究者或 AI 生图实验用户提供一个可本地运行、可持续学习参考图、可复用视觉经验、可快速生成并迭代图像方案的科研自助平台。

当前工程主要文件如下：

| 模块 | 文件/目录 | 说明 |
|---|---|---|
| 后端服务与智能体逻辑 | `app.py` | FastAPI 服务、图像生成、学习 Agent、联网采集 Agent、Prompt 组织、API 路由 |
| 前端界面 | `templates/index.html` | Vue 3 + Element Plus + ECharts 本地 Web UI |
| 依赖配置 | `requirements.txt` | Python、Diffusers、Transformers、FastAPI 等依赖 |
| 启动脚本 | `launch.command` | macOS 一键启动脚本 |
| 参考图输入 | `agent_inbox/` | 手动上传、Openverse 下载和自动联网学习图片目录 |
| Agent 记忆库 | `agent_data/memory.json` | 参考图分析后的结构化视觉记忆 |
| 生成输出 | `outputs/` | 预览图、高清图、PPT 输出等文件 |
| 开放图片来源记录 | `agent_inbox/*manifest.json` | Openverse/联网来源、许可、作者和下载信息 |

## 2. GitHub 代码链接

当前本地文件夹不是 Git 仓库，且项目内未检索到 GitHub remote 或仓库地址，因此无法生成真实 GitHub 链接。

代码链接占位：

```text
GitHub: 待项目发布到 GitHub 后替换为实际仓库地址
示例格式: https://github.com/<username>/<repository>
当前本地路径: /Users/Andrew/Desktop/20251393036-曾梁
```

发布到 GitHub 后，建议在本节替换为：

```markdown
GitHub 代码仓库：[面向 AI 生图的多智能体协作科研自助系统](https://github.com/<username>/<repository>)
```

## 3. 设计目标

1. 支持本地化 AI 生图实验，避免将科研素材和实验数据上传到外部平台。
2. 支持多智能体分工协作，包括需求理解、参考图学习、联网素材采集、视觉特征分析、记忆检索、Prompt 编排和图像生成。
3. 支持参考图持续学习，将本地文件夹和联网开放版权图片转化为可复用的视觉经验。
4. 支持面向科研实验的可追溯输出，记录模型、尺寸、随机种子、Prompt、参考图使用情况等元数据。
5. 支持快速预览与高清成图两级生成流程，提高实验迭代效率。
6. 支持结构化业务字段到生图 Prompt 的自动转换，降低非专业用户使用 AI 生图模型的门槛。

## 4. 总体架构

系统采用“本地 Web 应用 + 后台多智能体 + 本地文件型知识库 + 扩散模型推理”的架构。前端负责用户交互和状态展示；后端负责 API 编排、Agent 生命周期管理、模型调用和文件读写；后台线程负责参考图扫描与联网学习。

```mermaid
flowchart LR
    U["用户 / 科研人员"] --> UI["浏览器端 Web UI<br/>Vue + Element Plus + ECharts"]
    UI --> API["FastAPI 本地服务"]

    API --> PA["Prompt 编排 Agent"]
    API --> GA["图像生成 Agent"]
    API --> LA["文件夹学习 Agent"]
    API --> WA["联网素材学习 Agent"]

    WA --> OV["Openverse API<br/>开放版权图片"]
    WA --> INBOX["agent_inbox/auto-web"]
    UI --> UP["手动上传参考图"]
    UP --> INBOX

    LA --> VA["视觉理解 Agent<br/>BLIP / ViT / 视觉启发式"]
    VA --> MEM["agent_data/memory.json<br/>结构化视觉记忆"]

    PA --> MEM
    PA --> GA
    GA --> SD["Diffusers 文生图模型<br/>sd-turbo / SDXL"]
    SD --> OUT["outputs/<br/>生成图片与历史记录"]
    OUT --> UI
```

## 5. 多智能体角色划分

### 5.1 交互智能体：Web UI Agent

对应文件：`templates/index.html`

职责：

- 提供商业视觉/科研生图实验入口。
- 收集用户输入的主题、平台、风格、卖点、颜色、补充要求等结构化字段。
- 展示生成结果、历史图片、Agent 学习状态和最近学习样本。
- 调用后端 API 完成预览生成、继续生成、高清成图、手动扫描、联网学习和图片上传。

主要接口调用：

- `POST /api/generate`
- `POST /api/generate-more`
- `POST /api/generate-final`
- `POST /api/agent/scan`
- `POST /api/agent/download-now`
- `POST /api/agent/upload-images`
- `GET /api/state`

### 5.2 Prompt 编排智能体：Prompt Orchestration Agent

对应函数：

- `build_creative_brief`
- `build_cover_prompt`
- `build_agent_query`
- `build_agent_memory_context`
- `translate_fragment`
- `heuristic_translate_text`

职责：

- 将中文或英文用户需求转换为更适合文生图模型的英文 Prompt。
- 将平台模板、活动类型、风格模板、主色调、卖点和补充说明组合为统一生图指令。
- 根据用户主题从 Agent 记忆库中检索相似参考图经验。
- 生成面向模型的 `model_prompt` 和面向用户/实验记录的 `creative_brief`。
- 控制 Prompt 长度，减少过长描述导致的生成不稳定。

当前系统已内置常见中文业务词映射，例如汽车、宠物、家具、食品、美妆、数码、时尚、家居等场景。

### 5.3 文件夹学习智能体：Folder Learning Agent

对应类：`FolderLearningAgent`

职责：

- 监听 `agent_inbox/` 目录下的参考图片。
- 定期扫描新增、修改或删除的图片。
- 为图片生成指纹，避免重复分析。
- 调用视觉理解逻辑提取图片摘要。
- 将结构化学习结果写入 `agent_data/memory.json`。
- 提供学习状态、最近学习记录和相似记忆检索能力。

核心方法：

- `scan_once()`：执行一次完整扫描。
- `start()` / `stop()`：管理后台监听线程。
- `status_snapshot()`：返回学习状态。
- `recent_records()`：返回最近学习图片。
- `match_records()`：根据用户查询检索相关参考经验。

### 5.4 视觉理解智能体：Vision Understanding Agent

对应函数：

- `analyze_reference_image`
- `generate_agent_caption_result`
- `extract_palette_labels`
- `describe_light_and_contrast`
- `describe_orientation`
- `extract_subject_hint`

职责：

- 使用 BLIP 图像描述模型生成图片 caption。
- 在 BLIP 不可用时，使用 ViT 图像分类模型作为备选。
- 在视觉模型不可用时，使用文件名、目录分类、色板、亮度、对比度、尺寸方向等启发式信息。
- 提取参考图的主体、色彩、构图、光照、对比度、分类和关键词。
- 生成 `experience_prompt`，供后续生图 Prompt 复用。

记忆记录包含字段示例：

```json
{
  "relative_path": "auto-web/cars/example.webp",
  "width": 1024,
  "height": 768,
  "orientation": "landscape composition",
  "palette": ["gray", "blue"],
  "brightness": "balanced lighting",
  "contrast": "balanced contrast",
  "caption": "a car in a showroom",
  "subject_hint": "a car in a showroom",
  "summary": "a car in a showroom, gray, blue, landscape composition",
  "keywords": ["car", "showroom", "gray", "blue"],
  "experience_prompt": "learned subject a car in a showroom, color mood gray and blue, landscape composition, commercial reference image style"
}
```

### 5.5 联网素材学习智能体：Auto Web Image Learner

对应类：`AutoWebImageLearner`

职责：

- 周期性访问 Openverse API。
- 按汽车、宠物、家具、食品、美妆、数码、时尚、家居等分类搜索开放版权图片。
- 下载商业可用、非成人内容图片到 `agent_inbox/auto-web/`。
- 校验图片有效性。
- 记录图片来源、许可、作者、下载地址和 Openverse ID。
- 下载成功后立即触发 `FolderLearningAgent.scan_once()`，让系统自动吸收新视觉经验。

核心方法：

- `run_once()`：执行一次联网素材采集。
- `_search_openverse()`：调用 Openverse 搜索。
- `_download_item()`：下载并校验图片。
- `status_snapshot()`：返回联网学习状态。

相关环境变量：

| 变量 | 默认值 | 说明 |
|---|---:|---|
| `AUTO_WEB_LEARNING_ENABLED` | `1` | 是否启用自动联网学习 |
| `AUTO_WEB_DOWNLOAD_INTERVAL` | `3600` | 自动下载间隔，单位秒 |
| `AUTO_WEB_DOWNLOAD_BATCH` | `8` | 每轮下载图片数量 |
| `AUTO_WEB_MAX_IMAGES` | `1000` | 自动学习图片上限 |

### 5.6 图像生成智能体：Image Generation Agent

对应函数：

- `load_pipeline`
- `generate_image_variants`
- `build_variant_prompt`
- `render_metadata`

职责：

- 加载本地 Diffusers 文生图 Pipeline。
- 根据预览/高清模式选择不同模型、步数和 guidance scale。
- 使用固定随机种子生成可复现实验结果。
- 为同一批任务生成多个变体。
- 保存图片到 `outputs/`。
- 记录模型、设备、步数、尺寸、Prompt、负向 Prompt、Agent 参考数量等元数据。

生成模式：

| 模式 | 默认模型 | 默认步数 | 用途 |
|---|---|---:|---|
| 快速预览 | `stabilityai/sd-turbo` | 1-4 | 快速判断方向 |
| 高清成图 | `stabilityai/stable-diffusion-xl-base-1.0` | 24 | 输出最终图 |

## 6. 核心业务流程

### 6.1 参考图学习流程

```mermaid
sequenceDiagram
    participant User as 用户
    participant UI as Web UI
    participant API as FastAPI
    participant Learn as FolderLearningAgent
    participant Vision as 视觉理解模块
    participant Mem as memory.json

    User->>UI: 上传参考图 / 放入 agent_inbox
    UI->>API: POST /api/agent/upload-images 或 /api/agent/scan
    API->>Learn: scan_once()
    Learn->>Learn: 遍历图片并计算 fingerprint
    Learn->>Vision: analyze_reference_image()
    Vision-->>Learn: 主体、色板、构图、亮度、关键词
    Learn->>Mem: 写入结构化记忆
    API-->>UI: 返回学习状态和最近学习图片
```

### 6.2 联网自学习流程

```mermaid
sequenceDiagram
    participant Web as AutoWebImageLearner
    participant Openverse as Openverse API
    participant Inbox as agent_inbox/auto-web
    participant Manifest as auto_web_source_manifest.json
    participant Learn as FolderLearningAgent

    Web->>Openverse: 按分类搜索开放版权图片
    Openverse-->>Web: 返回图片列表与许可信息
    Web->>Inbox: 下载并保存图片
    Web->>Manifest: 写入来源、作者、许可、下载记录
    Web->>Learn: 触发 scan_once()
    Learn->>Learn: 提取视觉经验并更新 memory.json
```

### 6.3 生图生成流程

```mermaid
sequenceDiagram
    participant User as 用户
    participant UI as Web UI
    participant API as FastAPI
    participant Prompt as Prompt 编排 Agent
    participant Mem as Agent 记忆库
    participant Gen as 图像生成 Agent
    participant Out as outputs/

    User->>UI: 输入主题、平台、风格、颜色等
    UI->>API: POST /api/generate
    API->>Prompt: build_cover_prompt()
    Prompt->>Mem: match_records()
    Mem-->>Prompt: 返回相关参考图经验
    Prompt-->>API: 返回 model_prompt 和生成参数
    API->>Gen: generate_image_variants()
    Gen->>Gen: 加载 Diffusers Pipeline
    Gen->>Out: 保存生成图片
    API-->>UI: 返回图片 URL、seed、metadata
```

## 7. 数据与存储设计

系统采用轻量级本地文件存储，适合科研原型、个人实验和离线演示。

### 7.1 输入数据

| 数据 | 路径 | 说明 |
|---|---|---|
| 手动上传图片 | `agent_inbox/manual-upload/` | 用户上传的研究参考图 |
| 自动联网图片 | `agent_inbox/auto-web/` | Openverse 下载的开放版权参考图 |
| Openverse 示例数据 | `agent_inbox/openverse/` | 手动脚本下载的开放参考图 |

### 7.2 记忆数据

| 数据 | 路径 | 说明 |
|---|---|---|
| 视觉记忆库 | `agent_data/memory.json` | 图片分析后的结构化 Agent 记忆 |
| 联网来源记录 | `agent_inbox/auto_web_source_manifest.json` | 自动联网学习图片的来源和许可 |
| Openverse 来源记录 | `agent_inbox/openverse_source_manifest.json` | 脚本下载图片的来源和许可 |

### 7.3 输出数据

| 数据 | 路径 | 命名规则 |
|---|---|---|
| 预览图 | `outputs/` | `generated-<batch>-<seed>.png` |
| 高清图 | `outputs/` | `final-<batch>-<seed>.png` |
| PPT/课程输出 | `outputs/*ppt*` | 项目扩展输出 |

## 8. API 设计

| 方法 | 路径 | 功能 |
|---|---|---|
| `GET` | `/` | 返回主页面 |
| `GET` | `/api/state` | 获取运行状态、Agent 状态、历史图片和表单默认值 |
| `POST` | `/api/generate` | 生成 1 张快速预览图 |
| `POST` | `/api/generate-more` | 在同一批次继续生成剩余 3 张候选图 |
| `POST` | `/api/generate-final` | 使用高清模型生成最终图 |
| `POST` | `/api/agent/scan` | 手动触发参考图扫描 |
| `POST` | `/api/agent/download-now` | 手动触发一次联网学习 |
| `POST` | `/api/agent/upload-images` | 上传参考图片并立即学习 |
| `GET` | `/outputs/*` | 访问生成结果 |
| `GET` | `/agent-inbox/*` | 访问参考图缩略展示 |

系统同时保留了表单提交版路由，例如 `/generate`、`/generate-more`、`/generate-final`、`/agent/scan` 和 `/agent/download-now`，用于兼容非纯 Ajax 的交互方式。

## 9. 模型与运行环境

### 9.1 主要依赖

| 依赖 | 用途 |
|---|---|
| FastAPI / Uvicorn | 本地 Web 服务 |
| Diffusers | 文生图 Pipeline |
| Torch | 模型推理后端 |
| Transformers | BLIP、ViT、可选翻译模型 |
| Pillow | 图片读取、校验、色板和尺寸分析 |
| Jinja2 | HTML 模板渲染 |
| python-multipart | 图片上传 |

### 9.2 推理设备

系统通过 `get_runtime()` 自动检测 Apple Silicon MPS。如果可用，使用 `mps`；否则回退到 CPU。当前实现中 Apple Silicon 使用 `torch.float32`，用于避免部分 fp16 模型在 MPS 上生成黑图或 NaN。

### 9.3 关键环境变量

| 变量 | 默认值 | 说明 |
|---|---|---|
| `APP_HOST` | `127.0.0.1` | 服务监听地址 |
| `APP_PORT` | 自动寻找空闲端口 | 服务端口 |
| `PREVIEW_MODEL_ID` | `stabilityai/sd-turbo` | 快速预览模型 |
| `FINAL_MODEL_ID` | `stabilityai/stable-diffusion-xl-base-1.0` | 高清成图模型 |
| `FINAL_INFERENCE_STEPS` | `24` | 高清生成步数 |
| `GUIDANCE_SCALE` | `2.0` | 预览提示词引导强度 |
| `FINAL_GUIDANCE_SCALE` | `5.5` | 高清提示词引导强度 |
| `ENABLE_AGENT_CAPTION_MODEL` | `1` | 是否启用 BLIP caption |
| `ENABLE_AGENT_VISION_MODEL` | `1` | 是否启用 ViT 分类 |
| `AGENT_SCAN_INTERVAL` | `6` | 文件夹扫描间隔 |
| `ENABLE_TRANSLATION_MODEL` | `0` | 是否启用翻译模型 |

## 10. 前端界面设计

前端采用单页式本地应用界面，包含三个主要页面：

1. 商业视觉生成：用户输入需求，生成预览图、继续生成更多候选图或输出高清图。
2. Agent 学习状态：展示已学习图片数量、视觉识别状态、扫描间隔、联网学习状态、路径信息和最近学习样本。
3. 历史生成：集中展示最近输出的图片，支持下载。

前端技术栈：

- Vue 3：状态管理与交互。
- Element Plus：表单、按钮、抽屉、提示、描述列表。
- ECharts：学习概览图表。
- Jinja2：注入后端初始状态。

## 11. 安全性与合规设计

1. 本地优先：服务默认监听 `127.0.0.1`，适合个人本机科研实验。
2. 开放版权素材：联网学习使用 Openverse API，并筛选 `license_type=commercial` 与 `mature=false`。
3. 来源可追溯：自动下载图片会记录来源页面、下载地址、许可、作者、Openverse ID 等信息。
4. 图片有效性校验：下载和上传图片均通过 Pillow 校验，避免无效文件进入记忆库。
5. Prompt 负面约束：生成时统一加入 `NEGATIVE_PROMPT`，降低文字、水印、低质量和主体畸变风险。
6. 本地模型优先：模型加载使用 `local_files_only=True`，避免推理时隐式联网下载导致不可控等待。

## 12. 可扩展科研方向

当前项目已经具备多智能体协作系统的核心雏形。面向科研自助系统，可以继续扩展以下方向：

1. 实验管理 Agent：记录每次实验的任务目标、模型版本、参数、Prompt、输出图和人工评分。
2. 自动评价 Agent：引入 CLIP、ImageReward、Aesthetic Predictor 或自定义打分器，对图像质量、主题匹配度和风格一致性进行量化评价。
3. 数据集管理 Agent：支持按研究主题建立数据集、标签体系、训练/验证划分和版权审计。
4. 多模型对比 Agent：支持 SDXL、Flux、LoRA、ControlNet、IP-Adapter 等多模型横向对比。
5. 论文辅助 Agent：根据实验记录自动生成图表、方法描述、消融实验表格和论文附录。
6. 协同标注 Agent：支持多人标注参考图风格、主体、构图、颜色和可用性。
7. 检索增强生成：将当前关键词匹配升级为向量检索，使用 CLIP embedding 或多模态向量库提升参考图召回质量。
8. 任务队列与并发调度：将当前同步生成升级为后台任务队列，支持长任务、取消、重试和 GPU 资源管理。

## 13. 部署与运行

### 13.1 安装依赖

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 13.2 启动系统

方式一：直接运行 Python 服务。

```bash
source .venv/bin/activate
python app.py
```

方式二：macOS 双击或执行启动脚本。

```bash
./launch.command
```

启动后系统会自动选择空闲端口，并打开本地浏览器页面，例如：

```text
http://127.0.0.1:<port>
```

### 13.3 模型准备

由于 `load_pipeline()` 使用 `local_files_only=True`，首次运行前需要确保模型已下载到本机缓存。默认需要：

- `stabilityai/sd-turbo`
- `stabilityai/stable-diffusion-xl-base-1.0`
- 可选：`Salesforce/blip-image-captioning-base`
- 可选：`google/vit-base-patch16-224`
- 可选：`Helsinki-NLP/opus-mt-zh-en`

## 14. 架构特点总结

本系统不是单纯的文生图 Demo，而是围绕“用户需求输入、参考素材学习、视觉经验沉淀、记忆检索增强、可复现实验输出”形成的本地多智能体协作闭环。其核心价值体现在：

1. 以本地 FastAPI 服务统一调度多个智能体。
2. 以 `agent_inbox/` 和 `memory.json` 构建轻量级视觉经验库。
3. 以自动联网学习与手动上传结合，持续扩展参考图来源。
4. 以 Prompt 编排 Agent 将结构化科研/设计需求转换为模型友好的生成指令。
5. 以 Diffusers 生成 Agent 支持快速预览和高清输出两阶段实验流程。
6. 以来源 manifest 和 metadata 提升科研实验的可追溯性。

因此，该工程可以作为“面向 AI 生图的多智能体协作科研自助系统”的原型实现，也可以继续扩展为面向论文实验、视觉设计研究、生成式 AI 教学或企业内部素材研究的平台。
