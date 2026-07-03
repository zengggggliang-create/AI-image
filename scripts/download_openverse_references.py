import json
import mimetypes
import time
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from PIL import Image, UnidentifiedImageError


BASE_DIR = Path(__file__).resolve().parents[1]
INBOX_DIR = BASE_DIR / "agent_inbox"
MANIFEST_PATH = INBOX_DIR / "openverse_source_manifest.json"

OPENVERSE_API = "https://api.openverse.org/v1/images/"
USER_AGENT = "AI-image-local-agent/1.0 (local educational dataset builder)"

TARGETS = {
    "cars": {
        "target": 34,
        "queries": [
            "car advertisement",
            "car showroom",
            "sports car",
            "electric car",
            "luxury car",
            "automobile interior",
        ],
    },
    "pets": {
        "target": 33,
        "queries": [
            "pet advertisement",
            "dog portrait",
            "cat portrait",
            "puppy",
            "kitten",
            "pet product",
        ],
    },
    "furniture": {
        "target": 33,
        "queries": [
            "furniture advertisement",
            "sofa showroom",
            "chair furniture",
            "living room furniture",
            "modern furniture",
            "interior furniture",
        ],
    },
}


def request_json(url: str) -> dict:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read().decode("utf-8"))


def search_openverse(query: str, page: int, page_size: int = 20) -> List[dict]:
    params = {
        "q": query,
        "page": str(page),
        "page_size": str(page_size),
        "license_type": "commercial",
        "mature": "false",
    }
    url = f"{OPENVERSE_API}?{urllib.parse.urlencode(params)}"
    payload = request_json(url)
    return payload.get("results", [])


def safe_text(value: Optional[str]) -> str:
    return " ".join((value or "").replace("\n", " ").split())


def extension_for(url: str, filetype: Optional[str]) -> str:
    suffix = mimetypes.guess_extension(filetype or "") or Path(urllib.parse.urlparse(url).path).suffix
    suffix = suffix.lower()
    if suffix in {".jpe", ".jpeg"}:
        return ".jpg"
    if suffix in {".jpg", ".png", ".webp"}:
        return suffix
    return ".jpg"


def load_manifest() -> List[dict]:
    if not MANIFEST_PATH.exists():
        return []
    try:
        return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    except Exception:
        return []


def collect_candidates(category: str, target: int, existing_ids: set) -> List[dict]:
    candidates: List[dict] = []
    seen_ids = set(existing_ids)

    for query in TARGETS[category]["queries"]:
        for page in range(1, 8):
            if len(candidates) >= target * 3:
                return candidates
            try:
                results = search_openverse(query, page=page)
            except Exception:
                continue

            if not results:
                break

            for item in results:
                image_id = item.get("id")
                if not image_id or image_id in seen_ids:
                    continue
                if item.get("mature"):
                    continue
                image_url = item.get("thumbnail") or item.get("url")
                if not image_url:
                    continue
                seen_ids.add(image_id)
                item["agent_category"] = category
                candidates.append(item)

    return candidates


def verify_image(path: Path) -> bool:
    try:
        with Image.open(path) as image:
            image.verify()
        return True
    except (UnidentifiedImageError, OSError):
        return False


def download_candidate(item: dict, index: int) -> Optional[dict]:
    category = item["agent_category"]
    image_url = item.get("thumbnail") or item.get("url")
    ext = extension_for(image_url, item.get("filetype"))
    local_path = INBOX_DIR / "openverse" / category / f"{category}-openverse-{index:03d}{ext}"
    local_path.parent.mkdir(parents=True, exist_ok=True)

    request = urllib.request.Request(image_url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=18) as response:
            local_path.write_bytes(response.read())
    except Exception:
        return None

    if not verify_image(local_path):
        local_path.unlink(missing_ok=True)
        return None

    return {
        "category": category,
        "local_path": str(local_path.relative_to(INBOX_DIR)),
        "title": safe_text(item.get("title")),
        "source_page": item.get("foreign_landing_url"),
        "download_url": image_url,
        "provider": item.get("provider"),
        "source": item.get("source"),
        "license": item.get("license"),
        "license_version": item.get("license_version"),
        "license_url": item.get("license_url"),
        "creator": safe_text(item.get("creator")),
        "creator_url": item.get("creator_url"),
        "attribution": safe_text(item.get("attribution")),
        "openverse_id": item.get("id"),
    }


def existing_category_count(manifest: List[dict], category: str) -> int:
    return len([item for item in manifest if item.get("category") == category])


def cleanup_unmanifested_files(manifest: List[dict]) -> None:
    keep_paths = {
        (INBOX_DIR / item["local_path"]).resolve()
        for item in manifest
        if item.get("local_path")
    }
    openverse_dir = INBOX_DIR / "openverse"
    if not openverse_dir.exists():
        return
    for path in openverse_dir.rglob("*"):
        if path.is_file() and path.resolve() not in keep_paths:
            path.unlink()


def main() -> None:
    INBOX_DIR.mkdir(exist_ok=True)
    manifest = load_manifest()
    existing_ids = {item.get("openverse_id") for item in manifest if item.get("openverse_id")}
    next_index: Dict[str, int] = {
        category: existing_category_count(manifest, category) + 1
        for category in TARGETS
    }

    for category, spec in TARGETS.items():
        remaining = spec["target"] - existing_category_count(manifest, category)
        if remaining <= 0:
            continue

        candidates = collect_candidates(category, remaining, existing_ids)
        futures = []
        with ThreadPoolExecutor(max_workers=8) as pool:
            for candidate in candidates:
                if len(futures) >= remaining * 3:
                    break
                futures.append(pool.submit(download_candidate, candidate, next_index[category] + len(futures)))

            for future in as_completed(futures):
                if existing_category_count(manifest, category) >= spec["target"]:
                    break
                record = future.result()
                if not record:
                    continue
                if record["openverse_id"] in existing_ids:
                    continue
                manifest.append(record)
                existing_ids.add(record["openverse_id"])
                print(f"downloaded {record['local_path']}", flush=True)
                time.sleep(0.03)

        MANIFEST_PATH.write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    cleanup_unmanifested_files(manifest)
    counts = {
        category: existing_category_count(manifest, category)
        for category in TARGETS
    }
    print(json.dumps({"counts": counts, "total": sum(counts.values())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
