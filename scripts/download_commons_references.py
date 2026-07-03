import json
import mimetypes
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Optional, Tuple


BASE_DIR = Path(__file__).resolve().parents[1]
INBOX_DIR = BASE_DIR / "agent_inbox"
MANIFEST_PATH = INBOX_DIR / "source_manifest.json"

USER_AGENT = "AI-image-local-agent/1.0 (local educational dataset builder)"
COMMONS_API = "https://commons.wikimedia.org/w/api.php"

TARGETS = {
    "cars": {
        "target": 34,
        "queries": [
            "sports car automobile",
            "electric car automobile",
            "car showroom",
            "luxury car",
            "automobile interior",
            "vehicle product photography",
            "car exterior",
            "automobile front view",
            "sedan automobile",
            "convertible car",
            "car dashboard",
            "car at motor show",
        ],
    },
    "pets": {
        "target": 33,
        "queries": [
            "dog portrait",
            "cat portrait",
            "pet dog",
            "pet cat",
            "puppy",
            "kitten",
            "golden retriever dog",
            "Maltese dog",
            "domestic cat",
            "pet portrait",
            "dog sitting",
            "cat sitting",
        ],
    },
    "furniture": {
        "target": 33,
        "queries": [
            "sofa furniture",
            "chair furniture",
            "table furniture",
            "interior furniture",
            "modern furniture",
            "living room furniture",
            "wooden chair",
            "armchair furniture",
            "dining table furniture",
            "bedroom furniture",
            "cabinet furniture",
            "office chair furniture",
        ],
    },
}


def request_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=12) as response:
        return json.loads(response.read().decode("utf-8"))


def commons_search(query: str, limit: int = 50, offset: int = 0) -> list[dict]:
    params = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrnamespace": 6,
        "gsrlimit": str(limit),
        "gsroffset": str(offset),
        "gsrsearch": query,
        "prop": "imageinfo",
        "iiprop": "url|mime|extmetadata",
        "iiurlwidth": "900",
    }
    url = f"{COMMONS_API}?{urllib.parse.urlencode(params)}"
    payload = request_json(url)
    pages = payload.get("query", {}).get("pages", {})
    return list(pages.values())


def safe_text(value: str) -> str:
    return " ".join((value or "").replace("\n", " ").split())


def extension_for(mime: str, url: str) -> str:
    suffix = mimetypes.guess_extension(mime or "") or Path(urllib.parse.urlparse(url).path).suffix
    if suffix.lower() in {".jpe", ".jpeg"}:
        return ".jpg"
    if suffix.lower() in {".jpg", ".png", ".webp"}:
        return suffix.lower()
    return ".jpg"


def image_record(page: dict, category: str, index: int) -> Optional[Tuple[Path, dict]]:
    imageinfo = (page.get("imageinfo") or [{}])[0]
    mime = imageinfo.get("mime", "")
    if mime not in {"image/jpeg", "image/png", "image/webp"}:
        return None

    source_url = imageinfo.get("thumburl") or imageinfo.get("url")
    if not source_url:
        return None

    extmetadata = imageinfo.get("extmetadata", {})
    license_short = safe_text(extmetadata.get("LicenseShortName", {}).get("value", ""))
    usage_terms = safe_text(extmetadata.get("UsageTerms", {}).get("value", ""))
    author = safe_text(extmetadata.get("Artist", {}).get("value", ""))
    credit = safe_text(extmetadata.get("Credit", {}).get("value", ""))
    attribution_required = safe_text(extmetadata.get("AttributionRequired", {}).get("value", ""))

    title = page.get("title", "")
    ext = extension_for(mime, source_url)
    path = INBOX_DIR / category / f"{category}-{index:03d}{ext}"
    record = {
        "category": category,
        "local_path": str(path.relative_to(INBOX_DIR)),
        "title": title,
        "source_page": f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(title.replace(' ', '_'))}",
        "download_url": source_url,
        "license": license_short or usage_terms,
        "usage_terms": usage_terms,
        "author": author,
        "credit": credit,
        "attribution_required": attribution_required,
    }
    return path, record


def download_file(url: str, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=12) as response:
        path.write_bytes(response.read())


def load_existing_manifest() -> list[dict]:
    if not MANIFEST_PATH.exists():
        return []
    try:
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []


def main() -> None:
    INBOX_DIR.mkdir(exist_ok=True)
    manifest = load_existing_manifest()
    seen_titles = {item.get("title") for item in manifest}
    seen_urls = {item.get("download_url") for item in manifest}

    for category, spec in TARGETS.items():
        category_dir = INBOX_DIR / category
        category_dir.mkdir(parents=True, exist_ok=True)
        existing_count = len([path for path in category_dir.iterdir() if path.is_file()])
        index = existing_count + 1

        for query in spec["queries"]:
            if len([item for item in manifest if item.get("category") == category]) >= spec["target"]:
                break

            for offset in range(0, 300, 50):
                if len([item for item in manifest if item.get("category") == category]) >= spec["target"]:
                    break

                try:
                    pages = commons_search(query, offset=offset)
                except Exception:
                    continue

                if not pages:
                    break

                for page in pages:
                    if len([item for item in manifest if item.get("category") == category]) >= spec["target"]:
                        break

                    title = page.get("title")
                    if title in seen_titles:
                        continue

                    candidate = image_record(page, category, index)
                    if candidate is None:
                        continue

                    path, record = candidate
                    if record["download_url"] in seen_urls or path.exists():
                        continue

                    try:
                        download_file(record["download_url"], path)
                    except Exception:
                        continue

                    manifest.append(record)
                    seen_titles.add(record["title"])
                    seen_urls.add(record["download_url"])
                    index += 1
                    print(f"downloaded {record['local_path']}", flush=True)
                    time.sleep(0.08)

    MANIFEST_PATH.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    counts = {
        category: len([item for item in manifest if item.get("category") == category])
        for category in TARGETS
    }
    print(json.dumps({"counts": counts, "total": sum(counts.values())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
