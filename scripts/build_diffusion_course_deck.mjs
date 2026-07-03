import fs from "node:fs";
import path from "node:path";

const root = "/Users/Andrew/Desktop/AI-image";
const skillRoot = "/Users/Andrew/.codex/skills/guizang-ppt-skill";
const outDir = path.join(root, "outputs/diffusion-course-ppt/ppt");
const assetDir = path.join(outDir, "assets");
const imageDir = path.join(outDir, "images");
const total = 15;

fs.mkdirSync(assetDir, { recursive: true });
fs.mkdirSync(imageDir, { recursive: true });
fs.copyFileSync(path.join(skillRoot, "assets/motion.min.js"), path.join(assetDir, "motion.min.js"));

const template = fs.readFileSync(path.join(skillRoot, "assets/template.html"), "utf8");

const theme = `--ink:#0a1f3d;
    --ink-rgb:10,31,61;
    --paper:#f1f3f5;
    --paper-rgb:241,243,245;
    --paper-tint:#e4e8ec;
    --ink-tint:#152a4a;`;

const customCss = `
  /* Course-specific additions: defined here so slides do not rely on undefined classes. */
  .course-card{border:1px solid currentColor;border-color:rgba(127,127,127,.28);padding:2.2vh 1.7vw;background:rgba(255,255,255,.045);min-height:0}
  .slide.light .course-card{background:rgba(var(--ink-rgb),.035)}
  .course-card .eyebrow{font-family:var(--mono);font-size:10px;letter-spacing:.22em;text-transform:uppercase;opacity:.55;margin-bottom:1.2vh}
  .course-card .title{font-family:var(--serif-zh);font-weight:700;font-size:1.55vw;line-height:1.25;margin-bottom:1vh}
  .course-card .desc{font-family:var(--sans-zh);font-size:1.03vw;line-height:1.65;opacity:.78}
  .course-card.compact{padding:1.55vh 1.2vw}
  .course-card.compact .title{font-size:1.25vw}
  .course-card.compact .desc{font-size:.9vw}
  .timeline{display:grid;grid-template-columns:1.05fr 1.2fr 2.5fr;gap:0;border-top:1px solid rgba(127,127,127,.32)}
  .timeline>div{padding:1.45vh 1.1vw;border-bottom:1px solid rgba(127,127,127,.25);font-size:1vw;line-height:1.45}
  .timeline .year{font-family:var(--serif-en);font-size:1.6vw;font-weight:700}
  .timeline .name{font-family:var(--serif-zh);font-weight:700}
  .timeline .why{font-family:var(--sans-zh);opacity:.78}
  .flow{display:grid;grid-template-columns:repeat(5,1fr);gap:1.1vw;align-items:stretch}
  .flow .step{border:1px solid currentColor;border-color:rgba(127,127,127,.28);padding:2vh 1vw;min-height:18vh;position:relative;background:rgba(255,255,255,.04)}
  .slide.light .flow .step{background:rgba(var(--ink-rgb),.035)}
  .flow .step-nb{font-family:var(--serif-en);font-size:2.8vw;line-height:1;opacity:.35}
  .flow .step-title{font-family:var(--serif-zh);font-size:1.35vw;font-weight:700;margin-top:1vh}
  .flow .step-desc{font-family:var(--sans-zh);font-size:.86vw;line-height:1.55;opacity:.75;margin-top:1vh}
  .eq{font-family:var(--mono);font-size:1.12vw;line-height:1.8;padding:2vh 1.5vw;border:1px solid rgba(127,127,127,.28);background:rgba(255,255,255,.045)}
  .slide.light .eq{background:rgba(var(--ink-rgb),.04)}
  .node-row{display:grid;grid-template-columns:1fr .28fr 1fr .28fr 1fr;gap:.8vw;align-items:center}
  .node{border:1px solid rgba(127,127,127,.32);padding:2.2vh 1.2vw;text-align:center;background:rgba(255,255,255,.045)}
  .slide.light .node{background:rgba(var(--ink-rgb),.035)}
  .node .name{font-family:var(--serif-zh);font-size:1.45vw;font-weight:700}
  .node .sub{font-family:var(--mono);font-size:10px;letter-spacing:.14em;opacity:.55;margin-top:1vh;text-transform:uppercase}
  .arrow{font-family:var(--serif-en);font-size:2.4vw;text-align:center;opacity:.55}
  .quote-line{display:block;font-family:var(--serif-zh);font-size:3.9vw;line-height:1.25;font-weight:700}
  .source-list{font-family:var(--sans-zh);font-size:.9vw;line-height:1.55;opacity:.78}
  .source-list a{color:inherit;text-decoration:none;border-bottom:1px solid rgba(127,127,127,.4)}
  .code-ref{font-family:var(--mono);font-size:.9vw;line-height:1.5;opacity:.75}
`;

function chrome(left, page) {
  return `<div class="chrome"><div>${left}</div><div>${page} / ${total}</div></div>`;
}

function foot(left, right = "AI Image · Diffusion Models") {
  return `<div class="foot"><div>${left}</div><div>${right}</div></div>`;
}

function section(cls, left, page, body, footer, attrs = "") {
  return `<section class="slide ${cls}" ${attrs}>
  ${chrome(left, String(page).padStart(2, "0"))}
  ${body}
  ${foot(footer)}
</section>`;
}

const slides = [
section("hero dark", "Graduate Seminar · 15-20 min", 1, `
  <div class="frame" style="display:grid;gap:4vh;align-content:center;min-height:80vh">
    <div class="kicker" data-anim>Text-to-Image · Diffusion Models</div>
    <h1 class="h-hero" style="font-size:9.2vw;white-space:nowrap" data-anim>扩散模型</h1>
    <h2 class="h-sub" data-anim>AI 生图的历史、原理与本工程落地</h2>
    <p class="lead" style="max-width:63vw" data-anim>面向课堂分享：先讲为什么需要 AI 生图，再讲技术如何演进，最后把 Stable Diffusion 落回本地工程实现。</p>
    <div class="meta-row" data-anim><span>研一课堂分享</span><span>·</span><span>建议时长 18 分钟</span><span>·</span><span>主题：靛蓝瓷</span></div>
  </div>
`, "开场 · 从问题进入技术"),

section("light", "Roadmap · Talk Control", 2, `
  <div class="frame" style="padding-top:5vh">
    <div class="kicker" data-anim>先给听众一张地图</div>
    <h2 class="h-xl" style="font-size:5.4vw" data-anim>18 分钟路线</h2>
    <p class="lead" style="max-width:70vw;margin-top:1.8vh" data-anim>这不是模型名词堆叠，而是一条从“需求”到“算法”再到“工程”的解释链。</p>
    <div class="grid-6" style="margin-top:5vh">
      ${[
        ["01", "为什么出现", "内容需求、数据、算力和自然语言接口共同把生图推到台前。"],
        ["02", "历史与技术线", "从 VAE、GAN 到 diffusion：每条路线都在回答“如何学会生成”。"],
        ["03", "扩散模型原理", "前向加噪、反向去噪、噪声预测、条件引导。"],
        ["04", "Stable Diffusion", "latent space、VAE、U-Net、text encoder、scheduler。"],
        ["05", "本工程落地", "FastAPI、Prompt 组装、diffusers、本地模型、MPS 与输出流程。"],
        ["06", "总结与边界", "能做什么、为什么慢、下一步如何优化。"],
      ].map(([n,t,d]) => `<div class="stat-card" data-anim><div class="stat-label">Part ${n}</div><div class="stat-nb" style="font-size:2.3vw">${t}</div><div class="stat-note">${d}</div></div>`).join("")}
    </div>
  </div>
`, "建议每部分 2-4 分钟"),

section("dark", "Context · Why Image Generation", 3, `
  <div class="frame grid-2-7-5" style="padding-top:6vh">
    <div style="display:flex;flex-direction:column;justify-content:space-between;gap:3vh">
      <div>
        <div class="kicker" data-anim>WHY NOW</div>
        <h2 class="h-xl" style="font-size:5.8vw" data-anim>为什么需要 AI 生图</h2>
        <p class="lead" style="margin-top:3vh" data-anim>AI 生图不是“模型突然会画画”，而是内容生产进入了高频、多版本、低成本试错的阶段。</p>
      </div>
      <div class="callout" data-anim>
        <span class="q-big">当图片从“最终交付物”变成“快速沟通草稿”，生成模型就有了真实需求。</span>
        <div class="callout-src">Demand Pull · Not Only Tech Push</div>
      </div>
    </div>
    <div class="grid-3" style="align-content:center;gap:2vw">
      <div class="course-card" data-anim><div class="eyebrow">Demand</div><div class="title">内容需求爆炸</div><div class="desc">社媒、电商、广告和课堂展示都需要大量视觉素材，而且常常要多风格、多尺寸、多版本。</div></div>
      <div class="course-card" data-anim><div class="eyebrow">Data + Compute</div><div class="title">数据与算力成熟</div><div class="desc">大规模图文数据、GPU/加速芯片、开源训练框架，使图像分布学习成为可能。</div></div>
      <div class="course-card" data-anim><div class="eyebrow">Interface</div><div class="title">自然语言入口</div><div class="desc">Prompt 把复杂视觉目标转成文字条件，让非专业用户也能控制生成方向。</div></div>
    </div>
  </div>
`, "产生原因 · 需求、数据、算力、接口"),

section("light", "History · Before Diffusion", 4, `
  <div class="frame" style="padding-top:5vh">
    <div class="kicker" data-anim>不是从 Stable Diffusion 开始</div>
    <h2 class="h-xl" style="font-size:5.4vw" data-anim>AI 生图的历史线索</h2>
    <p class="lead" style="max-width:75vw;margin-top:1.6vh" data-anim>从“手写规则画图”到“模型学习数据分布”，关键变化是：图像不再只由人设计规则，而由模型从数据中学习规律。</p>
    <div class="timeline" style="margin-top:5vh" data-anim>
      <div class="year">早期</div><div class="name">规则与渲染</div><div class="why">程序化纹理、物理渲染、图像编辑工具：能生成图，但规则主要由人手写。</div>
      <div class="year">2010s</div><div class="name">深度视觉兴起</div><div class="why">CNN 让模型能提取图像特征；大数据与 GPU 让端到端训练成为常态。</div>
      <div class="year">2013-2014</div><div class="name">VAE / GAN</div><div class="why">生成模型开始学习“潜空间”或“对抗式生成”，图像质量显著提升。</div>
      <div class="year">2020+</div><div class="name">Diffusion</div><div class="why">扩散模型用逐步去噪获得稳定训练和高质量细节，逐渐成为文生图主流路线。</div>
    </div>
  </div>
`, "历史铺垫 · 从规则到分布学习"),

section("hero light", "Act I · Technical Evolution", 5, `
  <div class="frame" style="display:grid;gap:6vh;align-content:center;min-height:80vh">
    <div class="kicker" data-anim>Act I</div>
    <h1 class="h-hero" style="font-size:8vw;white-space:nowrap" data-anim>技术路线</h1>
    <p class="lead" style="max-width:62vw" data-anim>先把几条生成模型路线放在同一张地图里，再解释扩散模型为什么胜出。</p>
  </div>
`, "章节幕封 · 技术历程"),

section("dark", "Model Zoo · Generative Paths", 6, `
  <div class="frame" style="padding-top:5vh">
    <div class="kicker" data-anim>每种模型都在回答一个问题</div>
    <h2 class="h-xl" style="font-size:5vw" data-anim>怎么学会生成图像？</h2>
    <div class="grid-4" style="margin-top:5vh">
      ${[
        ["VAE", "把图像压到潜空间，再从潜变量解码回图像；优点是结构清晰，缺点是容易模糊。"],
        ["GAN", "生成器和判别器对抗训练；优点是锐利，缺点是训练不稳定、可能模式崩塌。"],
        ["Autoregressive", "按序预测像素或 token；概率建模清楚，但高分辨率图像生成成本高。"],
        ["Diffusion", "先加噪破坏图像，再学习逐步去噪；训练稳定、细节好、容易接入条件。"],
      ].map(([t,d]) => `<div class="course-card" data-anim><div class="eyebrow">Route</div><div class="title">${t}</div><div class="desc">${d}</div></div>`).join("")}
    </div>
  </div>
`, "生成模型对比 · VAE / GAN / AR / Diffusion"),

section("light", "Core Idea · Distribution", 7, `
  <div class="frame grid-2-6-6" style="padding-top:6vh">
    <div>
      <div class="kicker" data-anim>先抓住一个核心</div>
      <h2 class="h-xl" style="font-size:5.2vw" data-anim>模型学的不是图片</h2>
      <p class="lead" style="margin-top:3vh" data-anim>它学的是“什么样的图像像真实数据”，以及“给定文本条件时，哪些图像更符合描述”。</p>
    </div>
    <div style="display:grid;gap:2vh;align-content:center">
      <div class="eq" data-anim>无条件生成：learn p(x)<br>给定文本生成：learn p(x | text)<br>训练目标：让模型产生的样本接近真实图像分布</div>
      <div class="callout" data-anim>讲解时可以这样说：模型不是把训练集图片复制出来，而是在学习图片空间中的规律，比如物体形状、材质、光照、构图和语义关系。</div>
    </div>
  </div>
`, "概念桥梁 · 数据分布与条件生成"),

section("dark", "Diffusion · Intuition", 8, `
  <div class="frame" style="padding-top:5vh">
    <div class="kicker" data-anim>扩散模型的直觉</div>
    <h2 class="h-xl" style="font-size:5.4vw" data-anim>先破坏，再复原</h2>
    <p class="lead" style="max-width:76vw;margin-top:1.6vh" data-anim>训练时把真实图像一步步加噪；生成时从随机噪声开始，模型一步步预测并去掉噪声。</p>
    <div class="node-row" style="margin-top:6vh">
      <div class="node" data-anim><div class="name">清晰图像</div><div class="sub">x0 · real data</div></div>
      <div class="arrow" data-anim>→</div>
      <div class="node" data-anim><div class="name">逐步加噪</div><div class="sub">forward diffusion</div></div>
      <div class="arrow" data-anim>→</div>
      <div class="node" data-anim><div class="name">随机噪声</div><div class="sub">xT ~ N(0, I)</div></div>
    </div>
    <div class="node-row" style="margin-top:3vh">
      <div class="node" data-anim><div class="name">生成结果</div><div class="sub">decoded image</div></div>
      <div class="arrow" data-anim>←</div>
      <div class="node" data-anim><div class="name">逐步去噪</div><div class="sub">reverse denoising</div></div>
      <div class="arrow" data-anim>←</div>
      <div class="node" data-anim><div class="name">随机噪声</div><div class="sub">sampling start</div></div>
    </div>
  </div>
`, "扩散直觉 · forward / reverse"),

section("light", "DDPM · Math Lite", 9, `
  <div class="frame grid-2-6-6" style="padding-top:6vh">
    <div>
      <div class="kicker" data-anim>公式只讲到够用</div>
      <h2 class="h-xl" style="font-size:5vw" data-anim>DDPM 的三句话</h2>
      <p class="lead" style="margin-top:3vh" data-anim>课堂上不需要推完整 ELBO，但要让听众知道训练目标到底是什么。</p>
    </div>
    <div style="display:grid;gap:1.6vh">
      <div class="course-card compact" data-anim><div class="title">1. 前向过程是固定的</div><div class="desc">q(x_t | x_{t-1}) 按预设噪声表逐步给图像加高斯噪声。</div></div>
      <div class="course-card compact" data-anim><div class="title">2. 反向过程是学习的</div><div class="desc">神经网络 εθ(x_t, t, c) 预测当前图里混入的噪声，其中 c 可以是文本条件。</div></div>
      <div class="course-card compact" data-anim><div class="title">3. 训练像“找噪声”</div><div class="desc">常见简化目标是最小化预测噪声和真实噪声的差距：L = || ε - εθ(x_t,t,c) ||²。</div></div>
    </div>
  </div>
`, "DDPM · 噪声预测视角"),

section("hero dark", "Act II · Stable Diffusion", 10, `
  <div class="frame" style="display:grid;gap:5vh;align-content:center;min-height:80vh">
    <div class="kicker" data-anim>Act II</div>
    <h1 class="h-hero" style="font-size:7.4vw;white-space:nowrap" data-anim>Stable Diffusion</h1>
    <p class="lead" style="max-width:66vw" data-anim>它真正重要的地方，是把扩散模型从“像素空间的重计算”搬到“latent 空间的可部署系统”。</p>
    <div class="meta-row" data-anim><span>VAE</span><span>·</span><span>U-Net</span><span>·</span><span>Text Encoder</span><span>·</span><span>Scheduler</span></div>
  </div>
`, "章节幕封 · 从原理到系统"),

section("light", "Architecture · LDM", 11, `
  <div class="frame" style="padding-top:5vh">
    <div class="kicker" data-anim>文生图系统不是一个模型块</div>
    <h2 class="h-xl" style="font-size:5vw" data-anim>Stable Diffusion 怎么工作</h2>
    <div class="flow" style="margin-top:5vh">
      ${[
        ["01", "Prompt", "用户输入文本，系统改写成更稳定的英文视觉描述。"],
        ["02", "Text Encoder", "把文字变成向量，让模型知道“要生成什么”。"],
        ["03", "U-Net", "在 latent 空间反复预测噪声，通过 cross-attention 读取文本条件。"],
        ["04", "Scheduler", "决定每一步如何从 x_t 走向 x_{t-1}，控制采样轨迹。"],
        ["05", "VAE Decoder", "把 latent 表示解码回像素图像，保存为最终图片。"],
      ].map(([n,t,d]) => `<div class="step" data-anim><div class="step-nb">${n}</div><div class="step-title">${t}</div><div class="step-desc">${d}</div></div>`).join("")}
    </div>
    <div class="callout" style="margin-top:3vh" data-anim>一句话：文本决定方向，U-Net 负责去噪，scheduler 负责步伐，VAE 负责在图像和 latent 之间转换。</div>
  </div>
`, "LDM 架构 · 组件分工"),

section("dark", "Latent Space · Why Deployable", 12, `
  <div class="frame grid-2-6-6" style="padding-top:6vh">
    <div>
      <div class="kicker" data-anim>为什么它适合本地工程</div>
      <h2 class="h-xl" style="font-size:5.1vw" data-anim>在潜空间里去噪</h2>
      <p class="lead" style="margin-top:3vh" data-anim>像素空间很大，直接对整张图做扩散非常贵；latent diffusion 先压缩，再生成，最后解码。</p>
    </div>
    <div style="display:grid;gap:2vh;align-content:center">
      <div class="course-card" data-anim><div class="eyebrow">Pixel Space</div><div class="title">直接在像素上扩散</div><div class="desc">信息最完整，但每一步都要处理大尺寸图像，训练和推理成本高。</div></div>
      <div class="course-card" data-anim><div class="eyebrow">Latent Space</div><div class="title">先压缩再去噪</div><div class="desc">把图像变成更小的 latent 表示，U-Net 在低维空间工作，速度和显存压力更可控。</div></div>
      <div class="course-card" data-anim><div class="eyebrow">Result</div><div class="title">质量与成本折中</div><div class="desc">保留足够视觉语义，同时让本地部署、快速预览和产品化流程更现实。</div></div>
    </div>
  </div>
`, "Latent Diffusion · 成本与质量折中"),

section("light", "Project · Local Implementation", 13, `
  <div class="frame" style="padding-top:5vh">
    <div class="kicker" data-anim>回到本工程</div>
    <h2 class="h-xl" style="font-size:5.2vw" data-anim>技术如何落到代码</h2>
    <p class="lead" style="max-width:78vw;margin-top:1.6vh" data-anim>本工程不是训练模型，而是把已有 Stable Diffusion 能力封装成一个本地可用的商业视觉生成工具。</p>
    <div class="grid-6" style="margin-top:4vh">
      ${[
        ["UI", "templates/index.html", "表单收集主题、平台、风格、卖点、颜色和补充说明。"],
        ["Server", "FastAPI + Jinja2", "用 Web 路由接收请求，并把图片结果渲染回页面。"],
        ["Prompt", "build_cover_prompt", "把结构化业务字段拼成紧凑英文 prompt，降低模型理解难度。"],
        ["Model", "AutoPipelineForText2Image", "根据模型配置自动加载文生图 pipeline。"],
        ["Runtime", "MPS / float32", "Apple Silicon 优先用 MPS，并用 float32 避免黑图和 NaN。"],
        ["Output", "outputs/*.png", "用 seed 与 batch_token 管理一组候选图和高清图。"],
      ].map(([e,t,d]) => `<div class="stat-card" data-anim><div class="stat-label">${e}</div><div class="stat-nb" style="font-size:1.55vw">${t}</div><div class="stat-note">${d}</div></div>`).join("")}
    </div>
  </div>
`, "工程拆解 · 从页面到模型"),

section("dark", "Project · Runtime Flow", 14, `
  <div class="frame" style="padding-top:5vh">
    <div class="kicker" data-anim>演示时可以按步骤讲</div>
    <h2 class="h-xl" style="font-size:5.1vw" data-anim>一次生成请求</h2>
    <div class="flow" style="margin-top:5vh" data-animate="pipeline">
      ${[
        ["01", "填写需求", "用户选择平台尺寸、风格预设，输入主题和卖点。"],
        ["02", "组装 Prompt", "中文关键词启发式改写，加入平台、风格、商业场景和负面词。"],
        ["03", "加载模型", "local_files_only=True，优先使用本地缓存，避免后台下载造成卡住。"],
        ["04", "采样生成", "预览用 sd-turbo 少步数；高清用 SDXL 更多步数和 guidance。"],
        ["05", "返回结果", "保存图片到 outputs/，Jinja2 或 API 状态把结果展示回前端。"],
      ].map(([n,t,d]) => `<div class="step" data-anim="step"><div class="step-nb">${n}</div><div class="step-title">${t}</div><div class="step-desc">${d}</div></div>`).join("")}
    </div>
    <div class="callout" style="margin-top:3vh" data-anim>工程重点：先生成 1 张预览，再决定是否继续补图或高清成图。这是在慢速本地推理下改善体验的关键。</div>
  </div>
`, "本地闭环 · preview / more / final", `data-animate="pipeline"`),

section("hero light", "Close · Takeaways", 15, `
  <div class="frame grid-2-6-6" style="padding-top:7vh">
    <div>
      <div class="kicker" data-anim>最后收束</div>
      <h2 class="h-xl" style="font-size:5.7vw" data-anim>三句话总结</h2>
      <p class="lead" style="margin-top:3vh" data-anim>扩散模型不是魔法，而是一套从概率建模到工程封装的完整链路。</p>
    </div>
    <div style="display:grid;gap:1.6vh">
      <div class="course-card compact" data-anim><div class="title">1. AI 生图来自真实生产需求</div><div class="desc">高频视觉内容、自然语言入口和开源生态共同推动它成为工具。</div></div>
      <div class="course-card compact" data-anim><div class="title">2. 扩散模型的核心是逐步去噪</div><div class="desc">训练学会预测噪声，推理从随机噪声反向恢复图像。</div></div>
      <div class="course-card compact" data-anim><div class="title">3. 本工程做的是产品化封装</div><div class="desc">FastAPI + diffusers + 本地缓存 + MPS，把模型能力变成可交互流程。</div></div>
      <div class="source-list" data-anim>
        References: Goodfellow et al. 2014 GAN · Sohl-Dickstein et al. 2015 diffusion · Ho et al. 2020 DDPM · Radford et al. 2021 CLIP · Rombach et al. 2022 LDM · Hugging Face Diffusers docs.
      </div>
    </div>
  </div>
`, "Q&A · References")
];

const html = template
  .replace("[必填] 替换为 PPT 标题 · Deck Title", "扩散模型课堂分享 · AI 生图历史、原理与工程落地")
  .replace(/--ink:#0a0a0b;\n    --ink-rgb:10,10,11;\n    --paper:#f1efea;\n    --paper-rgb:241,239,234;\n    --paper-tint:#e8e5de;\n    --ink-tint:#18181a;/, theme)
  .replace("</style>", `${customCss}\n</style>`)
  .replace(/<div id="deck">[\s\S]*?<\/div>\n\n<div id="nav">/, `<div id="deck">\n${slides.join("\n\n")}\n</div>\n\n<div id="nav">`);

fs.writeFileSync(path.join(outDir, "index.html"), html);

const notes = `# 扩散模型课堂分享 · 讲稿备注

总时长建议：18 分钟。15 页中，封面和章节幕封快速过，原理页稍微放慢。

## 01 · 封面（0:40）
开场说明：今天不只是介绍 Stable Diffusion 这个名字，而是回答三个问题：AI 生图为什么出现、扩散模型为什么成为主流、我们的工程如何把它变成一个本地工具。

## 02 · 路线图（0:50）
告诉听众全程分为六部分。强调“历史、原理、工程”三层递进，降低听众对公式的焦虑。

## 03 · 为什么需要 AI 生图（1:20）
从需求侧讲起：社媒、电商、课堂展示都需要大量图，而且不是一张最终图，而是快速试方向。再讲数据、算力、自然语言接口共同成熟，所以 AI 生图不是纯技术自嗨。

## 04 · 历史线索（1:20）
把生图放入更长历史：早期是程序化图形和渲染，规则由人写；深度学习后模型开始学习特征；VAE/GAN 是重要阶段；扩散模型在 2020 年后因为质量和稳定性成为主流。

## 05 · 技术路线幕封（0:25）
过渡：下面先比较几条路线，不然直接讲 diffusion 会显得像凭空出现。

## 06 · 四条生成路线（1:30）
VAE：清晰的潜空间，但图像容易模糊。GAN：图像锐利但训练不稳定。Autoregressive：概率建模清楚但慢。Diffusion：训练稳定、细节好、条件控制自然。重点不是贬低其他模型，而是说明 diffusion 解决了哪些痛点。

## 07 · 分布学习（1:10）
讲清“模型学的是什么”：不是记住图片，而是学习真实图像分布。无条件生成是 p(x)，文生图是 p(x | text)。这个概念是理解后面所有技术的钥匙。

## 08 · 扩散直觉（1:40）
用“先破坏，再复原”讲。前向过程不断加噪，把图片变成接近高斯噪声；反向过程由模型学习如何一步步去噪。生成时从噪声开始，因此每次 seed 不同会得到不同结果。

## 09 · DDPM 三句话（1:50）
只讲够用的数学。前向加噪 q 是固定过程；反向去噪 p 是模型学习的过程；实际训练常让网络预测噪声 ε。可以解释：如果模型知道当前图里哪些部分是噪声，就能把噪声减掉一点，重复多步后图像逐渐清晰。

## 10 · Stable Diffusion 幕封（0:25）
过渡：DDPM 解释了扩散模型怎么生成，但真正让它适合普通设备使用的是 Stable Diffusion 背后的 latent diffusion。

## 11 · Stable Diffusion 架构（1:50）
按组件讲：Prompt 进入 text encoder；U-Net 在 latent 空间反复预测噪声；cross-attention 让图像生成读到文本条件；scheduler 控制采样步伐；VAE decoder 把 latent 还原为图片。

## 12 · 为什么 latent 重要（1:20）
像素空间直接扩散计算量大。Stable Diffusion 先用 VAE 把图像压缩到 latent space，去噪发生在更小的空间里，再解码回像素。这就是“质量与成本折中”，也是本地部署的重要原因。

## 13 · 本工程如何落地（1:50）
结合代码讲：templates/index.html 收集输入；FastAPI 提供 /generate、/generate-more、/generate-final；build_cover_prompt 把业务字段整理成 prompt；AutoPipelineForText2Image 加载模型；MPS + float32 处理 Apple Silicon 稳定性；结果保存到 outputs。

## 14 · 一次生成请求（1:40）
按流程讲用户体验：填写需求 -> prompt 组装 -> 本地加载模型 -> 预览生成 -> 继续补图或高清成图。强调工程优化：先出 1 张预览降低等待成本，local_files_only 避免后台下载导致页面长时间卡住。

## 15 · 总结与 Q&A（0:50）
收束三点：AI 生图来自真实内容需求；扩散模型核心是逐步去噪；本工程做的是把模型能力产品化。最后可以邀请提问：大家更想问原理、效果，还是工程部署。

## 参考资料
- Goodfellow et al., Generative Adversarial Networks, 2014: https://arxiv.org/abs/1406.2661
- Sohl-Dickstein et al., Deep Unsupervised Learning using Nonequilibrium Thermodynamics, 2015: https://arxiv.org/abs/1503.03585
- Ho, Jain, Abbeel, Denoising Diffusion Probabilistic Models, 2020: https://arxiv.org/abs/2006.11239
- Radford et al., Learning Transferable Visual Models From Natural Language Supervision, 2021: https://arxiv.org/abs/2103.00020
- Rombach et al., High-Resolution Image Synthesis with Latent Diffusion Models, 2022: https://arxiv.org/abs/2112.10752
- Hugging Face Diffusers AutoPipelineForText2Image: https://huggingface.co/docs/diffusers/api/pipelines/auto_pipeline
- 本工程代码：/Users/Andrew/Desktop/AI-image/app.py 与 /Users/Andrew/Desktop/AI-image/templates/index.html
`;

fs.writeFileSync(path.join(outDir, "speaker-notes.md"), notes);

console.log(path.join(outDir, "index.html"));
console.log(path.join(outDir, "speaker-notes.md"));
