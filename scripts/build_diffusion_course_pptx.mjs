import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire("/Users/Andrew/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/.pnpm/pptxgenjs@4.0.1/node_modules/pptxgenjs/package.json");
const PptxGenJS = require("pptxgenjs");

const out = "/Users/Andrew/Desktop/AI-image/outputs/diffusion-course-ppt/diffusion-model-course.pptx";

const pptx = new PptxGenJS();
pptx.layout = "LAYOUT_WIDE";
pptx.author = "Codex";
pptx.company = "AI-image";
pptx.subject = "扩散模型课堂分享";
pptx.title = "扩散模型：AI 生图历史、原理与工程落地";
pptx.lang = "zh-CN";
pptx.theme = {
  headFontFace: "Songti SC",
  bodyFontFace: "PingFang SC",
  lang: "zh-CN",
};
pptx.defineLayout({ name: "LAYOUT_WIDE", width: 13.333, height: 7.5 });

const W = 13.333;
const H = 7.5;
const ink = "0A1F3D";
const inkTint = "152A4A";
const paper = "F1F3F5";
const paperTint = "E4E8EC";
const gold = "B08D57";
const blue = "6A98A6";
const serif = "Songti SC";
const sans = "PingFang SC";
const mono = "IBM Plex Mono";
const shape = pptx.ShapeType;

function svgData(svg) {
  return `data:image/svg+xml;base64,${Buffer.from(svg).toString("base64")}`;
}

function heroSvg(dark = true) {
  const bg = dark ? `#${ink}` : `#${paper}`;
  const line = dark ? "#f1f3f5" : "#0a1f3d";
  const accent = dark ? "#b08d57" : "#8aa6bc";
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900">
    <defs>
      <radialGradient id="g" cx="60%" cy="42%" r="68%">
        <stop offset="0%" stop-color="${accent}" stop-opacity="${dark ? .35 : .22}"/>
        <stop offset="52%" stop-color="#315a80" stop-opacity="${dark ? .22 : .14}"/>
        <stop offset="100%" stop-color="${bg}"/>
      </radialGradient>
      <filter id="n"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="2"/><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="table" tableValues="0 .08"/></feComponentTransfer></filter>
    </defs>
    <rect width="1600" height="900" fill="${bg}"/>
    <rect width="1600" height="900" fill="url(#g)"/>
    <rect width="1600" height="900" filter="url(#n)" opacity=".55"/>
    ${Array.from({ length: 10 }).map((_, i) => {
      const y = 105 + i * 78;
      return `<path d="M -80 ${y} C 280 ${y - 110}, 520 ${y + 120}, 850 ${y - 10} S 1280 ${y + 76}, 1700 ${y - 35}" fill="none" stroke="${line}" stroke-opacity="${dark ? .09 : .11}" stroke-width="${1 + i * .18}"/>`;
    }).join("")}
  </svg>`;
}

function base(slide, mode, meta, page, total = 15) {
  const dark = mode.includes("dark");
  slide.background = { color: dark ? ink : paper };
  if (mode.includes("hero")) slide.addImage({ data: svgData(heroSvg(dark)), x: 0, y: 0, w: W, h: H });
  else {
    slide.addShape(shape.rect, { x: 0, y: 0, w: W, h: H, fill: { color: dark ? inkTint : paperTint }, line: { transparency: 100 } });
    for (let i = 0; i < 6; i++) {
      slide.addShape(shape.line, { x: .45, y: 1.08 + i * .95, w: 12.4, h: 0, line: { color: dark ? "FFFFFF" : ink, transparency: dark ? 93 : 90, width: .45 } });
    }
  }
  const c = dark ? paper : ink;
  const m = dark ? "B8C6D4" : "5F7286";
  slide.addText(meta, { x: .46, y: .28, w: 7.2, h: .2, fontFace: mono, fontSize: 6.4, charSpace: 1.1, color: m, margin: 0 });
  slide.addText(`${String(page).padStart(2, "0")} / ${total}`, { x: 11.25, y: .28, w: 1.6, h: .2, fontFace: mono, fontSize: 6.4, charSpace: 1.1, color: m, align: "right", margin: 0 });
  slide.addText("AI Image · Diffusion Models", { x: .46, y: 7.05, w: 4.6, h: .18, fontFace: mono, fontSize: 6.2, charSpace: .8, color: m, margin: 0 });
  slide.addShape(shape.line, { x: .46, y: .66, w: 12.4, h: 0, line: { color: c, transparency: 84, width: .7 } });
}

function kicker(slide, t, x, y, dark) {
  slide.addText(t, { x, y, w: 5.8, h: .22, fontFace: mono, fontSize: 7.2, bold: true, color: dark ? gold : blue, charSpace: 1.3, margin: 0 });
}
function title(slide, t, x, y, w, size, dark, h = .72) {
  slide.addText(t, { x, y, w, h, fontFace: serif, fontSize: size, color: dark ? paper : ink, bold: true, fit: "shrink", breakLine: false, margin: 0 });
}
function lead(slide, t, x, y, w, dark, size = 12.5, h = .55) {
  slide.addText(t, { x, y, w, h, fontFace: sans, fontSize: size, color: dark ? "D8E2EC" : "344A60", fit: "shrink", breakLine: false, margin: 0 });
}
function card(slide, x, y, w, h, label, t, d, dark = false) {
  slide.addShape(shape.rect, { x, y, w, h, fill: { color: dark ? "102A49" : "FFFFFF", transparency: dark ? 4 : 0 }, line: { color: dark ? "FFFFFF" : ink, transparency: dark ? 83 : 86, width: .7 } });
  if (label) slide.addText(label, { x: x + .16, y: y + .16, w: w - .32, h: .16, fontFace: mono, fontSize: 6, charSpace: 1, color: dark ? "AFC1D1" : "63798D", margin: 0 });
  slide.addText(t, { x: x + .16, y: y + .46, w: w - .32, h: .28, fontFace: serif, fontSize: 13.5, bold: true, color: dark ? paper : ink, fit: "shrink", margin: 0 });
  slide.addText(d, { x: x + .16, y: y + .86, w: w - .32, h: h - 1.0, fontFace: sans, fontSize: 8.2, color: dark ? "D7E0E9" : "344A60", fit: "shrink", breakLine: false, margin: 0 });
}
function note(slide, text) {
  slide.addNotes(text);
}
function addListSlide({ mode = "light", meta, page, k, t, l, items, notes }) {
  const s = pptx.addSlide();
  const dark = mode.includes("dark");
  base(s, mode, meta, page);
  kicker(s, k, .72, .95, dark);
  title(s, t, .7, 1.22, 7.5, 34, dark);
  lead(s, l, .72, 2.04, 7.4, dark, 11.3, .48);
  items.forEach((it, i) => {
    const col = i % 3;
    const row = Math.floor(i / 3);
    card(s, .74 + col * 4.03, 3.03 + row * 1.62, 3.55, 1.25, it[0], it[1], it[2], dark);
  });
  note(s, notes);
}

// 1
{
  const s = pptx.addSlide();
  base(s, "hero dark", "Diffusion Models · Course Presentation", 1);
  kicker(s, "TEXT-TO-IMAGE · DIFFUSION MODELS", .75, 1.05, true);
  title(s, "扩散模型", .72, 1.42, 5.2, 54, true, .9);
  title(s, "AI 生图的历史、原理与本工程落地", .75, 2.45, 8.9, 26, true, .45);
  lead(s, "面向课堂分享：先讲为什么需要 AI 生图，再讲技术如何演进，最后把 Stable Diffusion 落回本地工程实现。", .78, 3.35, 6.6, true, 13, .7);
  slideMeta(s, ["扩散模型", "AI 生图", "工程落地"], true);
  note(s, "开场说明：今天不只是介绍 Stable Diffusion，而是回答 AI 生图为什么出现、扩散模型为什么成为主流、我们的工程如何把它变成一个本地工具。");
}
function slideMeta(s, arr, dark) {
  s.addText(arr.join("   ·   "), { x: .8, y: 4.55, w: 7.8, h: .2, fontFace: mono, fontSize: 7.2, color: dark ? "C8D4DF" : "536A80", charSpace: .9, margin: 0 });
}

addListSlide({
  page: 2, meta: "Roadmap · Course Structure", k: "结构总览", t: "分享结构",
  l: "从内容需求、生成模型历史、扩散原理到本地工程实现，按一条完整技术链路展开。",
  items: [
    ["01", "为什么出现", "内容需求、数据、算力和自然语言接口共同把生图推到台前。"],
    ["02", "历史与技术线", "从 VAE、GAN 到 diffusion：每条路线都在回答“如何学会生成”。"],
    ["03", "扩散模型原理", "前向加噪、反向去噪、噪声预测、条件引导。"],
    ["04", "Stable Diffusion", "latent space、VAE、U-Net、text encoder、scheduler。"],
    ["05", "本工程落地", "FastAPI、Prompt 组装、diffusers、本地模型、MPS 与输出流程。"],
    ["06", "总结与边界", "能做什么、为什么慢、下一步如何优化。"],
  ],
  notes: "告诉听众全程分为六部分。强调“历史、原理、工程”三层递进，降低听众对公式的焦虑。"
});

addListSlide({
  mode: "dark", page: 3, meta: "Context · Why Image Generation", k: "WHY NOW", t: "为什么需要 AI 生图",
  l: "AI 生图不是“模型突然会画画”，而是内容生产进入了高频、多版本、低成本试错的阶段。",
  items: [
    ["Demand", "内容需求爆炸", "社媒、电商、广告和课堂展示都需要大量视觉素材，而且常常要多风格、多尺寸、多版本。"],
    ["Data + Compute", "数据与算力成熟", "大规模图文数据、GPU/加速芯片、开源训练框架，使图像分布学习成为可能。"],
    ["Interface", "自然语言入口", "Prompt 把复杂视觉目标转成文字条件，让非专业用户也能控制生成方向。"],
  ],
  notes: "从需求侧讲起：社媒、电商、课堂展示都需要大量图，而且不是一张最终图，而是快速试方向。再讲数据、算力、自然语言接口共同成熟。"
});

{
  const s = pptx.addSlide(); base(s, "light", "History · Before Diffusion", 4);
  kicker(s, "不是从 Stable Diffusion 开始", .72, .95, false);
  title(s, "AI 生图的历史线索", .7, 1.22, 7.2, 34, false);
  lead(s, "从“手写规则画图”到“模型学习数据分布”，关键变化是图像不再只由人设计规则，而由模型从数据中学习规律。", .72, 2.03, 8.0, false, 11.3);
  [["早期", "规则与渲染", "程序化纹理、物理渲染、图像编辑工具：能生成图，但规则主要由人手写。"], ["2010s", "深度视觉兴起", "CNN 让模型能提取图像特征；大数据与 GPU 让端到端训练成为常态。"], ["2013-2014", "VAE / GAN", "生成模型开始学习潜空间或对抗式生成，图像质量显著提升。"], ["2020+", "Diffusion", "扩散模型用逐步去噪获得稳定训练和高质量细节，逐渐成为文生图主流。"]].forEach((r, i) => {
    s.addText(r[0], { x: .82, y: 3.1 + i * .7, w: 1.4, h: .26, fontFace: serif, fontSize: 16, bold: true, color: ink, margin: 0 });
    s.addText(r[1], { x: 2.55, y: 3.12 + i * .7, w: 2.0, h: .22, fontFace: serif, fontSize: 12, bold: true, color: ink, margin: 0 });
    s.addText(r[2], { x: 4.78, y: 3.08 + i * .7, w: 7.05, h: .32, fontFace: sans, fontSize: 9.4, color: "344A60", fit: "shrink", margin: 0 });
    s.addShape(shape.line, { x: .8, y: 3.62 + i * .7, w: 11.6, h: 0, line: { color: ink, transparency: 84, width: .6 } });
  });
  note(s, "把生图放入更长历史：早期是程序化图形和渲染，规则由人写；深度学习后模型开始学习特征；VAE/GAN 是重要阶段；扩散模型在 2020 年后因为质量和稳定性成为主流。");
}

{
  const s = pptx.addSlide(); base(s, "hero light", "Act I · Technical Evolution", 5);
  kicker(s, "ACT I", .75, 1.35, false);
  title(s, "技术路线", .72, 1.75, 5.2, 52, false);
  lead(s, "VAE、GAN、Autoregressive 与 Diffusion 是四条代表性生成路线；扩散模型在稳定性、质量与条件控制上形成优势。", .78, 2.9, 7.4, false, 13.2, .55);
  note(s, "过渡：下面先比较几条路线，不然直接讲 diffusion 会显得像凭空出现。");
}

addListSlide({
  mode: "dark", page: 6, meta: "Model Zoo · Generative Paths", k: "每种模型都在回答一个问题", t: "怎么学会生成图像？",
  l: "从 VAE、GAN、Autoregressive 到 Diffusion，每条路线都有自己的优点和瓶颈。",
  items: [
    ["Route", "VAE", "把图像压到潜空间，再从潜变量解码回图像；优点是结构清晰，缺点是容易模糊。"],
    ["Route", "GAN", "生成器和判别器对抗训练；优点是锐利，缺点是训练不稳定、可能模式崩塌。"],
    ["Route", "Autoregressive", "按序预测像素或 token；概率建模清楚，但高分辨率图像生成成本高。"],
    ["Route", "Diffusion", "先加噪破坏图像，再学习逐步去噪；训练稳定、细节好、容易接入条件。"],
  ],
  notes: "VAE：清晰的潜空间，但图像容易模糊。GAN：图像锐利但训练不稳定。Autoregressive：概率建模清楚但慢。Diffusion：训练稳定、细节好、条件控制自然。"
});

{
  const s = pptx.addSlide(); base(s, "light", "Core Idea · Distribution", 7);
  kicker(s, "DISTRIBUTION VIEW", .72, .95, false);
  title(s, "模型学的不是图片", .7, 1.22, 6.5, 34, false);
  lead(s, "它学的是“什么样的图像像真实数据”，以及“给定文本条件时，哪些图像更符合描述”。", .72, 2.04, 7.2, false, 11.6);
  card(s, .82, 3.25, 3.5, 1.45, "Unconditional", "learn p(x)", "无条件生成：只学习真实图像本身的分布。");
  card(s, 4.92, 3.25, 3.5, 1.45, "Conditional", "learn p(x | text)", "文生图：在文本条件下生成更符合描述的图像。");
  card(s, 9.02, 3.25, 3.5, 1.45, "Training", "match data distribution", "让模型产生的样本尽量接近真实图像分布。");
  s.addText("生成模型关注的不只是像素值，而是图片空间中的规律：物体形状、材质、光照、构图与语义关系。", { x: .85, y: 5.55, w: 11.2, h: .4, fontFace: serif, fontSize: 14, color: ink, fit: "shrink", margin: 0 });
  note(s, "讲清“模型学的是什么”：不是记住图片，而是学习真实图像分布。无条件生成是 p(x)，文生图是 p(x | text)。");
}

{
  const s = pptx.addSlide(); base(s, "dark", "Diffusion · Intuition", 8);
  kicker(s, "扩散模型的直觉", .72, .95, true);
  title(s, "先破坏，再复原", .7, 1.22, 6.2, 36, true);
  lead(s, "训练时把真实图像一步步加噪；生成时从随机噪声开始，模型一步步预测并去掉噪声。", .72, 2.04, 7.8, true, 11.6);
  const y1 = 3.15, y2 = 4.85;
  [["清晰图像", "x0 · real data", .75], ["逐步加噪", "forward diffusion", 4.65], ["随机噪声", "xT ~ N(0,I)", 8.55]].forEach(([a,b,x]) => card(s, x, y1, 2.8, 1.0, b, a, "", true));
  [["生成结果", "decoded image", .75], ["逐步去噪", "reverse denoising", 4.65], ["随机噪声", "sampling start", 8.55]].forEach(([a,b,x]) => card(s, x, y2, 2.8, 1.0, b, a, "", true));
  [3.75, 7.65].forEach(x => { s.addText("→", { x, y: 3.48, w: .5, h: .2, fontFace: serif, fontSize: 24, color: gold, margin: 0 }); s.addText("←", { x, y: 5.18, w: .5, h: .2, fontFace: serif, fontSize: 24, color: gold, margin: 0 }); });
  note(s, "用“先破坏，再复原”讲。前向过程不断加噪，把图片变成接近高斯噪声；反向过程由模型学习如何一步步去噪。");
}

addListSlide({
  page: 9, meta: "DDPM · Math Lite", k: "NOISE PREDICTION", t: "DDPM 的三句话",
  l: "DDPM 可以从噪声预测视角理解：前向加噪是固定过程，反向去噪由神经网络学习。",
  items: [
    ["1", "前向过程是固定的", "q(x_t | x_{t-1}) 按预设噪声表逐步给图像加高斯噪声。"],
    ["2", "反向过程是学习的", "神经网络 εθ(x_t,t,c) 预测当前图里混入的噪声，其中 c 可以是文本条件。"],
    ["3", "训练像“找噪声”", "常见简化目标是最小化预测噪声和真实噪声的差距：L = || ε - εθ(x_t,t,c) ||²。"],
  ],
  notes: "只讲够用的数学。前向加噪 q 是固定过程；反向去噪 p 是模型学习的过程；实际训练常让网络预测噪声 ε。"
});

{
  const s = pptx.addSlide(); base(s, "hero dark", "Act II · Stable Diffusion", 10);
  kicker(s, "ACT II", .75, 1.35, true);
  title(s, "Stable Diffusion", .72, 1.75, 8.3, 46, true);
  lead(s, "它真正重要的地方，是把扩散模型从“像素空间的重计算”搬到“latent 空间的可部署系统”。", .78, 2.92, 7.3, true, 13.2, .55);
  slideMeta(s, ["VAE", "U-Net", "Text Encoder", "Scheduler"], true);
  note(s, "过渡：DDPM 解释了扩散模型怎么生成，但真正让它适合普通设备使用的是 Stable Diffusion 背后的 latent diffusion。");
}

addListSlide({
  page: 11, meta: "Architecture · LDM", k: "文生图系统不是一个模型块", t: "Stable Diffusion 怎么工作",
  l: "文本决定方向，U-Net 负责去噪，scheduler 负责步伐，VAE 负责在图像和 latent 之间转换。",
  items: [
    ["01", "Prompt", "用户输入文本，系统改写成更稳定的英文视觉描述。"],
    ["02", "Text Encoder", "把文字变成向量，让模型知道“要生成什么”。"],
    ["03", "U-Net", "在 latent 空间反复预测噪声，通过 cross-attention 读取文本条件。"],
    ["04", "Scheduler", "决定每一步如何从 x_t 走向 x_{t-1}，控制采样轨迹。"],
    ["05", "VAE Decoder", "把 latent 表示解码回像素图像，保存为最终图片。"],
  ],
  notes: "按组件讲：Prompt 进入 text encoder；U-Net 在 latent 空间反复预测噪声；cross-attention 让图像生成读到文本条件；scheduler 控制采样步伐；VAE decoder 把 latent 还原为图片。"
});

addListSlide({
  mode: "dark", page: 12, meta: "Latent Space · Why Deployable", k: "为什么它适合本地工程", t: "在潜空间里去噪",
  l: "像素空间很大，直接对整张图做扩散非常贵；latent diffusion 先压缩，再生成，最后解码。",
  items: [
    ["Pixel Space", "直接在像素上扩散", "信息最完整，但每一步都要处理大尺寸图像，训练和推理成本高。"],
    ["Latent Space", "先压缩再去噪", "把图像变成更小的 latent 表示，U-Net 在低维空间工作，速度和显存压力更可控。"],
    ["Result", "质量与成本折中", "保留足够视觉语义，同时让本地部署、快速预览和产品化流程更现实。"],
  ],
  notes: "像素空间直接扩散计算量大。Stable Diffusion 先用 VAE 把图像压缩到 latent space，去噪发生在更小的空间里，再解码回像素。"
});

addListSlide({
  page: 13, meta: "Project · Local Implementation", k: "回到本工程", t: "技术如何落到代码",
  l: "本工程不是训练模型，而是把已有 Stable Diffusion 能力封装成一个本地可用的商业视觉生成工具。",
  items: [
    ["UI", "templates/index.html", "表单收集主题、平台、风格、卖点、颜色和补充说明。"],
    ["Server", "FastAPI + Jinja2", "用 Web 路由接收请求，并把图片结果渲染回页面。"],
    ["Prompt", "build_cover_prompt", "把结构化业务字段拼成紧凑英文 prompt，降低模型理解难度。"],
    ["Model", "AutoPipelineForText2Image", "根据模型配置自动加载文生图 pipeline。"],
    ["Runtime", "MPS / float32", "Apple Silicon 优先用 MPS，并用 float32 避免黑图和 NaN。"],
    ["Output", "outputs/*.png", "用 seed 与 batch_token 管理一组候选图和高清图。"],
  ],
  notes: "结合代码讲：templates/index.html 收集输入；FastAPI 提供 /generate、/generate-more、/generate-final；build_cover_prompt 整理 prompt；AutoPipelineForText2Image 加载模型；MPS + float32 处理 Apple Silicon 稳定性。"
});

addListSlide({
  mode: "dark", page: 14, meta: "Project · Runtime Flow", k: "RUNTIME FLOW", t: "一次生成请求",
  l: "从用户填写需求到图片返回，工程里是一条完整的本地推理闭环。",
  items: [
    ["01", "填写需求", "用户选择平台尺寸、风格预设，输入主题和卖点。"],
    ["02", "组装 Prompt", "中文关键词启发式改写，加入平台、风格、商业场景和负面词。"],
    ["03", "加载模型", "local_files_only=True，优先使用本地缓存，避免后台下载造成卡住。"],
    ["04", "采样生成", "预览用 sd-turbo 少步数；高清用 SDXL 更多步数和 guidance。"],
    ["05", "返回结果", "保存图片到 outputs/，Jinja2 或 API 状态把结果展示回前端。"],
  ],
  notes: "按流程讲用户体验：填写需求 -> prompt 组装 -> 本地加载模型 -> 预览生成 -> 继续补图或高清成图。强调先出 1 张预览降低等待成本。"
});

{
  const s = pptx.addSlide(); base(s, "hero light", "Close · Takeaways", 15);
  kicker(s, "TAKEAWAYS", .72, .95, false);
  title(s, "三句话总结", .7, 1.25, 6.2, 42, false);
  lead(s, "扩散模型不是魔法，而是一套从概率建模到工程封装的完整链路。", .72, 2.15, 6.6, false, 13);
  [["1", "AI 生图来自真实生产需求", "高频视觉内容、自然语言入口和开源生态共同推动它成为工具。"], ["2", "扩散模型的核心是逐步去噪", "训练学会预测噪声，推理从随机噪声反向恢复图像。"], ["3", "本工程做的是产品化封装", "FastAPI + diffusers + 本地缓存 + MPS，把模型能力变成可交互流程。"]].forEach((it, i) => card(s, 7.1, 1.38 + i * 1.28, 5.2, 1.02, `Takeaway ${it[0]}`, it[1], it[2], false));
  s.addText("References: Goodfellow 2014 GAN · Sohl-Dickstein 2015 Diffusion · Ho 2020 DDPM · Radford 2021 CLIP · Rombach 2022 LDM · Hugging Face Diffusers", { x: .75, y: 6.42, w: 11.8, h: .28, fontFace: mono, fontSize: 6.3, color: "5F7286", fit: "shrink", margin: 0 });
  note(s, "收束三点：AI 生图来自真实内容需求；扩散模型核心是逐步去噪；本工程做的是把模型能力产品化。最后邀请提问。");
}

await pptx.writeFile({ fileName: out });
console.log(out);
