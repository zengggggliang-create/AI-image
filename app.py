import os
import json
import mimetypes
import random
import re
import socket
import threading
import time
import urllib.request
import webbrowser
import warnings
from colorsys import rgb_to_hsv
from datetime import datetime
from functools import lru_cache
from hashlib import sha1
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import quote, urlencode, urlparse

warnings.filterwarnings(
    "ignore",
    message=r".*urllib3 v2 only supports OpenSSL.*",
)

try:
    from urllib3.exceptions import NotOpenSSLWarning
except Exception:  # pragma: no cover
    NotOpenSSLWarning = None

# 保持本地启动日志尽量干净：这些警告在 macOS 和本地 diffusers 环境里很常见，
# 但不会影响这个演示项目的实际运行。
if NotOpenSSLWarning is not None:
    warnings.filterwarnings("ignore", category=NotOpenSSLWarning)
warnings.filterwarnings(
    "ignore",
    message=r"User provided device_type of 'cuda'.*",
)
warnings.filterwarnings(
    "ignore",
    message=r".*`torch_dtype` is deprecated! Use `dtype` instead!.*",
)

import torch
import uvicorn
from diffusers import AutoPipelineForText2Image
from diffusers.utils import logging as diffusers_logging
from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from PIL import Image, ImageStat, UnidentifiedImageError
from transformers import BlipForConditionalGeneration, BlipProcessor
from transformers import AutoImageProcessor, AutoModelForImageClassification
from transformers import pipeline as transformers_pipeline
from transformers.utils import logging as transformers_logging


# 这里集中放运行参数和生图默认配置。页面的大部分行为都依赖这些常量，
# 所以统一放在文件顶部，避免散落在各个路由里。
PREVIEW_MODEL_ID = os.getenv("PREVIEW_MODEL_ID", os.getenv("MODEL_ID", "stabilityai/sd-turbo"))
MODEL_ID = PREVIEW_MODEL_ID
FINAL_MODEL_ID = os.getenv("FINAL_MODEL_ID", "stabilityai/stable-diffusion-xl-base-1.0")
FINAL_INFERENCE_STEPS = max(8, min(int(os.getenv("FINAL_INFERENCE_STEPS", "24")), 50))
TRANSLATION_MODEL_ID = os.getenv("TRANSLATION_MODEL_ID", "Helsinki-NLP/opus-mt-zh-en")
ENABLE_TRANSLATION_MODEL = os.getenv("ENABLE_TRANSLATION_MODEL", "0") == "1"
HOST = os.getenv("APP_HOST", "127.0.0.1")
PORT = int(os.getenv("APP_PORT")) if os.getenv("APP_PORT") else None
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs"
TEMPLATE_DIR = BASE_DIR / "templates"
AGENT_INBOX_DIR = BASE_DIR / "agent_inbox"
AGENT_DATA_DIR = BASE_DIR / "agent_data"
AGENT_MEMORY_PATH = AGENT_DATA_DIR / "memory.json"
MANUAL_UPLOAD_DIR = AGENT_INBOX_DIR / "manual-upload"
AUTO_WEB_SOURCE_DIR = AGENT_INBOX_DIR / "auto-web"
AUTO_WEB_MANIFEST_PATH = AGENT_INBOX_DIR / "auto_web_source_manifest.json"
PROMPT_SUFFIX = "detailed, high quality"
TOTAL_VARIANTS = 4
PREVIEW_VARIANTS = 1
AGENT_SCAN_INTERVAL = max(3, int(os.getenv("AGENT_SCAN_INTERVAL", "6")))
AGENT_MAX_MATCHES = 3
AGENT_RECENT_LIMIT = 4
ENABLE_AGENT_VISION_MODEL = os.getenv("ENABLE_AGENT_VISION_MODEL", "1") == "1"
AGENT_VISION_LOCAL_ONLY = os.getenv("AGENT_VISION_LOCAL_ONLY", "1") == "1"
AGENT_VISION_MODEL_ID = os.getenv(
    "AGENT_VISION_MODEL_ID",
    "google/vit-base-patch16-224",
)
ENABLE_AGENT_CAPTION_MODEL = os.getenv("ENABLE_AGENT_CAPTION_MODEL", "1") == "1"
AGENT_CAPTION_MODEL_ID = os.getenv(
    "AGENT_CAPTION_MODEL_ID",
    "Salesforce/blip-image-captioning-base",
)
AGENT_AUTONOMOUS_MATCHES = 3
AUTO_WEB_LEARNING_ENABLED = os.getenv("AUTO_WEB_LEARNING_ENABLED", "1") == "1"
AUTO_WEB_DOWNLOAD_INTERVAL = max(300, int(os.getenv("AUTO_WEB_DOWNLOAD_INTERVAL", "3600")))
AUTO_WEB_DOWNLOAD_BATCH = max(1, min(int(os.getenv("AUTO_WEB_DOWNLOAD_BATCH", "8")), 24))
AUTO_WEB_MAX_IMAGES = max(20, int(os.getenv("AUTO_WEB_MAX_IMAGES", "1000")))
OPENVERSE_API_URL = "https://api.openverse.org/v1/images/"
OPENVERSE_USER_AGENT = "AI-image-local-agent/1.0 (local educational dataset builder)"
# sd-turbo 在极低 guidance 下速度快，但对“颜色/主体”这类硬约束会偏弱；
# 本地商业图场景优先保证可控性，所以默认稍微提高提示词跟随强度。
GUIDANCE_SCALE = float(os.getenv("GUIDANCE_SCALE", "2.0"))
FINAL_GUIDANCE_SCALE = float(os.getenv("FINAL_GUIDANCE_SCALE", "5.5"))
NEGATIVE_PROMPT = (
    "text, watermark, logo, letters, captions, blurry, distorted, low quality, "
    "unrelated objects, duplicated subject"
)
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
TOKEN_STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "image",
    "photo",
    "picture",
    "cover",
    "poster",
    "product",
    "campaign",
    "commercial",
    "reference",
    "style",
    "subject",
    "learned",
    "visual",
    "category",
    "mood",
    "editorial",
    "layout",
    "colors",
    "focus",
    "selling",
    "points",
    "high",
    "quality",
    "detailed",
    "sports",
}
ABSTRACT_SUBJECT_WORDS = {
    "bad",
    "good",
    "nice",
    "cool",
    "beautiful",
    "ugly",
    "pretty",
    "awesome",
    "terrible",
    "style",
    "color",
    "colors",
    "background",
    "image",
    "photo",
    "picture",
}
REFERENCE_CATEGORY_HINTS = {
    "cars": "car",
    "pets": "pet",
    "furniture": "furniture",
    "food": "food product",
    "beauty": "beauty product",
    "electronics": "technology product",
    "fashion": "fashion product",
    "home": "home decor",
}
QUERY_CATEGORY_ALIASES = {
    "car": "cars",
    "automobile": "cars",
    "vehicle": "cars",
    "sedan": "cars",
    "pet": "pets",
    "dog": "pets",
    "cat": "pets",
    "puppy": "pets",
    "kitten": "pets",
    "furniture": "furniture",
    "sofa": "furniture",
    "chair": "furniture",
    "table": "furniture",
    "bed": "furniture",
    "cabinet": "furniture",
    "food": "food",
    "coffee": "food",
    "dessert": "food",
    "cake": "food",
    "beauty": "beauty",
    "skincare": "beauty",
    "perfume": "beauty",
    "lipstick": "beauty",
    "electronics": "electronics",
    "technology": "electronics",
    "headphones": "electronics",
    "watch": "electronics",
    "fashion": "fashion",
    "shoes": "fashion",
    "bag": "fashion",
    "home": "home",
    "decor": "home",
    "interior": "home",
}
BACKGROUND_SCENE_HINTS = [
    "real environment background",
    "styled product scene",
    "editorial lifestyle backdrop",
    "layered foreground and background depth",
    "natural shadows and detailed surroundings",
    "premium advertising set design",
]
COMPOSITION_VARIANTS = [
    "three-quarter view",
    "close foreground subject",
    "wide contextual scene",
    "diagonal composition",
    "low-angle commercial shot",
    "top-down styled layout",
]
AUTO_WEB_CATEGORIES = {
    "cars": {
        "label": "汽车",
        "queries": ["car advertisement", "car showroom", "electric car", "automotive photography"],
    },
    "pets": {
        "label": "宠物",
        "queries": ["pet photography", "dog portrait", "cat portrait", "pet product photography"],
    },
    "furniture": {
        "label": "家具",
        "queries": ["furniture showroom photography", "sofa showroom", "chair furniture", "living room furniture"],
    },
    "food": {
        "label": "食品",
        "queries": ["food product photography", "coffee product photography", "dessert photography", "restaurant food photography"],
    },
    "beauty": {
        "label": "美妆",
        "queries": ["beauty product photography", "skincare product photography", "perfume product photography", "lipstick product photography"],
    },
    "electronics": {
        "label": "数码",
        "queries": ["technology product photography", "headphones product photography", "smart watch photography", "computer product photography"],
    },
    "fashion": {
        "label": "时尚",
        "queries": ["fashion product photography", "shoes product photography", "bag product photography", "clothing editorial photography"],
    },
    "home": {
        "label": "家居",
        "queries": ["home decor photography", "interior design photography", "kitchen product photography", "office workspace photography"],
    },
}

CJK_RE = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff]")
QUALITY_HINT_RE = re.compile(
    r"\b(detailed|high quality|photorealistic|realistic|illustration|cinematic|anime|painting|sketch|photo|commercial|editorial)\b",
    flags=re.IGNORECASE,
)
# 这里用轻量级关键词映射来兼容中文输入。即使不开启可选翻译模型，
# 也能把常见业务描述改写成可用 prompt，让本地应用更稳定、更快响应。
COMMON_CN_REPLACEMENTS = {
    "请生成": "",
    "请帮我生成": "",
    "帮我生成": "",
    "生成": "",
    "一张": "",
    "一只": "a ",
    "一辆": "a ",
    "一套": "a set of ",
    "图片": "",
    "照片": "",
    "封面图": " cover image ",
    "海报": " poster ",
    "头图": " cover image ",
    "社媒": " social media ",
    "小红书": " xiaohongshu ",
    "抖音": " douyin ",
    "公众号": " wechat article ",
    "淘宝": " taobao ",
    "电商": " ecommerce ",
    "商品": " product ",
    "产品": " product ",
    "运动水壶": " sports water bottle ",
    "保温杯": " insulated tumbler ",
    "水壶": " water bottle ",
    "饮料": " beverage ",
    "果汁": " juice ",
    "咖啡豆": " coffee beans ",
    "护肤套装": " skincare set ",
    "面膜": " facial mask ",
    "宣传": " campaign ",
    "新品": " new arrival ",
    "活动": " event ",
    "文章": " editorial article ",
    "读书会": " book club ",
    "春季": " spring ",
    "商业": " commercial ",
    "体育": " sports ",
    "运动": " sports ",
    "足球": " football ",
    "足球鞋": " football boots ",
    "篮球": " basketball ",
    "排球": " volleyball ",
    "网球": " tennis ball ",
    "球": " ball ",
    "小狗": " puppy ",
    "狗": " dog ",
    "小猫": " kitten ",
    "猫": " cat ",
    "汽车": " car ",
    "车辆": " car ",
    "车": " car ",
    "轿车": " sedan ",
    "跑车": " sports car ",
    "卡车": " truck ",
    "巴士": " bus ",
    "摩托车": " motorcycle ",
    "宠物": " pet ",
    "宠物用品": " pet product ",
    "咖啡": " coffee ",
    "茶": " tea ",
    "食品": " food product ",
    "食物": " food ",
    "蛋糕": " cake ",
    "甜点": " dessert ",
    "甜品": " dessert ",
    "相机": " camera ",
    "复古": " vintage ",
    "香水": " perfume bottle ",
    "护肤": " skincare product ",
    "精华": " serum bottle ",
    "口红": " lipstick ",
    "耳机": " headphones ",
    "手表": " watch ",
    "鞋子": " shoes ",
    "家具": " furniture ",
    "沙发": " sofa ",
    "椅子": " chair ",
    "桌子": " table ",
    "床": " bed ",
    "柜子": " cabinet ",
    "家居": " home decor ",
    "客厅": " living room ",
    "室内": " interior ",
    "氛围": " ambience ",
    "包": " bag ",
    "书籍": " books ",
    "书": " book ",
    "花": " flowers ",
    "可爱": " cute ",
    "高级感": " premium ",
    "极简": " minimalist ",
    "写实": " photorealistic ",
    "卡通": " cartoon ",
    "动漫": " anime ",
    "插画": " illustration ",
    "国风": " modern chinese aesthetic ",
    "赛博朋克": " cyberpunk ",
    "柔光": " soft light ",
    "电影感": " cinematic ",
    "暖色": " warm tones ",
    "冷色": " cool tones ",
    "奶白": " cream white ",
    "米白": " ivory ",
    "深蓝": " deep blue ",
    "浅蓝": " light blue ",
    "品牌红": " brand red ",
    "黑金": " black and gold ",
    "红色": " red ",
    "蓝色": " blue ",
    "绿色": " green ",
    "黄色": " yellow ",
    "橙色": " orange ",
    "紫色": " purple ",
    "粉色": " pink ",
    "灰色": " gray ",
    "黑色": " black ",
    "白色": " white ",
    "棕色": " brown ",
    "防水": " waterproof ",
    "轻便": " lightweight ",
    "夏季": " summer ",
    "冬季": " winter ",
    "通勤": " commuting ",
    "标题留白": " clean negative space for headline ",
    "留白": " negative space ",
    "希望": "",
    "露营": " camping ",
    "户外": " outdoor ",
    "特写": " close-up ",
    "近景": " close shot ",
    "全身": " full shot ",
    "俯视": " top-down view ",
    "正面": " front view ",
    "侧面": " side view ",
}

CAMPAIGN_PRESETS = {
    "product_launch": {
        "label": "产品宣传",
        "description": "适合新品、单品卖点和品牌视觉图。",
        "prompt": (
            "product campaign cover, commercial photography, rich contextual background"
        ),
    },
    "event_poster": {
        "label": "活动海报",
        "description": "适合活动预热、招生招募和节日宣传。",
        "prompt": (
            "event poster cover, dynamic focal point, atmospheric background"
        ),
    },
    "article_cover": {
        "label": "文章封面",
        "description": "适合公众号头图、专题封面和栏目配图。",
        "prompt": (
            "editorial cover image, clear visual metaphor, detailed contextual scene"
        ),
    },
}

PLATFORM_PRESETS = {
    "rednote": {
        "label": "小红书封面",
        "size": (768, 1024),
        "prompt": "3:4 portrait social cover, lifestyle scene composition",
    },
    "douyin": {
        "label": "抖音竖版",
        "size": (576, 1024),
        "prompt": "9:16 vertical mobile cover, bold framing",
    },
    "wechat": {
        "label": "公众号头图",
        "size": (1024, 576),
        "prompt": "wide editorial header image, cinematic background depth",
    },
    "taobao": {
        "label": "淘宝主图",
        "size": (1024, 1024),
        "prompt": "square ecommerce hero shot, product-centered",
    },
}

STYLE_PRESETS = {
    "premium_minimal": {
        "label": "高级极简",
        "prompt": "premium minimal, studio lighting, elegant textures",
    },
    "warm_lifestyle": {
        "label": "温暖生活感",
        "prompt": "warm lifestyle photography, natural light",
    },
    "bold_trendy": {
        "label": "潮流吸睛",
        "prompt": "bold trendy commercial art, vibrant contrast",
    },
    "guofeng": {
        "label": "新中式国风",
        "prompt": "modern Chinese aesthetic, elegant cultural textures",
    },
    "cyberpunk": {
        "label": "赛博未来感",
        "prompt": "cyberpunk visual language, futuristic neon lighting",
    },
}

OUTPUT_DIR.mkdir(exist_ok=True)
TEMPLATE_DIR.mkdir(exist_ok=True)
AGENT_INBOX_DIR.mkdir(exist_ok=True)
AGENT_DATA_DIR.mkdir(exist_ok=True)
MANUAL_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
AUTO_WEB_SOURCE_DIR.mkdir(parents=True, exist_ok=True)

diffusers_logging.set_verbosity_error()
transformers_logging.set_verbosity_error()

web_app = FastAPI(title="Social Cover Generator")
web_app.mount("/outputs", StaticFiles(directory=str(OUTPUT_DIR)), name="outputs")
web_app.mount("/agent-inbox", StaticFiles(directory=str(AGENT_INBOX_DIR)), name="agent-inbox")
templates = Jinja2Templates(directory=str(TEMPLATE_DIR))


def get_runtime() -> Tuple[str, torch.dtype]:
    if torch.backends.mps.is_available():
        # Apple Silicon 上使用 fp16 跑 SD 模型时，可能出现 NaN，最终保存成黑图。
        return "mps", torch.float32
    return "cpu", torch.float32


def runtime_message() -> str:
    device, dtype = get_runtime()
    if device == "mps":
        return f"Apple Silicon MPS / {dtype}"
    return "CPU"


def find_open_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((HOST, 0))
        return sock.getsockname()[1]


def now_label() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def normalize_size(value: int) -> int:
    value = max(256, min(1024, int(value)))
    return value - (value % 8)


def contains_cjk(text: str) -> bool:
    return bool(CJK_RE.search(text or ""))


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip())


def unique_strings(values: List[str]) -> List[str]:
    seen = set()
    result: List[str] = []
    for value in values:
        normalized = normalize_text(value)
        if not normalized:
            continue
        key = normalized.lower()
        if key in seen:
            continue
        seen.add(key)
        result.append(normalized)
    return result


def tokenize_text(text: str) -> List[str]:
    normalized = normalize_text(text).lower()
    tokens = re.findall(r"[a-z0-9]+", normalized)
    return [
        token
        for token in tokens
        if len(token) > 1 and token not in TOKEN_STOPWORDS
    ]


def translated_search_text(text: str) -> str:
    normalized = normalize_text(text)
    if not normalized:
        return ""
    if contains_cjk(normalized):
        return heuristic_translate_text(normalized, fallback=normalized)
    return normalized


def is_invalid_generation_subject(text: str) -> bool:
    normalized = normalize_text(text)
    if not normalized:
        return False

    tokens = tokenize_text(translated_search_text(normalized))
    if not tokens:
        return True
    if query_category(set(tokens)):
        return False
    return all(token in ABSTRACT_SUBJECT_WORDS for token in tokens)


def subject_error_message(text: str) -> str:
    normalized = normalize_text(text)
    return (
        f"主题“{normalized}”不是一个具体可生成对象。"
        "请填写明确主体，例如：汽车、小狗、沙发、足球、香水；颜色请填写在主色调里。"
    )


def cleanup_english_prompt(text: str) -> str:
    text = normalize_text(text)
    text = re.sub(
        r"^(please\s+)?(generate|create|make)\s+(an?\s+)?(image|picture|photo|drawing|illustration)\s+of\s+",
        "",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r"^(an?\s+)?(image|picture|photo)\s+of\s+",
        "",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(
        r"^(please\s+)?(generate|create|make)\s+",
        "",
        text,
        flags=re.IGNORECASE,
    )
    return text.strip(" ,.")


def enrich_prompt(text: str) -> str:
    text = cleanup_english_prompt(text)
    if not text:
        return text
    if not QUALITY_HINT_RE.search(text):
        text = f"{text}, {PROMPT_SUFFIX}"
    return text


def limit_prompt_words(text: str, max_words: int = 60) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).strip(" ,.")


def heuristic_translate_text(text: str, fallback: str = "") -> str:
    # 这不是完整翻译器，而是把常见业务词改写成更短的英文 prompt 片段，
    # 让图像模型拿到更干净、更稳定的输入。
    rewritten = text
    for source, target in COMMON_CN_REPLACEMENTS.items():
        rewritten = rewritten.replace(source, target)
    rewritten = normalize_text(rewritten)
    rewritten = re.sub(r"[，。！？、；：/]+", ", ", rewritten)
    rewritten = re.sub(r"\s*,\s*", ", ", rewritten)
    rewritten = rewritten.strip(" ,.")
    if contains_cjk(rewritten):
        rewritten = re.sub(CJK_RE, " ", rewritten)
        rewritten = normalize_text(rewritten)
    return cleanup_english_prompt(rewritten or fallback)


@lru_cache(maxsize=1)
def load_translator():
    return transformers_pipeline(
        "translation",
        model=TRANSLATION_MODEL_ID,
        tokenizer=TRANSLATION_MODEL_ID,
        device=-1,
    )


def translate_fragment(text: str, fallback: str = "") -> str:
    normalized = normalize_text(text)
    if not normalized:
        return fallback

    if not contains_cjk(normalized):
        return cleanup_english_prompt(normalized)

    rewritten = heuristic_translate_text(normalized, fallback=fallback)
    if not ENABLE_TRANSLATION_MODEL:
        return rewritten or fallback

    try:
        translator = load_translator()
        translated = translator(normalized, max_length=128)[0]["translation_text"]
        return cleanup_english_prompt(translated) or rewritten or fallback
    except Exception:
        return rewritten or fallback


def get_resample_filter():
    resampling = getattr(Image, "Resampling", None)
    if resampling is not None:
        return resampling.LANCZOS
    return Image.LANCZOS


@lru_cache(maxsize=1)
def load_agent_caption_generator():
    if not ENABLE_AGENT_CAPTION_MODEL:
        return None
    try:
        processor = BlipProcessor.from_pretrained(
            AGENT_CAPTION_MODEL_ID,
            local_files_only=AGENT_VISION_LOCAL_ONLY,
        )
        model = BlipForConditionalGeneration.from_pretrained(
            AGENT_CAPTION_MODEL_ID,
            local_files_only=AGENT_VISION_LOCAL_ONLY,
        )
        model.eval()
        return processor, model
    except Exception:
        return None


@lru_cache(maxsize=1)
def load_agent_captioner():
    if not ENABLE_AGENT_VISION_MODEL:
        return None
    processor = AutoImageProcessor.from_pretrained(
        AGENT_VISION_MODEL_ID,
        local_files_only=AGENT_VISION_LOCAL_ONLY,
    )
    model = AutoModelForImageClassification.from_pretrained(
        AGENT_VISION_MODEL_ID,
        local_files_only=AGENT_VISION_LOCAL_ONLY,
        use_safetensors=True,
    )
    model.eval()
    return processor, model


def describe_color(rgb: Tuple[int, int, int]) -> str:
    r, g, b = rgb
    hue, sat, val = rgb_to_hsv(r / 255, g / 255, b / 255)
    hue_deg = hue * 360

    if val < 0.16:
        return "black"
    if sat < 0.12:
        if val > 0.9:
            return "white"
        if val > 0.72:
            return "light gray"
        if val > 0.45:
            return "gray"
        return "charcoal"

    if 15 <= hue_deg < 48 and val > 0.72 and sat < 0.45:
        return "cream"
    if 10 <= hue_deg < 45:
        return "orange"
    if 45 <= hue_deg < 75:
        return "yellow"
    if 75 <= hue_deg < 165:
        return "green"
    if 165 <= hue_deg < 210:
        return "cyan"
    if 210 <= hue_deg < 255:
        return "blue"
    if 255 <= hue_deg < 290:
        return "purple"
    if 290 <= hue_deg < 345:
        return "pink"
    return "red"


def extract_palette_labels(image: Image.Image, limit: int = 3) -> List[str]:
    sample = image.convert("RGB").resize((96, 96), get_resample_filter())
    quantized = sample.quantize(colors=4)
    colors = quantized.getcolors() or []
    palette = quantized.getpalette() or []
    labels: List[str] = []
    for _, index in sorted(colors, key=lambda item: item[0], reverse=True):
        offset = index * 3
        rgb = tuple(palette[offset:offset + 3])
        if len(rgb) != 3:
            continue
        labels.append(describe_color(rgb))  # type: ignore[arg-type]
    return unique_strings(labels)[:limit]


def describe_light_and_contrast(image: Image.Image) -> Tuple[str, str]:
    stat = ImageStat.Stat(image.convert("L"))
    brightness = stat.mean[0]
    contrast = stat.stddev[0]

    if brightness >= 180:
        brightness_label = "bright lighting"
    elif brightness >= 105:
        brightness_label = "balanced lighting"
    else:
        brightness_label = "moody lighting"

    if contrast >= 68:
        contrast_label = "high contrast"
    elif contrast >= 38:
        contrast_label = "balanced contrast"
    else:
        contrast_label = "soft contrast"

    return brightness_label, contrast_label


def describe_orientation(width: int, height: int) -> str:
    if width == 0 or height == 0:
        return "balanced composition"
    ratio = width / height
    if 0.92 <= ratio <= 1.08:
        return "square composition"
    if ratio > 1.08:
        return "landscape composition"
    return "portrait composition"


def extract_file_keywords(path: Path) -> List[str]:
    relative_parts = path.relative_to(AGENT_INBOX_DIR).parts[:-1]
    source_text = " ".join(
        [
            path.stem.replace("_", " ").replace("-", " "),
            " ".join(relative_parts),
        ]
    )
    return tokenize_text(translated_search_text(source_text))


def generate_agent_caption(path: Path) -> str:
    caption, _, _ = generate_agent_caption_result(path)
    return caption


def generate_agent_caption_result(path: Path) -> Tuple[str, str, str]:
    # 优先使用图像描述模型，让 Agent 学到“图片主体 + 场景”的经验 prompt；
    # 如果本地没有 BLIP 或生成失败，再退回 ImageNet 分类标签。
    try:
        generator = load_agent_caption_generator()
    except Exception:
        generator = None

    if generator is not None:
        try:
            processor, model = generator
            with Image.open(path) as raw_image:
                image = raw_image.convert("RGB")
            inputs = processor(images=image, return_tensors="pt")
            with torch.inference_mode():
                output_ids = model.generate(**inputs, max_new_tokens=24)
            caption = processor.decode(output_ids[0], skip_special_tokens=True)
            caption = cleanup_english_prompt(caption)
            if caption:
                return caption, "image_caption_model", AGENT_CAPTION_MODEL_ID
        except Exception:
            pass

    try:
        captioner = load_agent_captioner()
    except Exception:
        return "", "visual_heuristics", ""

    if captioner is None:
        return "", "visual_heuristics", ""

    try:
        processor, model = captioner
        with Image.open(path) as raw_image:
            image = raw_image.convert("RGB")
        inputs = processor(images=image, return_tensors="pt")
        with torch.inference_mode():
            outputs = model(**inputs)
            probabilities = outputs.logits.softmax(dim=-1)[0]
            top_scores, top_indices = torch.topk(probabilities, k=3)
        labels = []
        for score, index in zip(top_scores, top_indices):
            if float(score) < 0.04:
                continue
            label = model.config.id2label[int(index)].split(",")[0]
            labels.append(cleanup_english_prompt(label))
    except Exception:
        return "", "visual_heuristics", ""

    labels = unique_strings(labels)
    if not labels:
        return "", "visual_heuristics", ""
    return cleanup_english_prompt(labels[0]), "vision_model", AGENT_VISION_MODEL_ID


def reference_category_hint(path: Path) -> str:
    relative_parts = path.relative_to(AGENT_INBOX_DIR).parts
    for part in relative_parts:
        if part in REFERENCE_CATEGORY_HINTS:
            return REFERENCE_CATEGORY_HINTS[part]
    return ""


def record_category(record: Dict[str, object]) -> str:
    relative_path = str(record.get("relative_path", ""))
    for part in relative_path.split("/"):
        if part in REFERENCE_CATEGORY_HINTS:
            return part
    return ""


def query_category(tokens: set) -> str:
    categories = [QUERY_CATEGORY_ALIASES[token] for token in tokens if token in QUERY_CATEGORY_ALIASES]
    if not categories:
        return ""
    counts = {category: categories.count(category) for category in set(categories)}
    return max(counts.items(), key=lambda item: item[1])[0]


def build_reference_experience_prompt(record: Dict[str, object]) -> str:
    subject = str(record.get("subject_hint") or record.get("caption") or "").strip()
    category_hint = REFERENCE_CATEGORY_HINTS.get(record_category(record), "")
    palette = " and ".join(str(item) for item in record.get("palette", [])[:2])
    parts = []
    if subject:
        parts.append(f"learned subject {subject}")
    if category_hint and category_hint != subject:
        parts.append(f"visual category {category_hint}")
    if palette:
        parts.append(f"color mood {palette}")
    for key in ("orientation", "brightness", "contrast"):
        value = str(record.get(key, "")).strip()
        if value:
            parts.append(value)
    if not parts:
        return ""
    parts.append("commercial reference image style")
    return limit_prompt_words(", ".join(unique_strings(parts)), max_words=32)


def apply_category_subject(record: Dict[str, object]) -> Dict[str, object]:
    category = record_category(record)
    category_hint = REFERENCE_CATEGORY_HINTS.get(category, "")
    if category_hint:
        record["category_hint"] = category_hint
    caption_subject = limit_prompt_words(cleanup_english_prompt(str(record.get("caption", ""))), max_words=12)
    if caption_subject:
        # 主体经验优先来自视觉识别结果；目录分类只做辅助标签，不覆盖主体。
        record["subject_hint"] = caption_subject
    elif category_hint and not record.get("subject_hint"):
        record["subject_hint"] = category_hint

    summary_parts = []
    if record.get("subject_hint"):
        summary_parts.append(str(record["subject_hint"]))
    if category_hint and category_hint not in summary_parts:
        summary_parts.append(category_hint)
    if record.get("caption") and str(record["caption"]) not in summary_parts:
        summary_parts.append(str(record["caption"]))
    summary_parts.extend(record.get("palette", []))
    if record.get("orientation"):
        summary_parts.append(str(record["orientation"]))
    if record.get("brightness"):
        summary_parts.append(str(record["brightness"]))
    if record.get("contrast"):
        summary_parts.append(str(record["contrast"]))
    record["summary"] = ", ".join(unique_strings(summary_parts))
    record["experience_prompt"] = build_reference_experience_prompt(record)
    record["keywords"] = unique_strings(
        tokenize_text(category_hint)
        + tokenize_text(str(record.get("subject_hint", "")))
        + tokenize_text(str(record.get("caption", "")))
        + tokenize_text(record["summary"])
        + tokenize_text(record["experience_prompt"])
        + extract_file_keywords(AGENT_INBOX_DIR / str(record.get("relative_path", "")))
    )
    return record


def extract_subject_hint(path: Path, caption: str, file_keywords: List[str]) -> str:
    caption = cleanup_english_prompt(caption)
    if caption:
        return limit_prompt_words(caption, max_words=12)
    category_hint = reference_category_hint(path)
    if category_hint:
        return category_hint
    clean_keywords = [
        keyword
        for keyword in file_keywords
        if not re.fullmatch(r"[a-f0-9]{12,}", keyword)
    ]
    return " ".join(clean_keywords[:4])


def build_record_url(path: Path) -> str:
    relative_path = path.relative_to(AGENT_INBOX_DIR).as_posix()
    return f"/agent-inbox/{quote(relative_path)}"


def record_sort_key(record: Dict[str, object]) -> Tuple[float, str]:
    try:
        source_mtime = float(record.get("source_mtime", 0))
    except (TypeError, ValueError):
        source_mtime = 0.0
    return source_mtime, str(record.get("updated_at", record.get("learned_at", "")))


def analyze_reference_image(path: Path) -> Dict[str, object]:
    try:
        with Image.open(path) as raw_image:
            image = raw_image.convert("RGB")
    except (UnidentifiedImageError, OSError) as exc:
        raise ValueError("无法识别该图片文件") from exc

    width, height = image.size
    palette = extract_palette_labels(image)
    brightness_label, contrast_label = describe_light_and_contrast(image)
    orientation = describe_orientation(width, height)
    caption, recognition_mode, vision_model_id = generate_agent_caption_result(path)
    file_keywords = extract_file_keywords(path)
    subject_hint = extract_subject_hint(path, caption, file_keywords)

    summary_parts = []
    if subject_hint:
        summary_parts.append(subject_hint)
    if caption:
        summary_parts.append(caption)
    summary_parts.extend(palette)
    summary_parts.extend([orientation, brightness_label, contrast_label])
    summary = ", ".join(unique_strings(summary_parts))
    keywords = unique_strings(
        file_keywords
        + tokenize_text(subject_hint)
        + tokenize_text(caption)
        + tokenize_text(summary)
    )

    record = {
        "relative_path": path.relative_to(AGENT_INBOX_DIR).as_posix(),
        "filename": path.name,
        "url": build_record_url(path),
        "width": width,
        "height": height,
        "orientation": orientation,
        "palette": palette,
        "brightness": brightness_label,
        "contrast": contrast_label,
        "caption": caption,
        "subject_hint": subject_hint,
        "summary": summary,
        "keywords": keywords,
        "recognition_mode": recognition_mode if caption else "visual_heuristics",
        "vision_model_id": vision_model_id,
    }
    return apply_category_subject(record)


class FolderLearningAgent:
    def __init__(self, watch_dir: Path, memory_path: Path, scan_interval: int):
        self.watch_dir = watch_dir
        self.memory_path = memory_path
        self.scan_interval = scan_interval
        self._lock = threading.Lock()
        self._scan_lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._records: Dict[str, Dict[str, object]] = {}
        self._last_scan_at = ""
        self._last_error = ""
        self._load_memory()

    def _load_memory(self) -> None:
        if not self.memory_path.exists():
            return
        try:
            payload = json.loads(self.memory_path.read_text(encoding="utf-8"))
        except Exception:
            return
        records = payload.get("records", [])
        if not isinstance(records, list):
            return
        migrated_records = {}
        changed = False
        for record in records:
            if not record.get("relative_path"):
                continue
            before = json.dumps(record, ensure_ascii=False, sort_keys=True)
            migrated = apply_category_subject(record)
            after = json.dumps(migrated, ensure_ascii=False, sort_keys=True)
            if before != after:
                changed = True
            migrated_records[str(migrated.get("relative_path"))] = migrated
        self._records = migrated_records
        self._last_scan_at = str(payload.get("updated_at", ""))
        if changed:
            self._save_memory_locked()

    def _save_memory_locked(self) -> None:
        payload = {
            "updated_at": self._last_scan_at,
            "watch_dir": str(self.watch_dir),
            "records": sorted(
                self._records.values(),
                key=record_sort_key,
                reverse=True,
            ),
        }
        temp_path = self.memory_path.with_name(
            f"{self.memory_path.stem}.{os.getpid()}-{threading.get_ident()}.tmp"
        )
        temp_path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temp_path.replace(self.memory_path)

    def _iter_image_paths(self) -> List[Path]:
        return sorted(
            path
            for path in self.watch_dir.rglob("*")
            if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS
        )

    def _fingerprint(self, path: Path) -> str:
        stat = path.stat()
        raw = f"{path.relative_to(self.watch_dir)}:{stat.st_size}:{stat.st_mtime_ns}"
        return sha1(raw.encode("utf-8")).hexdigest()

    def scan_once(self) -> None:
        with self._scan_lock:
            discovered: Dict[str, Dict[str, object]] = {}
            changed = False
            last_error = ""
            scan_time = now_label()

            for path in self._iter_image_paths():
                relative_path = path.relative_to(self.watch_dir).as_posix()
                fingerprint = self._fingerprint(path)
                existing = self._records.get(relative_path)
                if existing:
                    existing_before = json.dumps(existing, ensure_ascii=False, sort_keys=True)
                    existing = apply_category_subject(existing)
                    if json.dumps(existing, ensure_ascii=False, sort_keys=True) != existing_before:
                        changed = True
                category_hint = reference_category_hint(path)
                needs_vision_refresh = bool(
                    existing
                    and existing.get("fingerprint") == fingerprint
                    and (
                        (
                            ENABLE_AGENT_CAPTION_MODEL
                            and load_agent_caption_generator() is not None
                            and existing.get("recognition_mode") != "image_caption_model"
                            and existing.get("vision_model_id") != AGENT_CAPTION_MODEL_ID
                        )
                        or (
                            not ENABLE_AGENT_CAPTION_MODEL
                            and ENABLE_AGENT_VISION_MODEL
                            and existing.get("recognition_mode") != "vision_model"
                            and existing.get("vision_model_id") != AGENT_VISION_MODEL_ID
                        )
                    )
                )
                needs_category_refresh = bool(
                    existing
                    and existing.get("fingerprint") == fingerprint
                    and category_hint
                    and existing.get("category_hint") != category_hint
                )
                if (
                    existing
                    and existing.get("fingerprint") == fingerprint
                    and not needs_vision_refresh
                    and not needs_category_refresh
                ):
                    existing["source_exists"] = True
                    existing["url"] = build_record_url(path)
                    source_mtime = path.stat().st_mtime
                    if existing.get("source_mtime") != source_mtime:
                        existing["source_mtime"] = source_mtime
                        changed = True
                    discovered[relative_path] = existing
                    continue

                try:
                    record = analyze_reference_image(path)
                except Exception as exc:
                    last_error = f"{path.name}: {exc}"
                    if existing:
                        existing["source_exists"] = True
                        discovered[relative_path] = existing
                    continue

                record = apply_category_subject(record)
                record["fingerprint"] = fingerprint
                record["source_mtime"] = path.stat().st_mtime
                record["source_exists"] = True
                record["updated_at"] = scan_time
                record["learned_at"] = existing.get("learned_at", scan_time) if existing else scan_time
                discovered[relative_path] = record
                changed = True

            for relative_path, record in self._records.items():
                if relative_path not in discovered:
                    record["source_exists"] = False
                    discovered[relative_path] = record
                    changed = True

            with self._lock:
                self._records = discovered
                self._last_scan_at = scan_time
                self._last_error = last_error
                if changed or not self.memory_path.exists():
                    self._save_memory_locked()

    def _run(self) -> None:
        self.scan_once()
        while not self._stop_event.wait(self.scan_interval):
            self.scan_once()

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

    def status_snapshot(self) -> Dict[str, object]:
        with self._lock:
            active_records = [
                record
                for record in self._records.values()
                if record.get("source_exists", True)
            ]
            vision_records = [
                record
                for record in active_records
                if record.get("recognition_mode") == "vision_model"
            ]
            return {
                "watch_dir": str(self.watch_dir),
                "status_label": "自动监听中" if self._thread and self._thread.is_alive() else "未启动",
                "scan_interval": self.scan_interval,
                "learned_count": len(active_records),
                "vision_count": len(vision_records),
                "vision_status": "主体识别可用" if vision_records else "等待主体识别",
                "total_count": len(self._records),
                "last_scan_at": self._last_scan_at or "等待首次扫描",
                "last_error": self._last_error,
            }

    def recent_records(self, limit: int = AGENT_RECENT_LIMIT) -> List[Dict[str, object]]:
        with self._lock:
            records = [
                record
                for record in self._records.values()
                if record.get("source_exists", True)
            ]
        return sorted(
            records,
            key=record_sort_key,
            reverse=True,
        )[:limit]

    def match_records(self, query_text: str, limit: int = AGENT_MAX_MATCHES) -> List[Dict[str, object]]:
        query_tokens = set(tokenize_text(translated_search_text(query_text)))
        requested_category = query_category(query_tokens)
        with self._lock:
            records = [
                record
                for record in self._records.values()
                if record.get("source_exists", True)
            ]
        if requested_category:
            categorized_records = [
                record
                for record in records
                if record_category(record) == requested_category
            ]
            if categorized_records:
                records = categorized_records

        if not query_tokens:
            return []

        scored_records = []
        for record in records:
            record_tokens = set(record.get("keywords", []))
            overlap = query_tokens & record_tokens
            score = len(overlap) * 3
            if requested_category and record_category(record) == requested_category:
                score += 6
            palette = set(record.get("palette", []))
            score += len(query_tokens & palette) * 2
            # 只有主体、分类、颜色等真实信号命中时，才允许引用学习经验；
            # 不能因为每张图都有 caption 就把最近图片强行塞进 prompt。
            if score <= 0:
                continue
            if record.get("caption"):
                score += 1
            scored_records.append(
                (
                    score,
                    str(record.get("updated_at", record.get("learned_at", ""))),
                    record,
                )
            )

        scored_records.sort(key=lambda item: (item[0], item[1]), reverse=True)
        return [record for _, _, record in scored_records[:limit]]


def safe_slug(text: str, max_length: int = 48) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", normalize_text(text).lower()).strip("-")
    return (slug or "image")[:max_length].strip("-") or "image"


def safe_upload_filename(filename: str) -> str:
    stem = safe_slug(Path(filename or "image").stem, max_length=36)
    suffix = Path(filename or "").suffix.lower()
    if suffix not in IMAGE_EXTENSIONS:
        suffix = ".jpg"
    return f"{datetime.now().strftime('%Y%m%d-%H%M%S')}-{random.randint(1000, 9999)}-{stem}{suffix}"


def extension_for_remote_image(url: str, content_type: str = "") -> str:
    suffix = mimetypes.guess_extension(content_type.split(";")[0].strip()) if content_type else ""
    if not suffix:
        suffix = Path(urlparse(url).path).suffix
    suffix = suffix.lower()
    if suffix in {".jpe", ".jpeg"}:
        return ".jpg"
    if suffix in {".jpg", ".png", ".webp"}:
        return suffix
    return ".jpg"


def verify_image_file(path: Path) -> bool:
    try:
        with Image.open(path) as image:
            image.verify()
        return True
    except (UnidentifiedImageError, OSError):
        return False


def clean_source_text(value: object) -> str:
    return " ".join(str(value or "").replace("\n", " ").split())


class AutoWebImageLearner:
    def __init__(
        self,
        source_dir: Path,
        manifest_path: Path,
        learning_agent: FolderLearningAgent,
        interval: int,
        batch_size: int,
        max_images: int,
        enabled: bool,
    ):
        self.source_dir = source_dir
        self.manifest_path = manifest_path
        self.learning_agent = learning_agent
        self.interval = interval
        self.batch_size = batch_size
        self.max_images = max_images
        self.enabled = enabled
        self._lock = threading.Lock()
        self._run_lock = threading.Lock()
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._last_run_at = ""
        self._last_error = ""
        self._downloaded_count = len(self._load_manifest())

    def _load_manifest(self) -> List[Dict[str, object]]:
        if not self.manifest_path.exists():
            return []
        try:
            payload = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        except Exception:
            return []
        return payload if isinstance(payload, list) else []

    def _save_manifest(self, manifest: List[Dict[str, object]]) -> None:
        self.manifest_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = self.manifest_path.with_suffix(".tmp")
        temp_path.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        temp_path.replace(self.manifest_path)

    def _request_json(self, url: str) -> Dict[str, object]:
        request = urllib.request.Request(url, headers={"User-Agent": OPENVERSE_USER_AGENT})
        with urllib.request.urlopen(request, timeout=20) as response:
            return json.loads(response.read().decode("utf-8"))

    def _search_openverse(self, query: str, page: int) -> List[Dict[str, object]]:
        params = {
            "q": query,
            "page": str(page),
            "page_size": "20",
            "license_type": "commercial",
            "mature": "false",
        }
        payload = self._request_json(f"{OPENVERSE_API_URL}?{urlencode(params)}")
        results = payload.get("results", [])
        return results if isinstance(results, list) else []

    def _download_item(
        self,
        item: Dict[str, object],
        category: str,
        query: str,
        sequence: int,
    ) -> Optional[Dict[str, object]]:
        image_id = clean_source_text(item.get("id"))
        image_url = clean_source_text(item.get("thumbnail") or item.get("url"))
        if not image_id or not image_url:
            return None

        short_id = sha1(image_id.encode("utf-8")).hexdigest()[:10]
        category_dir = self.source_dir / safe_slug(category)
        category_dir.mkdir(parents=True, exist_ok=True)

        request = urllib.request.Request(image_url, headers={"User-Agent": OPENVERSE_USER_AGENT})
        try:
            with urllib.request.urlopen(request, timeout=20) as response:
                content_type = response.headers.get("Content-Type", "")
                ext = extension_for_remote_image(image_url, content_type)
                local_path = category_dir / f"{safe_slug(category)}-auto-web-{sequence:05d}-{short_id}{ext}"
                local_path.write_bytes(response.read())
        except Exception:
            return None

        if not verify_image_file(local_path):
            local_path.unlink(missing_ok=True)
            return None

        return {
            "category": category,
            "category_label": AUTO_WEB_CATEGORIES.get(category, {}).get("label", category),
            "query": query,
            "local_path": str(local_path.relative_to(AGENT_INBOX_DIR)),
            "title": clean_source_text(item.get("title")),
            "source_page": item.get("foreign_landing_url"),
            "download_url": image_url,
            "provider": item.get("provider"),
            "source": item.get("source"),
            "license": item.get("license"),
            "license_version": item.get("license_version"),
            "license_url": item.get("license_url"),
            "creator": clean_source_text(item.get("creator")),
            "creator_url": item.get("creator_url"),
            "attribution": clean_source_text(item.get("attribution")),
            "openverse_id": image_id,
            "downloaded_at": now_label(),
        }

    def _category_counts(self, manifest: List[Dict[str, object]]) -> Dict[str, int]:
        counts = {category: 0 for category in AUTO_WEB_CATEGORIES}
        for item in manifest:
            category = str(item.get("category", ""))
            if category in counts:
                counts[category] += 1
        return counts

    def run_once(self) -> int:
        if not self.enabled:
            return 0

        with self._run_lock:
            manifest = self._load_manifest()
            existing_ids = {
                str(item.get("openverse_id"))
                for item in manifest
                if item.get("openverse_id")
            }
            remaining_capacity = self.max_images - len(manifest)
            if remaining_capacity <= 0:
                with self._lock:
                    self._last_run_at = now_label()
                    self._last_error = "自动联网学习已达到图片上限。"
                    self._downloaded_count = len(manifest)
                return 0

            target_count = min(self.batch_size, remaining_capacity)
            downloaded: List[Dict[str, object]] = []
            category_counts = self._category_counts(manifest)
            categories = sorted(
                AUTO_WEB_CATEGORIES,
                key=lambda category: (category_counts.get(category, 0), random.random()),
            )
            last_error = ""

            for category in categories:
                if len(downloaded) >= target_count:
                    break
                queries = AUTO_WEB_CATEGORIES[category]["queries"][:]
                random.shuffle(queries)
                query_downloaded = False
                for query in queries:
                    if len(downloaded) >= target_count or query_downloaded:
                        break
                    for page in range(1, 4):
                        if len(downloaded) >= target_count or query_downloaded:
                            break
                        try:
                            results = self._search_openverse(query, page)
                        except Exception as exc:
                            last_error = f"Openverse 搜索失败：{exc}"
                            break

                        random.shuffle(results)
                        for item in results:
                            if len(downloaded) >= target_count or query_downloaded:
                                break
                            image_id = clean_source_text(item.get("id"))
                            if not image_id or image_id in existing_ids or item.get("mature"):
                                continue
                            record = self._download_item(
                                item,
                                category,
                                query,
                                sequence=len(manifest) + len(downloaded) + 1,
                            )
                            if not record:
                                continue
                            existing_ids.add(image_id)
                            downloaded.append(record)
                            category_counts[category] = category_counts.get(category, 0) + 1
                            query_downloaded = True

            fill_attempts = 0
            while len(downloaded) < target_count and fill_attempts < len(AUTO_WEB_CATEGORIES) * 2:
                # 如果部分分类暂时没有可下载结果，再按分类余额补一轮，仍然保持分类目录。
                fill_attempts += 1
                downloaded_before = len(downloaded)
                category = min(
                    AUTO_WEB_CATEGORIES,
                    key=lambda item: (category_counts.get(item, 0), random.random()),
                )
                query = random.choice(AUTO_WEB_CATEGORIES[category]["queries"])
                for page in range(1, 4):
                    if len(downloaded) >= target_count:
                        break
                    try:
                        results = self._search_openverse(query, page)
                    except Exception as exc:
                        last_error = f"Openverse 搜索失败：{exc}"
                        break

                    random.shuffle(results)
                    for item in results:
                        if len(downloaded) >= target_count:
                            break
                        image_id = clean_source_text(item.get("id"))
                        if not image_id or image_id in existing_ids or item.get("mature"):
                            continue
                        record = self._download_item(
                            item,
                            category,
                            query,
                            sequence=len(manifest) + len(downloaded) + 1,
                        )
                        if not record:
                            continue
                        existing_ids.add(image_id)
                        downloaded.append(record)
                        category_counts[category] = category_counts.get(category, 0) + 1
                        break
                    if len(downloaded) >= target_count:
                        break
                if len(downloaded) == downloaded_before:
                    break

            if downloaded:
                manifest.extend(downloaded)
                self._save_manifest(manifest)
                # 下载成功后立刻触发一次学习，不用等下一轮文件夹扫描。
                self.learning_agent.scan_once()
                last_error = ""

            with self._lock:
                self._last_run_at = now_label()
                self._last_error = last_error
                self._downloaded_count = len(manifest)
            return len(downloaded)

    def _run(self) -> None:
        if not self.enabled:
            return
        if self._stop_event.wait(8.0):
            return
        while not self._stop_event.is_set():
            self.run_once()
            if self._stop_event.wait(self.interval):
                break

    def start(self) -> None:
        if not self.enabled:
            return
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=1.0)

    def status_snapshot(self) -> Dict[str, object]:
        with self._lock:
            running = bool(self._thread and self._thread.is_alive())
            return {
                "enabled": self.enabled,
                "status_label": "联网自学中" if running else ("已关闭" if not self.enabled else "等待启动"),
                "download_interval": self.interval,
                "batch_size": self.batch_size,
                "max_images": self.max_images,
                "downloaded_count": self._downloaded_count,
                "source_dir": str(self.source_dir),
                "manifest_path": str(self.manifest_path),
                "last_run_at": self._last_run_at or "等待首次联网学习",
                "last_error": self._last_error,
            }


LEARNING_AGENT = FolderLearningAgent(
    watch_dir=AGENT_INBOX_DIR,
    memory_path=AGENT_MEMORY_PATH,
    scan_interval=AGENT_SCAN_INTERVAL,
)
AUTO_WEB_LEARNER = AutoWebImageLearner(
    source_dir=AUTO_WEB_SOURCE_DIR,
    manifest_path=AUTO_WEB_MANIFEST_PATH,
    learning_agent=LEARNING_AGENT,
    interval=AUTO_WEB_DOWNLOAD_INTERVAL,
    batch_size=AUTO_WEB_DOWNLOAD_BATCH,
    max_images=AUTO_WEB_MAX_IMAGES,
    enabled=AUTO_WEB_LEARNING_ENABLED,
)


def build_agent_query(form: Dict[str, str]) -> str:
    return " ".join(
        unique_strings(
            [
                form["subject"],
                form["selling_points"],
                form["extra_notes"],
            ]
        )
    )


def build_agent_memory_context(form: Dict[str, str]) -> Dict[str, object]:
    query_text = build_agent_query(form)
    query_tokens = set(tokenize_text(translated_search_text(query_text)))
    requested_category = query_category(query_tokens)
    is_autonomous = not bool(query_tokens)
    matches = LEARNING_AGENT.match_records(query_text, limit=AGENT_MAX_MATCHES)
    has_requested_colors = bool(normalize_text(form.get("brand_colors", "")))
    if not matches:
        return {
            "records": [],
            "prompt": "",
            "summary": "暂无学习参考",
            "primary_subject": "",
            "mode": "empty",
        }

    prompt_fragments: List[str] = []
    for record in matches:
        category_hint = str(record.get("category_hint") or REFERENCE_CATEGORY_HINTS.get(record_category(record), ""))
        subject_text = str(record.get("subject_hint") or record.get("caption") or "")
        subject_tokens = set(tokenize_text(subject_text))
        subject_matches_query = bool(query_tokens & subject_tokens)

        if requested_category and category_hint:
            prompt_fragments.append(f"learned visual category {category_hint}")
        elif subject_matches_query and record.get("experience_prompt"):
            prompt_fragments.append(str(record["experience_prompt"]))
        elif subject_matches_query and record.get("subject_hint"):
            prompt_fragments.append(f"learned subject {record['subject_hint']}")
        elif subject_matches_query and record.get("caption"):
            prompt_fragments.append(f"learned subject {record['caption']}")
        # 用户显式填写主色调时，以用户颜色为准，避免学习样本的历史色板把画面带偏。
        if record.get("palette") and not has_requested_colors:
            palette = " and ".join(record["palette"][:2])
            prompt_fragments.append(f"palette {palette}")

    prompt = limit_prompt_words(
        ", ".join(unique_strings(prompt_fragments)),
        max_words=55,
    )
    if prompt:
        prompt = f"inspired by learned references, {prompt}"

    primary_record = matches[0]
    primary_subject = str(
        primary_record.get("subject_hint")
        or primary_record.get("caption")
        or "learned visual subject"
    )
    return {
        "records": matches,
        "prompt": prompt,
        "summary": "Agent 使用最近学习图片" if is_autonomous else f"Agent 参考了 {len(matches)} 张学习图片",
        "primary_subject": primary_subject,
        "mode": "autonomous" if is_autonomous else "matched",
    }

def get_campaign_preset(key: str) -> Dict[str, str]:
    return CAMPAIGN_PRESETS.get(key, CAMPAIGN_PRESETS["product_launch"])


def get_platform_preset(key: str) -> Dict[str, object]:
    return PLATFORM_PRESETS.get(key, PLATFORM_PRESETS["rednote"])


def get_style_preset(key: str) -> Dict[str, str]:
    return STYLE_PRESETS.get(key, STYLE_PRESETS["premium_minimal"])


def build_creative_brief(form: Dict[str, str]) -> str:
    campaign = get_campaign_preset(form["campaign_type"])
    platform = get_platform_preset(form["platform"])
    style = get_style_preset(form["style"])
    parts = [
        f"模板：{campaign['label']}",
        f"平台：{platform['label']}",
        f"风格：{style['label']}",
        f"主题：{normalize_text(form['subject'])}",
    ]
    if normalize_text(form["selling_points"]):
        parts.append(f"卖点：{normalize_text(form['selling_points'])}")
    if normalize_text(form["brand_colors"]):
        parts.append(f"品牌色：{normalize_text(form['brand_colors'])}")
    if normalize_text(form["extra_notes"]):
        parts.append(f"补充要求：{normalize_text(form['extra_notes'])}")
    return " | ".join(parts)


def build_color_prompt(color_text: str) -> str:
    colors = translate_fragment(color_text)
    if not colors:
        return ""
    return (
        f"dominant {colors} color palette, "
        f"main subject uses {colors}, matching background props, consistent color grading"
    )


def build_cover_prompt(form: Dict[str, str]) -> Dict[str, object]:
    # 前端收集的是结构化业务字段；这里把它们组装成紧凑 prompt，
    # 比起很长的自由描述，sd-turbo 更容易稳定遵循这种输入。
    campaign = get_campaign_preset(form["campaign_type"])
    platform = get_platform_preset(form["platform"])
    style = get_style_preset(form["style"])
    width, height = platform["size"]
    agent_memory = build_agent_memory_context(form)

    subject = translate_fragment(
        form["subject"],
        fallback=str(agent_memory["primary_subject"] or "learned visual subject"),
    )
    selling_points = translate_fragment(form["selling_points"])
    color_prompt = build_color_prompt(form["brand_colors"])
    extra_notes = translate_fragment(form["extra_notes"])

    prompt_parts = [
        campaign["prompt"],
        platform["prompt"],
        style["prompt"],
        f"focus on {subject}",
        "text-free layout",
    ]

    if selling_points:
        prompt_parts.append(f"selling points {selling_points}")
    if color_prompt:
        prompt_parts.append(color_prompt)
    if agent_memory["prompt"]:
        prompt_parts.append(str(agent_memory["prompt"]))
    if extra_notes:
        prompt_parts.append(extra_notes)
    prompt_parts.append("rich detailed background, believable environment, soft focus")

    base_prompt = limit_prompt_words(", ".join(part for part in prompt_parts if part))
    model_prompt = enrich_prompt(base_prompt)

    return {
        "creative_brief": build_creative_brief(form),
        "model_prompt": model_prompt,
        "campaign_label": campaign["label"],
        "platform_label": platform["label"],
        "style_label": style["label"],
        "width": normalize_size(width),
        "height": normalize_size(height),
        "prompt_strategy": "business_form",
        "agent_reference_count": len(agent_memory["records"]),
        "agent_reference_summary": str(agent_memory["summary"]),
        "agent_primary_subject": str(agent_memory["primary_subject"]),
        "agent_mode": str(agent_memory["mode"]),
    }


@lru_cache(maxsize=2)
def load_pipeline(model_id: str):
    device, dtype = get_runtime()
    try:
        # local_files_only 可以避免页面看起来像“卡住”，实际上却在后台悄悄下载模型。
        pipe = AutoPipelineForText2Image.from_pretrained(
            model_id,
            torch_dtype=dtype,
            use_safetensors=True,
            local_files_only=True,
            requires_safety_checker=False,
        )
    except OSError as exc:
        raise RuntimeError(
            f"本地模型 {model_id} 暂时不可用。请先下载该模型，或把 FINAL_MODEL_ID 改成本机已有模型。"
        ) from exc
    pipe.enable_attention_slicing()
    if hasattr(pipe, "vae") and hasattr(pipe.vae, "enable_slicing"):
        pipe.vae.enable_slicing()
    pipe.set_progress_bar_config(disable=True)
    pipe.to(device)
    return pipe


def render_metadata(
    steps: int,
    base_seed: int,
    prompt_info: Dict[str, object],
    model_id: str = PREVIEW_MODEL_ID,
    guidance_scale: float = GUIDANCE_SCALE,
    quality_mode: str = "preview",
) -> Dict[str, str]:
    return {
        "model": model_id,
        "quality_mode": quality_mode,
        "device": get_runtime()[0],
        "steps": str(steps),
        "guidance_scale": str(guidance_scale),
        "base_seed": str(base_seed),
        "batch_size": str(TOTAL_VARIANTS),
        "size": f"{prompt_info['width']}x{prompt_info['height']}",
        "campaign": str(prompt_info["campaign_label"]),
        "platform": str(prompt_info["platform_label"]),
        "style": str(prompt_info["style_label"]),
        "creative_brief": str(prompt_info["creative_brief"]),
        "model_prompt": str(prompt_info["model_prompt"]),
        "prompt_strategy": str(prompt_info["prompt_strategy"]),
        "agent_reference_count": str(prompt_info["agent_reference_count"]),
        "agent_reference_summary": str(prompt_info["agent_reference_summary"]),
        "agent_primary_subject": str(prompt_info["agent_primary_subject"]),
        "agent_mode": str(prompt_info["agent_mode"]),
        "negative_prompt": NEGATIVE_PROMPT,
    }


def parse_seed(seed: str) -> int:
    normalized = normalize_text(seed)
    if not normalized:
        return random.randint(0, 2**31 - 1)
    return int(normalized)


def create_batch_token() -> str:
    return datetime.now().strftime("%Y%m%d-%H%M%S")


def build_image_record(
    batch_token: str,
    variant_seed: int,
    variant_index: int,
    quality_mode: str = "preview",
) -> Dict[str, str]:
    prefix = "final" if quality_mode == "final" else "generated"
    filename = f"{prefix}-{batch_token}-{variant_seed}.png"
    return {
        "url": f"/outputs/{filename}",
        "filename": filename,
        "seed": str(variant_seed),
        "label": "高清成图" if quality_mode == "final" else f"方案 {variant_index + 1}",
    }


def build_existing_records(
    batch_token: str,
    base_seed: int,
    count: int,
    quality_mode: str = "preview",
) -> List[Dict[str, str]]:
    return [
        build_image_record(
            batch_token,
            variant_seed_for(base_seed, variant_index),
            variant_index,
            quality_mode=quality_mode,
        )
        for variant_index in range(count)
    ]


def variant_seed_for(base_seed: int, variant_index: int) -> int:
    return base_seed + (variant_index * 9973)


def build_variant_prompt(base_prompt: str, variant_index: int) -> str:
    scene_hint = BACKGROUND_SCENE_HINTS[variant_index % len(BACKGROUND_SCENE_HINTS)]
    composition_hint = COMPOSITION_VARIANTS[variant_index % len(COMPOSITION_VARIANTS)]
    return limit_prompt_words(
        f"{base_prompt}, {scene_hint}, {composition_hint}",
        max_words=65,
    )


def generate_image_variants(
    form: Dict[str, str],
    steps: int,
    seed: str,
    start_index: int,
    count: int,
    batch_token: Optional[str] = None,
    quality_mode: str = "preview",
):
    subject = normalize_text(form["subject"])
    if not subject:
        raise ValueError("请先输入生成需求。")
    is_final = quality_mode == "final"
    model_id = FINAL_MODEL_ID if is_final else PREVIEW_MODEL_ID
    guidance_scale = FINAL_GUIDANCE_SCALE if is_final else GUIDANCE_SCALE
    # 预览继续用 sd-turbo 的低步数；终稿使用更强模型和更多步数追求稳定细节。
    steps = FINAL_INFERENCE_STEPS if is_final else max(1, min(int(steps), 4))
    base_seed = parse_seed(seed)
    prompt_info = build_cover_prompt(form)
    pipe = load_pipeline(model_id)

    images: List[Dict[str, str]] = []
    batch_token = batch_token or create_batch_token()
    width = int(prompt_info["width"])
    height = int(prompt_info["height"])

    with torch.inference_mode():
        for index in range(start_index, start_index + count):
            # 每张候选图沿用同一个 prompt，但把 seed 依次往后推，
            # 这样同一批图会风格相关，又不会完全一样。
            variant_seed = variant_seed_for(base_seed, index)
            torch.manual_seed(variant_seed)
            variant_prompt = build_variant_prompt(str(prompt_info["model_prompt"]), index)
            result = pipe(
                prompt=variant_prompt,
                negative_prompt=NEGATIVE_PROMPT,
                num_inference_steps=steps,
                guidance_scale=guidance_scale,
                width=width,
                height=height,
            )

            image = result.images[0]
            image_record = build_image_record(
                batch_token,
                variant_seed,
                index,
                quality_mode=quality_mode,
            )
            image.save(OUTPUT_DIR / image_record["filename"])
            images.append(image_record)

    return (
        images,
        render_metadata(
            steps,
            base_seed,
            prompt_info,
            model_id=model_id,
            guidance_scale=guidance_scale,
            quality_mode=quality_mode,
        ),
        str(base_seed),
        batch_token,
    )


def list_recent_outputs(limit: int = 8) -> List[Dict[str, str]]:
    recent = sorted(
        list(OUTPUT_DIR.glob("generated-*.png")) + list(OUTPUT_DIR.glob("final-*.png")),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    )[:limit]
    return [{"url": f"/outputs/{path.name}", "filename": path.name} for path in recent]


def select_options(source: Dict[str, Dict[str, object]]) -> List[Dict[str, object]]:
    return [{"key": key, **value} for key, value in source.items()]


def default_form() -> Dict[str, object]:
    return {
        "campaign_type": "product_launch",
        "subject": "",
        "platform": "rednote",
        "style": "premium_minimal",
        "selling_points": "",
        "brand_colors": "",
        "extra_notes": "",
        "steps": 4,
        "seed": "",
    }


def normalize_generation_payload(payload: Dict[str, object]) -> Dict[str, str]:
    form = default_form()
    form.update({key: value for key, value in payload.items() if key in form})
    return {
        "campaign_type": str(form["campaign_type"]),
        "subject": str(form["subject"]),
        "platform": str(form["platform"]),
        "style": str(form["style"]),
        "selling_points": str(form["selling_points"]),
        "brand_colors": str(form["brand_colors"]),
        "extra_notes": str(form["extra_notes"]),
        "steps": str(form["steps"]),
        "seed": str(form["seed"]),
    }


def creative_form_from_payload(form: Dict[str, str]) -> Dict[str, str]:
    return {
        "campaign_type": form["campaign_type"],
        "subject": form["subject"],
        "platform": form["platform"],
        "style": form["style"],
        "selling_points": form["selling_points"],
        "brand_colors": form["brand_colors"],
        "extra_notes": form["extra_notes"],
    }


def client_state() -> Dict[str, object]:
    return {
        "runtime_message": runtime_message(),
        "agent_status": LEARNING_AGENT.status_snapshot(),
        "auto_web_status": AUTO_WEB_LEARNER.status_snapshot(),
        "agent_recent": LEARNING_AGENT.recent_records(),
        "history": list_recent_outputs(),
        "campaign_options": select_options(CAMPAIGN_PRESETS),
        "platform_options": select_options(PLATFORM_PRESETS),
        "style_options": select_options(STYLE_PRESETS),
        "form": default_form(),
    }


def page_context(request: Request, **extra):
    # 页面所有状态都复用同一个模板，所以默认上下文统一在这里组织。
    # 这样首页、预览结果、报错页和“继续生成”状态都能保持一致。
    context = {
        "request": request,
        "runtime_message": runtime_message(),
        "images": [],
        "error": None,
        "meta": None,
        "can_generate_more": False,
        "can_generate_final": False,
        "continue_form": None,
        "agent_notice": None,
        "agent_status": LEARNING_AGENT.status_snapshot(),
        "auto_web_status": AUTO_WEB_LEARNER.status_snapshot(),
        "agent_recent": LEARNING_AGENT.recent_records(),
        "history": list_recent_outputs(),
        "campaign_options": select_options(CAMPAIGN_PRESETS),
        "platform_options": select_options(PLATFORM_PRESETS),
        "style_options": select_options(STYLE_PRESETS),
        "form": default_form(),
    }
    context.update(extra)
    return context


@web_app.on_event("startup")
def start_learning_agent() -> None:
    LEARNING_AGENT.start()
    AUTO_WEB_LEARNER.start()


@web_app.on_event("shutdown")
def stop_learning_agent() -> None:
    AUTO_WEB_LEARNER.stop()
    LEARNING_AGENT.stop()


@web_app.get("/favicon.ico", include_in_schema=False)
def favicon():
    return Response(status_code=204)


@web_app.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse("index.html", page_context(request))


@web_app.get("/api/state")
def api_state():
    return client_state()


@web_app.post("/api/generate")
async def api_generate(request: Request):
    payload = await request.json()
    form = normalize_generation_payload(payload)
    creative_form = creative_form_from_payload(form)
    try:
        images, meta, seed, batch_token = generate_image_variants(
            creative_form,
            int(form["steps"]),
            form["seed"],
            start_index=0,
            count=PREVIEW_VARIANTS,
        )
    except Exception as exc:
        return JSONResponse({"error": str(exc), "state": client_state()}, status_code=500)

    form["seed"] = seed
    continue_form = dict(form)
    continue_form["batch_token"] = batch_token
    return {
        "images": images,
        "meta": meta,
        "form": form,
        "continue_form": continue_form,
        "can_generate_more": True,
        "can_generate_final": True,
        "state": client_state(),
    }


@web_app.post("/api/generate-more")
async def api_generate_more(request: Request):
    payload = await request.json()
    form = normalize_generation_payload(payload)
    batch_token = str(payload.get("batch_token", ""))
    if not batch_token:
        return JSONResponse({"error": "缺少 batch_token，请先生成预览。"}, status_code=400)
    creative_form = creative_form_from_payload(form)
    try:
        new_images, meta, seed, batch_token = generate_image_variants(
            creative_form,
            int(form["steps"]),
            form["seed"],
            start_index=PREVIEW_VARIANTS,
            count=TOTAL_VARIANTS - PREVIEW_VARIANTS,
            batch_token=batch_token,
        )
    except Exception as exc:
        return JSONResponse({"error": str(exc), "state": client_state()}, status_code=500)

    form["seed"] = seed
    continue_form = dict(form)
    continue_form["batch_token"] = batch_token
    images = build_existing_records(batch_token, parse_seed(seed), PREVIEW_VARIANTS) + new_images
    return {
        "images": images,
        "meta": meta,
        "form": form,
        "continue_form": continue_form,
        "can_generate_more": False,
        "can_generate_final": True,
        "state": client_state(),
    }


@web_app.post("/api/generate-final")
async def api_generate_final(request: Request):
    payload = await request.json()
    form = normalize_generation_payload(payload)
    batch_token = str(payload.get("batch_token", ""))
    if not batch_token:
        return JSONResponse({"error": "缺少 batch_token，请先生成预览。"}, status_code=400)
    creative_form = creative_form_from_payload(form)
    try:
        final_images, meta, seed, batch_token = generate_image_variants(
            creative_form,
            int(form["steps"]),
            form["seed"],
            start_index=0,
            count=1,
            batch_token=batch_token,
            quality_mode="final",
        )
    except Exception as exc:
        return JSONResponse({"error": str(exc), "state": client_state()}, status_code=500)

    form["seed"] = seed
    images = build_existing_records(batch_token, parse_seed(seed), PREVIEW_VARIANTS) + final_images
    return {
        "images": images,
        "meta": meta,
        "form": form,
        "continue_form": None,
        "can_generate_more": False,
        "can_generate_final": False,
        "state": client_state(),
    }


@web_app.post("/api/agent/scan")
async def api_agent_scan(request: Request):
    try:
        LEARNING_AGENT.scan_once()
    except Exception as exc:
        return JSONResponse({"error": f"Agent 扫描失败：{exc}", "state": client_state()}, status_code=500)
    return {"notice": "Agent 已完成一次手动扫描。", "state": client_state()}


@web_app.post("/api/agent/download-now")
async def api_agent_download_now(request: Request):
    try:
        downloaded_count = AUTO_WEB_LEARNER.run_once()
    except Exception as exc:
        return JSONResponse({"error": f"联网学习失败：{exc}", "state": client_state()}, status_code=500)
    return {"notice": f"联网学习完成，本次新增 {downloaded_count} 张图片。", "state": client_state()}


@web_app.post("/api/agent/upload-images")
async def api_agent_upload_images(files: List[UploadFile] = File(...)):
    saved_count = 0
    skipped_count = 0
    for upload in files:
        suffix = Path(upload.filename or "").suffix.lower()
        if suffix not in IMAGE_EXTENSIONS:
            skipped_count += 1
            continue
        target_path = MANUAL_UPLOAD_DIR / safe_upload_filename(upload.filename or "image")
        content = await upload.read()
        if not content:
            skipped_count += 1
            continue
        target_path.write_bytes(content)
        if not verify_image_file(target_path):
            target_path.unlink(missing_ok=True)
            skipped_count += 1
            continue
        saved_count += 1

    try:
        LEARNING_AGENT.scan_once()
    except Exception as exc:
        return JSONResponse({"error": f"图片已上传，但 Agent 扫描失败：{exc}", "state": client_state()}, status_code=500)

    notice = f"已手动添加 {saved_count} 张图片并完成学习。"
    if skipped_count:
        notice += f" 已跳过 {skipped_count} 个非图片或无效文件。"
    return {"notice": notice, "state": client_state()}


@web_app.post("/agent/scan", response_class=HTMLResponse)
def agent_scan(
    request: Request,
    campaign_type: str = Form("product_launch"),
    subject: str = Form(""),
    platform: str = Form("rednote"),
    style: str = Form("premium_minimal"),
    selling_points: str = Form(""),
    brand_colors: str = Form(""),
    extra_notes: str = Form(""),
    steps: int = Form(4),
    seed: str = Form(""),
):
    form = {
        "campaign_type": campaign_type,
        "subject": subject,
        "platform": platform,
        "style": style,
        "selling_points": selling_points,
        "brand_colors": brand_colors,
        "extra_notes": extra_notes,
        "steps": steps,
        "seed": seed,
    }

    try:
        LEARNING_AGENT.scan_once()
    except Exception as exc:
        return templates.TemplateResponse(
            "index.html",
            page_context(
                request,
                form=form,
                error=f"Agent 扫描失败：{exc}",
            ),
            status_code=500,
        )

    return templates.TemplateResponse(
        "index.html",
        page_context(
            request,
            form=form,
            agent_notice="Agent 已完成一次手动扫描。",
        ),
    )


@web_app.post("/agent/download-now", response_class=HTMLResponse)
def agent_download_now(
    request: Request,
    campaign_type: str = Form("product_launch"),
    subject: str = Form(""),
    platform: str = Form("rednote"),
    style: str = Form("premium_minimal"),
    selling_points: str = Form(""),
    brand_colors: str = Form(""),
    extra_notes: str = Form(""),
    steps: int = Form(4),
    seed: str = Form(""),
):
    form = {
        "campaign_type": campaign_type,
        "subject": subject,
        "platform": platform,
        "style": style,
        "selling_points": selling_points,
        "brand_colors": brand_colors,
        "extra_notes": extra_notes,
        "steps": steps,
        "seed": seed,
    }

    try:
        downloaded_count = AUTO_WEB_LEARNER.run_once()
    except Exception as exc:
        return templates.TemplateResponse(
            "index.html",
            page_context(
                request,
                form=form,
                error=f"联网学习失败：{exc}",
            ),
            status_code=500,
        )

    return templates.TemplateResponse(
        "index.html",
        page_context(
            request,
            form=form,
            agent_notice=f"联网学习完成，本次新增 {downloaded_count} 张图片。",
        ),
    )


@web_app.post("/generate", response_class=HTMLResponse)
def generate(
    request: Request,
    campaign_type: str = Form("product_launch"),
    subject: str = Form(""),
    platform: str = Form("rednote"),
    style: str = Form("premium_minimal"),
    selling_points: str = Form(""),
    brand_colors: str = Form(""),
    extra_notes: str = Form(""),
    steps: int = Form(4),
    seed: str = Form(""),
):
    form = {
        "campaign_type": campaign_type,
        "subject": subject,
        "platform": platform,
        "style": style,
        "selling_points": selling_points,
        "brand_colors": brand_colors,
        "extra_notes": extra_notes,
        "steps": steps,
        "seed": seed,
    }

    creative_form = {
        "campaign_type": campaign_type,
        "subject": subject,
        "platform": platform,
        "style": style,
        "selling_points": selling_points,
        "brand_colors": brand_colors,
        "extra_notes": extra_notes,
    }

    try:
        # 第一次请求只生成 1 张预览图。这样首屏返回会快很多，
        # 用户先判断方向是否正确，再决定要不要继续扩展成整组图片。
        images, meta, seed, batch_token = generate_image_variants(
            creative_form,
            steps,
            seed,
            start_index=0,
            count=PREVIEW_VARIANTS,
        )
    except Exception as exc:
        return templates.TemplateResponse(
            "index.html",
            page_context(
                request,
                error=str(exc),
                form=form,
            ),
            status_code=500,
        )

    form["seed"] = seed
    continue_form = dict(form)
    continue_form["batch_token"] = batch_token
    return templates.TemplateResponse(
        "index.html",
        page_context(
            request,
            images=images,
            meta=meta,
            form=form,
            can_generate_more=True,
            can_generate_final=True,
            continue_form=continue_form,
        ),
    )


@web_app.post("/generate-more", response_class=HTMLResponse)
def generate_more(
    request: Request,
    campaign_type: str = Form("product_launch"),
    subject: str = Form(""),
    platform: str = Form("rednote"),
    style: str = Form("premium_minimal"),
    selling_points: str = Form(""),
    brand_colors: str = Form(""),
    extra_notes: str = Form(""),
    steps: int = Form(4),
    seed: str = Form(...),
    batch_token: str = Form(...),
):
    form = {
        "campaign_type": campaign_type,
        "subject": subject,
        "platform": platform,
        "style": style,
        "selling_points": selling_points,
        "brand_colors": brand_colors,
        "extra_notes": extra_notes,
        "steps": steps,
        "seed": seed,
    }

    creative_form = {
        "campaign_type": campaign_type,
        "subject": subject,
        "platform": platform,
        "style": style,
        "selling_points": selling_points,
        "brand_colors": brand_colors,
        "extra_notes": extra_notes,
    }

    try:
        # 第二次请求沿用同一组 batch token 和 seed 序列，
        # 这样后续 3 张图仍然属于用户刚刚确认过的那一组方案。
        new_images, meta, seed, batch_token = generate_image_variants(
            creative_form,
            steps,
            seed,
            start_index=PREVIEW_VARIANTS,
            count=TOTAL_VARIANTS - PREVIEW_VARIANTS,
            batch_token=batch_token,
        )
    except Exception as exc:
        preview_images = build_existing_records(batch_token, parse_seed(seed), PREVIEW_VARIANTS)
        continue_form = dict(form)
        continue_form["batch_token"] = batch_token
        return templates.TemplateResponse(
            "index.html",
            page_context(
                request,
                error=str(exc),
                form=form,
                images=preview_images,
                meta=render_metadata(steps, parse_seed(seed), build_cover_prompt(creative_form)),
                can_generate_more=True,
                can_generate_final=True,
                continue_form=continue_form,
            ),
            status_code=500,
        )

    form["seed"] = seed
    continue_form = dict(form)
    continue_form["batch_token"] = batch_token
    all_images = build_existing_records(batch_token, parse_seed(seed), PREVIEW_VARIANTS) + new_images
    return templates.TemplateResponse(
        "index.html",
        page_context(
            request,
            images=all_images,
            meta=meta,
            form=form,
            can_generate_more=False,
            can_generate_final=True,
            continue_form=continue_form,
        ),
    )


@web_app.post("/generate-final", response_class=HTMLResponse)
def generate_final(
    request: Request,
    campaign_type: str = Form("product_launch"),
    subject: str = Form(""),
    platform: str = Form("rednote"),
    style: str = Form("premium_minimal"),
    selling_points: str = Form(""),
    brand_colors: str = Form(""),
    extra_notes: str = Form(""),
    steps: int = Form(4),
    seed: str = Form(...),
    batch_token: str = Form(...),
):
    form = {
        "campaign_type": campaign_type,
        "subject": subject,
        "platform": platform,
        "style": style,
        "selling_points": selling_points,
        "brand_colors": brand_colors,
        "extra_notes": extra_notes,
        "steps": steps,
        "seed": seed,
    }

    creative_form = {
        "campaign_type": campaign_type,
        "subject": subject,
        "platform": platform,
        "style": style,
        "selling_points": selling_points,
        "brand_colors": brand_colors,
        "extra_notes": extra_notes,
    }
    continue_form = dict(form)
    continue_form["batch_token"] = batch_token

    try:
        final_images, meta, seed, batch_token = generate_image_variants(
            creative_form,
            steps,
            seed,
            start_index=0,
            count=1,
            batch_token=batch_token,
            quality_mode="final",
        )
    except Exception as exc:
        preview_images = build_existing_records(batch_token, parse_seed(seed), PREVIEW_VARIANTS)
        return templates.TemplateResponse(
            "index.html",
            page_context(
                request,
                error=str(exc),
                form=form,
                images=preview_images,
                meta=render_metadata(steps, parse_seed(seed), build_cover_prompt(creative_form)),
                can_generate_more=True,
                can_generate_final=True,
                continue_form=continue_form,
            ),
            status_code=500,
        )

    form["seed"] = seed
    images = build_existing_records(batch_token, parse_seed(seed), PREVIEW_VARIANTS) + final_images
    return templates.TemplateResponse(
        "index.html",
        page_context(
            request,
            images=images,
            meta=meta,
            form=form,
            can_generate_more=False,
            can_generate_final=False,
            continue_form=None,
        ),
    )


def open_browser_later(url: str) -> None:
    def _open():
        time.sleep(1.0)
        webbrowser.open(url)

    threading.Thread(target=_open, daemon=True).start()


if __name__ == "__main__":
    port = PORT or find_open_port()
    url = f"http://{HOST}:{port}"
    print(f"Starting local app at {url}")
    open_browser_later(url)
    uvicorn.run(web_app, host=HOST, port=port, log_level="info")
