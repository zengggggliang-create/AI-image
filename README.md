# Local AI Image Agent

This workspace contains a local Python image-generation agent built with `diffusers`, a lightweight `FastAPI` web UI, and a background learning loop that watches a reference-image folder.

## What it does

- Runs a local browser UI on your machine
- Uses `stabilityai/sd-turbo` by default
- Uses `stabilityai/sd-turbo` for fast previews and a configurable stronger final model for high-quality output
- Detects Apple Silicon `MPS` automatically when PyTorch exposes it
- Opens the app in your browser when launched
- Watches `agent_inbox/` for new images
- Periodically downloads open-license images from Openverse for autonomous learning
- Learns visual cues from those images and stores memory in `agent_data/memory.json`
- Reuses learned visual experience to guide future image generation
- Can infer the generation subject from recently learned images when the subject field is left empty

## Main files

- `app.py`: the local web server and generation logic
- `templates/index.html`: the browser UI
- `requirements.txt`: Python dependencies
- `launch.command`: one-click launcher for macOS
- `agent_inbox/`: drop reference images here for the agent to learn from
- `agent_data/memory.json`: learned image memory
- `agent_inbox/openverse_source_manifest.json`: source and license records for Openverse reference images
- `agent_inbox/auto_web_source_manifest.json`: source and license records for automatic web-learning images
- `scripts/download_openverse_references.py`: downloads open-license reference images for cars, pets, and furniture
- `scripts/download_commons_references.py`: optional Wikimedia Commons reference-image downloader

## Automatic web learning

When the app starts, the Agent also starts an automatic Openverse downloader. It downloads a small batch of commercial-license, non-mature images into categorized folders under `agent_inbox/auto-web/`, records source/license metadata, and immediately asks the Agent to scan and learn from the new files. Categories include cars, pets, furniture, food, beauty, electronics, fashion, and home decor.

Useful environment variables:

- `AUTO_WEB_LEARNING_ENABLED=0`: disable automatic web learning
- `AUTO_WEB_DOWNLOAD_INTERVAL=3600`: seconds between automatic download rounds
- `AUTO_WEB_DOWNLOAD_BATCH=8`: images to download per round
- `AUTO_WEB_MAX_IMAGES=1000`: maximum automatic web-learning images to keep downloading

## Preview and final generation

Fast previews use `PREVIEW_MODEL_ID`, which defaults to `stabilityai/sd-turbo` and stays limited to a few steps. The "高清成图" button uses `FINAL_MODEL_ID`, which defaults to `stabilityai/stable-diffusion-xl-base-1.0`, with more inference steps.

Useful environment variables:

- `PREVIEW_MODEL_ID=stabilityai/sd-turbo`: fast preview model
- `FINAL_MODEL_ID=stabilityai/stable-diffusion-xl-base-1.0`: stronger final model
- `FINAL_INFERENCE_STEPS=24`: final render steps
- `FINAL_GUIDANCE_SCALE=5.5`: final prompt guidance

## First run

The first image generation downloads model weights, so it can take a while.
