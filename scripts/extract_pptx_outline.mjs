import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const require = createRequire("/Users/Andrew/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/.pnpm/node_modules/noop.js");
const JSZip = require("jszip");
const { xml2js } = require("xml-js");

const [, , pptxPath, outPath] = process.argv;

if (!pptxPath || !outPath) {
  console.error("Usage: node extract_pptx_outline.mjs <input.pptx> <output.json>");
  process.exit(1);
}

const pptx = await JSZip.loadAsync(fs.readFileSync(pptxPath));

function parseXml(xml) {
  return xml2js(xml, { compact: true, alwaysArray: false });
}

function arr(value) {
  if (!value) return [];
  return Array.isArray(value) ? value : [value];
}

function textOf(node) {
  if (!node) return "";
  if (typeof node === "string") return node;
  if (node._text) return node._text;
  if (node._cdata) return node._cdata;
  if (Array.isArray(node)) return node.map(textOf).join("");
  if (typeof node === "object") {
    return Object.values(node).map(textOf).join("");
  }
  return "";
}

function walk(node, visitor) {
  if (!node || typeof node !== "object") return;
  visitor(node);
  for (const value of Object.values(node)) {
    if (Array.isArray(value)) value.forEach((item) => walk(item, visitor));
    else walk(value, visitor);
  }
}

function shapeText(shape) {
  const paragraphs = arr(shape?.["p:txBody"]?.["a:p"]);
  const lines = [];
  for (const para of paragraphs) {
    const runs = arr(para?.["a:r"]);
    const parts = runs.map((run) => textOf(run?.["a:t"])).filter(Boolean);
    const fld = textOf(para?.["a:fld"]?.["a:t"]);
    if (fld) parts.push(fld);
    const line = parts.join("").trim();
    if (line) lines.push(line);
  }
  return lines;
}

function parseRelationships(xml) {
  const doc = parseXml(xml);
  const rels = {};
  for (const rel of arr(doc.Relationships?.Relationship)) {
    const attrs = rel._attributes || {};
    if (attrs.Id && attrs.Target) rels[attrs.Id] = attrs.Target;
  }
  return rels;
}

const slideNames = Object.keys(pptx.files)
  .filter((name) => /^ppt\/slides\/slide\d+\.xml$/.test(name))
  .sort((a, b) => Number(a.match(/slide(\d+)/)?.[1]) - Number(b.match(/slide(\d+)/)?.[1]));

const slides = [];

for (const slideName of slideNames) {
  const index = Number(slideName.match(/slide(\d+)/)?.[1]);
  const xml = await pptx.file(slideName).async("string");
  const slide = parseXml(xml);
  const relPath = `ppt/slides/_rels/slide${index}.xml.rels`;
  const rels = pptx.file(relPath) ? parseRelationships(await pptx.file(relPath).async("string")) : {};
  const shapeTree = slide["p:sld"]?.["p:cSld"]?.["p:spTree"] || {};
  const texts = [];
  for (const shape of arr(shapeTree["p:sp"])) {
    const lines = shapeText(shape);
    if (lines.length) texts.push(lines);
  }
  const pictures = [];
  walk(shapeTree, (node) => {
    const embed = node?.["a:blip"]?._attributes?.["r:embed"];
    if (embed && rels[embed]) pictures.push(path.posix.normalize(path.posix.join("ppt/slides", rels[embed])));
  });
  slides.push({ index, texts, pictures: [...new Set(pictures)] });
}

fs.writeFileSync(outPath, JSON.stringify({ source: pptxPath, slides }, null, 2));
