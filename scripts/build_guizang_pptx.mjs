import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire("/Users/Andrew/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/.pnpm/pptxgenjs@4.0.1/node_modules/pptxgenjs/package.json");
const PptxGenJS = require("pptxgenjs");
const pnpmRequire = createRequire("/Users/Andrew/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/.pnpm/node_modules/noop.js");
const JSZip = pnpmRequire("jszip");

const sourcePptx = "/Users/Andrew/Desktop/AI-image/outputs/ai-image-tech-ppt/ai.pptx";
const outputDir = "/Users/Andrew/Desktop/AI-image/outputs/ai-image-tech-ppt";
const assetDir = path.join(outputDir, "guizang-assets");
const outputPptx = path.join(outputDir, "ai-guizang-style.pptx");

const theme = {
  ink: "0A1F3D",
  inkTint: "152A4A",
  paper: "F1F3F5",
  paperTint: "E4E8EC",
  lineDark: "AAB7C4",
  lineLight: "274561",
  signal: "B08D57",
  cyan: "6A98A6",
};

const fonts = {
  serif: "Songti SC",
  sans: "PingFang SC",
  mono: "IBM Plex Mono",
};

fs.mkdirSync(assetDir, { recursive: true });
const zip = await JSZip.loadAsync(fs.readFileSync(sourcePptx));
for (const name of Object.keys(zip.files).filter((file) => file.startsWith("ppt/media/"))) {
  const out = path.join(assetDir, path.basename(name));
  fs.writeFileSync(out, await zip.file(name).async("nodebuffer"));
}

const img = (name) => path.join(assetDir, name);

const pptx = new PptxGenJS();
pptx.layout = "LAYOUT_WIDE";
pptx.author = "Codex";
pptx.subject = "AI 生图技术与 Stable Diffusion";
pptx.title = "AI 生图技术与 Stable Diffusion · Guizang Style";
pptx.company = "AI-image";
pptx.lang = "zh-CN";
pptx.theme = {
  headFontFace: fonts.serif,
  bodyFontFace: fonts.sans,
  lang: "zh-CN",
};
pptx.defineLayout({ name: "LAYOUT_WIDE", width: 13.333, height: 7.5 });

const W = 13.333;
const H = 7.5;
const S = () => pptx.ShapeType;

function svgData(svg) {
  return `data:image/svg+xml;base64,${Buffer.from(svg).toString("base64")}`;
}

function bgSvg(kind = "dark") {
  const dark = kind === "dark";
  const base = dark ? `#${theme.ink}` : `#${theme.paper}`;
  const c1 = dark ? "#315a80" : "#c3ced8";
  const c2 = dark ? "#b08d57" : "#9eb4c4";
  const opacity = dark ? 0.42 : 0.28;
  const line = dark ? "#f1f3f5" : "#0a1f3d";
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="900" viewBox="0 0 1600 900">
    <defs>
      <radialGradient id="g" cx="58%" cy="42%" r="62%">
        <stop offset="0%" stop-color="${c1}" stop-opacity="${opacity}"/>
        <stop offset="46%" stop-color="${c2}" stop-opacity="${opacity * 0.55}"/>
        <stop offset="100%" stop-color="${base}" stop-opacity="1"/>
      </radialGradient>
      <filter id="noise">
        <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="2" stitchTiles="stitch"/>
        <feColorMatrix type="saturate" values="0"/>
        <feComponentTransfer><feFuncA type="table" tableValues="0 0.09"/></feComponentTransfer>
      </filter>
    </defs>
    <rect width="1600" height="900" fill="${base}"/>
    <rect width="1600" height="900" fill="url(#g)"/>
    <rect width="1600" height="900" filter="url(#noise)" opacity="${dark ? 0.55 : 0.35}"/>
    ${Array.from({ length: 9 }).map((_, i) => {
      const y = 120 + i * 82;
      const d = `M ${-120 + i * 13} ${y} C ${260 + i * 18} ${y - 130}, ${520 - i * 24} ${y + 140}, ${830 + i * 19} ${y - 18} S ${1280 - i * 20} ${y + 80}, 1720 ${y - 40}`;
      return `<path d="${d}" fill="none" stroke="${line}" stroke-opacity="${dark ? 0.095 : 0.11}" stroke-width="${1.1 + i * 0.2}"/>`;
    }).join("")}
  </svg>`;
}

function slideBase(slide, mode, metaLeft, metaRight, footLeft) {
  const dark = mode.includes("dark");
  slide.addShape(S().rect, { x: 0, y: 0, w: W, h: H, fill: { color: dark ? theme.ink : theme.paper }, line: { transparency: 100 } });
  if (mode.includes("hero")) {
    slide.addImage({ data: svgData(bgSvg(dark ? "dark" : "light")), x: 0, y: 0, w: W, h: H });
  } else {
    const color = dark ? theme.inkTint : theme.paperTint;
    slide.addShape(S().rect, { x: 0, y: 0, w: W, h: H, fill: { color, transparency: dark ? 24 : 15 }, line: { transparency: 100 } });
    for (let i = 0; i < 6; i += 1) {
      slide.addShape(S().line, {
        x: 0.25,
        y: 1.15 + i * 0.92,
        w: 12.82,
        h: 0,
        line: { color: dark ? "FFFFFF" : theme.ink, transparency: dark ? 92 : 90, width: 0.5 },
      });
    }
  }
  const color = dark ? theme.paper : theme.ink;
  const muted = dark ? "B9C4CF" : "52677D";
  slide.addText(metaLeft, { x: 0.45, y: 0.26, w: 6.8, h: 0.22, fontFace: fonts.mono, fontSize: 6.5, charSpace: 1.2, color: muted, margin: 0 });
  slide.addText(metaRight, { x: 10.2, y: 0.26, w: 2.65, h: 0.22, fontFace: fonts.mono, fontSize: 6.5, charSpace: 1.2, color: muted, align: "right", margin: 0 });
  slide.addText(footLeft, { x: 0.45, y: 7.03, w: 7.6, h: 0.22, fontFace: fonts.mono, fontSize: 6.4, charSpace: 0.8, color: muted, margin: 0 });
  slide.addShape(S().line, { x: 0.45, y: 0.66, w: 12.43, h: 0, line: { color, transparency: 82, width: 0.75 } });
}

function addKicker(slide, text, x, y, dark = false, w = 3.8) {
  slide.addText(text, { x, y, w, h: 0.25, fontFace: fonts.mono, fontSize: 8, bold: true, color: dark ? theme.signal : theme.cyan, charSpace: 1.4, margin: 0 });
}

function addTitle(slide, text, x, y, w, h, dark = false, size = 39, opts = {}) {
  slide.addText(text, {
    x, y, w, h,
    fontFace: fonts.serif,
    fontSize: size,
    bold: false,
    color: dark ? theme.paper : theme.ink,
    breakLine: false,
    fit: "shrink",
    margin: 0,
    valign: "mid",
    ...opts,
  });
}

function addLead(slide, text, x, y, w, h, dark = false, size = 13) {
  slide.addText(text, {
    x, y, w, h,
    fontFace: fonts.sans,
    fontSize: size,
    color: dark ? "D8DEE6" : "33485E",
    breakLine: false,
    fit: "shrink",
    margin: 0,
    valign: "mid",
    breakLine: false,
  });
}

function addRule(slide, x, y, w, dark = false) {
  slide.addShape(S().line, { x, y, w, h: 0, line: { color: dark ? theme.paperTint : theme.inkTint, transparency: dark ? 68 : 72, width: 0.8 } });
}

function addFrameImage(slide, imagePath, x, y, w, h, mode = "light", contain = false) {
  const dark = mode.includes("dark");
  slide.addShape(S().rect, {
    x, y, w, h,
    fill: { color: dark ? "102A4A" : "FFFFFF", transparency: dark ? 8 : 0 },
    line: { color: dark ? "FFFFFF" : theme.ink, transparency: dark ? 82 : 86, width: 0.75 },
  });
  if (fs.existsSync(imagePath)) {
    slide.addImage({ path: imagePath, x: x + 0.04, y: y + 0.04, w: w - 0.08, h: h - 0.08, sizing: { type: contain ? "contain" : "cover", w: w - 0.08, h: h - 0.08 } });
  }
}

function addCard(slide, { x, y, w, h, title, body, label, dark = false, number }) {
  slide.addShape(S().rect, {
    x, y, w, h,
    fill: { color: dark ? "0F2A49" : "FFFFFF", transparency: dark ? 4 : 0 },
    line: { color: dark ? "FFFFFF" : theme.ink, transparency: dark ? 80 : 86, width: 0.75 },
  });
  if (label) slide.addText(label, { x: x + 0.18, y: y + 0.18, w: w - 0.36, h: 0.2, fontFace: fonts.mono, fontSize: 6.5, color: dark ? "AFC1D1" : "61758B", charSpace: 1.1, margin: 0 });
  if (number) slide.addText(number, { x: x + 0.18, y: y + 0.42, w: 0.55, h: 0.48, fontFace: fonts.serif, fontSize: 26, color: dark ? theme.signal : theme.ink, margin: 0 });
  slide.addText(title, { x: x + 0.18 + (number ? 0.65 : 0), y: y + 0.49, w: w - 0.42 - (number ? 0.65 : 0), h: 0.35, fontFace: fonts.sans, fontSize: 12.5, bold: true, color: dark ? theme.paper : theme.ink, margin: 0 });
  slide.addText(body, { x: x + 0.18, y: y + 1.0, w: w - 0.36, h: h - 1.15, fontFace: fonts.sans, fontSize: 8.6, color: dark ? "D4DEE8" : "34485D", fit: "shrink", breakLine: false, margin: 0 });
}

function addPill(slide, text, x, y, w, dark = false) {
  slide.addShape(S().rect, { x, y, w, h: 0.3, fill: { color: dark ? "0B223F" : "FFFFFF", transparency: 6 }, line: { color: dark ? "FFFFFF" : theme.ink, transparency: 78, width: 0.6 } });
  slide.addText(text, { x: x + 0.09, y: y + 0.075, w: w - 0.18, h: 0.12, fontFace: fonts.mono, fontSize: 6.5, color: dark ? "C8D4DF" : "354A60", align: "center", valign: "mid", margin: 0 });
}

function addArrow(slide, x1, y1, x2, y2, dark = false) {
  slide.addShape(S().line, { x: x1, y: y1, w: x2 - x1, h: y2 - y1, line: { color: dark ? theme.signal : theme.inkTint, width: 1.1, beginArrowType: "none", endArrowType: "triangle" } });
}

// 1. Cover
{
  const slide = pptx.addSlide();
  slideBase(slide, "hero dark", "AI IMAGE · TECH BRIEF", "VOL.01", "电子杂志 × 电子墨水 · 靛蓝瓷");
  addKicker(slide, "STABLE DIFFUSION", 0.72, 1.07, true);
  addTitle(slide, "AI 生图技术", 0.7, 1.34, 7.15, 1.1, true, 46);
  addTitle(slide, "Stable Diffusion", 0.72, 2.42, 7.35, 0.68, true, 29);
  addLead(slide, "从技术背景、扩散模型基础逻辑，到本工程里的工程化落地。", 0.75, 3.32, 5.85, 0.55, true, 13.5);
  addRule(slide, 0.75, 4.28, 5.7, true);
  [
    ["背景", "为什么 AI 生图会快速兴起"],
    ["原理", "扩散模型如何从噪声生成图像"],
    ["落地", "本工程如何把模型能力做成产品"],
  ].forEach(([label, body], i) => {
    slide.addText(label, { x: 0.78, y: 4.58 + i * 0.48, w: 0.75, h: 0.2, fontFace: fonts.serif, fontSize: 13, color: theme.paper, margin: 0 });
    slide.addText(body, { x: 1.65, y: 4.62 + i * 0.48, w: 4.6, h: 0.16, fontFace: fonts.sans, fontSize: 8.5, color: "CBD6E0", margin: 0 });
  });
  addFrameImage(slide, img("image1.png"), 8.05, 1.18, 4.5, 4.9, "dark");
}

// 2. Why now
{
  const slide = pptx.addSlide();
  slideBase(slide, "light", "CONTEXT · WHY NOW", "02 / 09", "Hook · 内容生产方式正在变化");
  addKicker(slide, "不是模型会画图这么简单", 0.7, 0.95, false, 4.2);
  addTitle(slide, "为什么兴起", 0.68, 1.23, 5.25, 0.72, false, 38);
  addLead(slide, "它既是算法进步，也是内容生产从“精工单张”变成“快速多版本”的变化。", 0.72, 2.07, 6.0, 0.44, false, 12.3);
  const cards = [
    ["Demand", "需求侧变化", "电商、社媒、广告都需要大量图片；传统设计流程成本高、迭代慢。"],
    ["Model", "技术侧变化", "深度学习学习图像分布，文本编码器把自然语言变成输入接口。"],
    ["Product", "产品侧变化", "本地部署降低门槛，Prompt、模板与工作流开始组合成可用工具。"],
  ];
  cards.forEach(([label, title, body], i) => addCard(slide, { x: 0.72 + i * 4.02, y: 3.0, w: 3.58, h: 2.05, label, title, body }));
  slide.addShape(S().rect, { x: 0.72, y: 5.55, w: 11.85, h: 0.82, fill: { color: "FFFFFF", transparency: 0 }, line: { color: theme.ink, transparency: 84, width: 0.75 } });
  slide.addText("一句话理解", { x: 0.96, y: 5.75, w: 1.2, h: 0.22, fontFace: fonts.mono, fontSize: 7, color: "65798D", charSpace: 1, margin: 0 });
  slide.addText("AI 生图把图片生产变成一个可被语言驱动、可快速迭代、可规模化的流程。", { x: 2.33, y: 5.68, w: 9.65, h: 0.34, fontFace: fonts.serif, fontSize: 15.5, color: theme.ink, fit: "shrink", margin: 0 });
}

// 3. Evolution
{
  const slide = pptx.addSlide();
  slideBase(slide, "dark", "EVOLUTION · MODEL ROUTES", "03 / 09", "从 GAN 到扩散模型");
  addKicker(slide, "主流不是偶然", 0.7, 0.95, true);
  addTitle(slide, "从 GAN 到 Diffusion", 0.7, 1.22, 7.5, 0.72, true, 34);
  addLead(slide, "扩散模型并不是第一代生成模型，但它在稳定性、细节和文本条件接入上形成了更适合产品化的路线。", 0.72, 2.08, 7.4, 0.44, true, 11.5);
  [
    ["GAN", "对抗训练", "生成速度快，早期效果惊艳；但训练不稳定，容易模式崩塌。"],
    ["VAE", "潜空间建模", "结构清晰、便于采样；图像常偏模糊，细节表现弱。"],
    ["Diffusion", "逐步去噪", "训练稳定，细节和多样性更强；文本条件更容易接入。"],
  ].forEach(([name, sub, body], i) => {
    const x = 0.82 + i * 4.05;
    slide.addShape(S().rect, { x, y: 3.0, w: 3.55, h: 2.48, fill: { color: i === 2 ? "123354" : "0F2A49", transparency: i === 2 ? 0 : 8 }, line: { color: i === 2 ? theme.signal : "FFFFFF", transparency: i === 2 ? 18 : 84, width: i === 2 ? 1.2 : 0.7 } });
    slide.addText(name, { x: x + 0.22, y: 3.24, w: 2.7, h: 0.44, fontFace: fonts.serif, fontSize: i === 2 ? 27 : 24, color: i === 2 ? theme.signal : theme.paper, margin: 0 });
    slide.addText(sub, { x: x + 0.24, y: 3.78, w: 2.8, h: 0.22, fontFace: fonts.mono, fontSize: 7, color: "AFC0D0", charSpace: 1, margin: 0 });
    slide.addText(body, { x: x + 0.24, y: 4.24, w: 2.95, h: 0.78, fontFace: fonts.sans, fontSize: 8.6, color: "D7E0E9", fit: "shrink", margin: 0 });
  });
  slide.addText("结论 · 扩散模型重要，不只是效果更好，而是更稳定、更容易和文本结合。", { x: 0.82, y: 6.05, w: 10.7, h: 0.28, fontFace: fonts.serif, fontSize: 15.5, color: theme.paper, margin: 0 });
}

// 4. Diffusion basics
{
  const slide = pptx.addSlide();
  slideBase(slide, "light", "PRINCIPLE · DIFFUSION", "04 / 09", "前向加噪与反向去噪");
  addKicker(slide, "不是直接画图", 0.7, 0.95, false);
  addTitle(slide, "加噪 / 去噪", 0.7, 1.18, 5.1, 0.72, false, 39);
  addLead(slide, "核心是学习如何把噪声一步步还原成图像。训练阶段学“去掉哪部分噪声”，生成阶段从随机噪声出发。", 0.72, 2.02, 6.15, 0.55, false, 11.6);
  const steps = [
    ["x₀", "清晰图像", "逐步加入噪声"],
    ["xₜ", "逐步加噪", "图像结构被扰动"],
    ["N(0,1)", "纯噪声", "采样起点"],
    ["reverse", "反向去噪", "文本条件引导恢复"],
  ];
  steps.forEach(([nb, title, desc], i) => {
    const x = 0.78 + i * 3.02;
    slide.addShape(S().rect, { x, y: 3.12, w: 2.28, h: 1.55, fill: { color: i === 2 ? theme.ink : "FFFFFF", transparency: 0 }, line: { color: theme.ink, transparency: 82, width: 0.8 } });
    slide.addText(nb, { x: x + 0.18, y: 3.36, w: 1.84, h: 0.38, fontFace: fonts.serif, fontSize: i === 2 ? 18 : 20, color: i === 2 ? theme.paper : theme.ink, align: "center", margin: 0 });
    slide.addText(title, { x: x + 0.18, y: 3.92, w: 1.86, h: 0.24, fontFace: fonts.sans, fontSize: 10.2, bold: true, color: i === 2 ? theme.paper : theme.ink, align: "center", margin: 0 });
    slide.addText(desc, { x: x + 0.22, y: 4.26, w: 1.8, h: 0.24, fontFace: fonts.sans, fontSize: 7.4, color: i === 2 ? "C9D4DF" : "536A80", align: "center", margin: 0 });
    if (i < 3) addArrow(slide, x + 2.38, 3.9, x + 2.86, 3.9);
  });
  addFrameImage(slide, img("image4.png"), 8.65, 1.2, 3.85, 1.55, "light", true);
  slide.addShape(S().rect, { x: 0.78, y: 5.5, w: 11.65, h: 0.68, fill: { color: "FFFFFF" }, line: { color: theme.ink, transparency: 86, width: 0.75 } });
  slide.addText("讲解要点", { x: 1.0, y: 5.72, w: 1.2, h: 0.16, fontFace: fonts.mono, fontSize: 6.8, color: "60758A", charSpace: 1.1, margin: 0 });
  slide.addText("推理时不是“从无到有直接画”，而是在条件引导下反复去噪，直到 latent 呈现目标图像结构。", { x: 2.28, y: 5.64, w: 9.75, h: 0.28, fontFace: fonts.sans, fontSize: 10.2, color: theme.ink, fit: "shrink", margin: 0 });
}

// 5. Stable Diffusion divider
{
  const slide = pptx.addSlide();
  slideBase(slide, "hero light", "ACT II · STABLE DIFFUSION", "05 / 09", "Latent Diffusion · 本地部署的关键");
  addKicker(slide, "把扩散模型变成系统", 0.72, 1.08, false, 4.2);
  addTitle(slide, "Stable Diffusion", 0.7, 1.42, 8.25, 0.92, false, 40);
  addLead(slide, "它不是在原始像素空间里扩散，而是在压缩后的 latent 空间里去噪。这显著降低算力与显存成本，同时保留图像质量。", 0.76, 2.62, 6.8, 0.7, false, 12);
  const cx = 9.85;
  const cy = 3.46;
  slide.addShape(S().ellipse, { x: cx - 1.16, y: cy - 1.16, w: 2.32, h: 2.32, fill: { color: theme.ink, transparency: 0 }, line: { color: theme.signal, transparency: 20, width: 1.2 } });
  slide.addText("LATENT", { x: cx - 0.72, y: cy - 0.1, w: 1.44, h: 0.2, fontFace: fonts.mono, fontSize: 10, color: theme.paper, charSpace: 1.5, align: "center", margin: 0 });
  [["Prompt", -2.0, -1.0], ["Text Encoder", 1.28, -1.25], ["U-Net", -2.05, 1.18], ["VAE Decoder", 1.25, 1.1]].forEach(([t, dx, dy]) => {
    const x = cx + dx;
    const y = cy + dy;
    slide.addShape(S().rect, { x, y, w: 1.72, h: 0.48, fill: { color: "FFFFFF", transparency: 0 }, line: { color: theme.ink, transparency: 75, width: 0.8 } });
    slide.addText(t, { x: x + 0.08, y: y + 0.16, w: 1.56, h: 0.12, fontFace: fonts.mono, fontSize: 6.6, color: theme.ink, align: "center", margin: 0 });
    addArrow(slide, x + 0.86, y + 0.24, cx, cy, false);
  });
}

// 6. Generation pipeline
{
  const slide = pptx.addSlide();
  slideBase(slide, "dark", "WORKFLOW · TEXT TO IMAGE", "06 / 09", "输入需求到输出图片");
  addKicker(slide, "一条模型与工程共同参与的链路", 0.7, 0.95, true, 5.2);
  addTitle(slide, "一次文生图", 0.7, 1.22, 5.55, 0.72, true, 39);
  addLead(slide, "用户看到的是一张图，系统内部经历的是 Prompt 整理、latent 初始化、迭代去噪和 VAE 解码。", 0.72, 2.05, 6.4, 0.48, true, 11.6);
  const steps = [
    ["1", "输入需求", "主题、风格、平台、卖点"],
    ["2", "文本条件化", "整理成模型可理解的 Prompt"],
    ["3", "随机初始化", "从 latent 噪声开始采样"],
    ["4", "迭代去噪", "U-Net 多步恢复结构"],
    ["5", "解码输出", "VAE 还原并保存图片"],
  ];
  steps.forEach(([nb, title, desc], i) => {
    const x = 0.74 + i * 2.48;
    addCard(slide, { x, y: 3.2, w: 2.05, h: 1.9, number: nb, title, body: desc, dark: true });
    if (i < 4) addArrow(slide, x + 2.08, 4.15, x + 2.38, 4.15, true);
  });
  slide.addShape(S().rect, { x: 0.78, y: 5.82, w: 11.8, h: 0.62, fill: { color: "0F2A49", transparency: 0 }, line: { color: "FFFFFF", transparency: 84, width: 0.7 } });
  slide.addText("提示", { x: 1.0, y: 6.04, w: 0.52, h: 0.16, fontFace: fonts.mono, fontSize: 6.7, color: theme.signal, charSpace: 1, margin: 0 });
  slide.addText("当前工程采用“先出 1 张预览，再决定是否继续生成更多”的流程，用分阶段决策降低等待成本。", { x: 1.72, y: 5.96, w: 9.95, h: 0.26, fontFace: fonts.sans, fontSize: 9.8, color: "E3E9EF", fit: "shrink", margin: 0 });
}

// 7. Implementation
{
  const slide = pptx.addSlide();
  slideBase(slide, "light", "SYSTEM · ENGINEERING", "07 / 09", "前端、后端、Prompt 与本地推理");
  addKicker(slide, "不只是调用模型", 0.7, 0.95, false);
  addTitle(slide, "工程如何落地", 0.7, 1.2, 5.9, 0.72, false, 38);
  addLead(slide, "这套系统把页面交互、FastAPI 路由、Prompt 处理、diffusers 推理和本地输出串成完整闭环。", 0.72, 2.02, 6.9, 0.48, false, 11.6);
  const modules = [
    ["前端页面", "HTML + CSS + JS\n表单、结果展示与交互"],
    ["FastAPI 路由", "GET / 首页\nPOST /generate 预览\nPOST /generate-more 补图"],
    ["Prompt 处理", "中文关键词改写\n业务字段转模型 Prompt"],
    ["模型推理", "diffusers + PyTorch\nStable Diffusion / sd-turbo"],
    ["本地输出", "MPS 加速\n保存到 outputs/\nJinja2 再渲染页面"],
  ];
  modules.forEach(([title, body], i) => {
    const x = 0.72 + (i % 3) * 3.95;
    const y = 3.0 + Math.floor(i / 3) * 1.55;
    addCard(slide, { x, y, w: i < 3 ? 3.5 : 3.5, h: 1.2, title, body, label: `MODULE 0${i + 1}` });
  });
  ["/generate", "/generate-more", "local_files_only", "MPS float32"].forEach((p, i) => addPill(slide, p, 0.76 + i * 2.42, 6.12, 2.04, false));
}

// 8. Optimization and limits
{
  const slide = pptx.addSlide();
  slideBase(slide, "dark", "REALITY · OPTIMIZATION", "08 / 09", "算法能力与工程约束一起考虑");
  addKicker(slide, "实验脚本，还是可用工具？", 0.7, 0.95, true, 4.8);
  addTitle(slide, "优化与限制", 0.7, 1.22, 5.35, 0.72, true, 39);
  addLead(slide, "AI 产品不只看模型能不能跑，还要看稳定性、等待时间、缓存策略、UI 反馈和用户决策路径。", 0.72, 2.05, 6.55, 0.48, true, 11.4);
  const stats = [
    ["Preview", "预览优先", "先生成 1 张，再决定是否继续补图"],
    ["float32", "MPS 稳定性", "Apple Silicon 优先走 MPS，避免黑图和 NaN"],
    ["Cache", "本地缓存", "local_files_only=True，减少联网卡顿"],
    ["7–8 min", "性能现实", "当前设备约 7–8 分钟 / 图"],
  ];
  stats.forEach(([nb, title, body], i) => {
    const x = 0.78 + (i % 2) * 5.96;
    const y = 3.1 + Math.floor(i / 2) * 1.45;
    slide.addShape(S().rect, { x, y, w: 5.2, h: 1.1, fill: { color: "0F2A49", transparency: 2 }, line: { color: "FFFFFF", transparency: 84, width: 0.7 } });
    slide.addText(nb, { x: x + 0.18, y: y + 0.2, w: 1.35, h: 0.28, fontFace: fonts.serif, fontSize: nb.length > 6 ? 15 : 18, color: theme.signal, margin: 0 });
    slide.addText(title, { x: x + 1.72, y: y + 0.2, w: 2.6, h: 0.2, fontFace: fonts.sans, fontSize: 10.5, bold: true, color: theme.paper, margin: 0 });
    slide.addText(body, { x: x + 1.72, y: y + 0.58, w: 3.05, h: 0.18, fontFace: fonts.sans, fontSize: 7.8, color: "D7E0E8", fit: "shrink", margin: 0 });
  });
  slide.addText("现实边界 · 已经完成本地文生图闭环，但仍受限于模型速度、硬件性能和 sd-turbo 的质量上限。", { x: 0.8, y: 6.08, w: 11.2, h: 0.28, fontFace: fonts.serif, fontSize: 13.8, color: theme.paper, fit: "shrink", margin: 0 });
}

// 9. Close
{
  const slide = pptx.addSlide();
  slideBase(slide, "hero dark", "CLOSE · RESULT", "09 / 09", "三个结论 · 一个可运行闭环");
  addKicker(slide, "TAKEAWAYS", 0.72, 0.96, true);
  addTitle(slide, "结果与总结", 0.7, 1.25, 5.6, 0.78, true, 42);
  const conclusions = [
    ["01", "AI 生图的核心逻辑是扩散式去噪，而不是直接画图。"],
    ["02", "Stable Diffusion 的关键价值是 latent diffusion，让本地部署成为可能。"],
    ["03", "本工程展示了从模型能力到产品流程的完整落地路径。"],
  ];
  conclusions.forEach(([nb, text], i) => {
    const y = 2.55 + i * 0.85;
    slide.addText(nb, { x: 0.78, y, w: 0.55, h: 0.26, fontFace: fonts.mono, fontSize: 8, color: theme.signal, margin: 0 });
    slide.addText(text, { x: 1.45, y: y - 0.04, w: 5.8, h: 0.34, fontFace: fonts.sans, fontSize: 11.3, color: "E1E8EF", fit: "shrink", margin: 0 });
  });
  addFrameImage(slide, img("image4.png"), 7.9, 1.16, 2.0, 1.76, "dark", true);
  addFrameImage(slide, img("image2.png"), 10.15, 1.16, 2.0, 1.76, "dark");
  addFrameImage(slide, img("image3.png"), 7.9, 3.18, 4.25, 2.5, "dark");
  slide.addText("AI IMAGE · STABLE DIFFUSION · LOCAL PRODUCT LOOP", { x: 0.78, y: 5.92, w: 5.6, h: 0.18, fontFace: fonts.mono, fontSize: 7.2, color: "AFC0D0", charSpace: 1.2, margin: 0 });
}

await pptx.writeFile({ fileName: outputPptx });
console.log(outputPptx);
