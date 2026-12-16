#!/usr/bin/env python3
"""Publish this folder to Neocities under /witness-repo/.

Key lookup: NEOCITIES_API_KEY environment variable, else ./neocities.key.
Python files, publishing tools, neocities.key, caches and hidden paths are
never uploaded. The witness manifest is uploaded separately, after all other
files succeed. Dry-run does not require an API key.
Use --inline-script to embed script.js in the uploaded index.html instead of
uploading a separate JavaScript file; local source files remain unchanged.

    python publish.py                 # upload to /witness-repo/
    python publish.py --dry-run       # list what would be uploaded
    python publish.py --prefix ""     # upload to the site root instead
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_PREFIX = "witness-repo"
SKIP_NAMES = {"publish.py", "publish.cmd", "neocities.key"}
SKIP_DIRS = {"__pycache__", ".git"}
BATCH = 40
API = "https://neocities.org/api"


def api_key():
    key = os.environ.get("NEOCITIES_API_KEY", "").strip()
    if key:
        return key
    key_file = HERE / "neocities.key"
    if key_file.exists():
        key = key_file.read_text(encoding="utf-8").strip()
        if key:
            return key
    sys.exit("no API key: set NEOCITIES_API_KEY or create neocities.key next to this script")


def collect():
    files = []
    for path in sorted(HERE.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(HERE)
        if relative.name in SKIP_NAMES:
            continue
        if any(part in SKIP_DIRS or part.startswith(".") for part in relative.parts):
            continue
        if path.suffix.lower() in {".py", ".pyw", ".pyc", ".pyo"}:
            continue
        files.append(path)
    manifest = HERE / "witnesses" / "index.json"
    if manifest in files:
        files.remove(manifest)
        files.append(manifest)
    return files


def post(url, body, key, content_type):
    request = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": content_type})
    with urllib.request.urlopen(request, timeout=240) as response:
        return json.loads(response.read().decode("utf-8"))


def inline_index():
    html = (HERE / "index.html").read_text(encoding="utf-8")
    script = (HERE / "script.js").read_text(encoding="utf-8")
    tag = '<script src="script.js"></script>'
    if html.count(tag) != 1:
        sys.exit("--inline-script requires exactly one script.js script tag in index.html")
    # Prevent a JS string/comment from prematurely closing the HTML script element.
    script = re.sub(r"</script", lambda match: r"<\/" + match.group(0)[2:], script, flags=re.I)
    return html.replace(tag, f"<script>\n{script}\n</script>").encode("utf-8")


def upload_batch(batch, prefix, key, overrides=None):
    boundary = "----witness" + uuid.uuid4().hex
    parts = []
    for path in batch:
        relative = path.relative_to(HERE).as_posix()
        remote = f"{prefix}/{relative}" if prefix else relative
        parts.append(f"--{boundary}\r\n".encode("utf-8"))
        parts.append(f'Content-Disposition: form-data; name="{remote}"; filename="{path.name}"\r\n'.encode("utf-8"))
        content_type = {
            ".js": "text/javascript",
            ".mjs": "text/javascript",
            ".cjs": "text/javascript",
            ".json": "application/json",
            ".html": "text/html",
            ".css": "text/css",
        }.get(path.suffix.lower()) or mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        parts.append(f"Content-Type: {content_type}\r\n\r\n".encode("ascii"))
        parts.append(overrides[path] if overrides and path in overrides else path.read_bytes())
        parts.append(b"\r\n")
    parts.append(f"--{boundary}--\r\n".encode("utf-8"))
    try:
        return post(f"{API}/upload", b"".join(parts), key,
                    f"multipart/form-data; boundary={boundary}")
    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", "replace")
        try:
            result = json.loads(body)
        except json.JSONDecodeError:
            result = None
        if isinstance(result, dict):
            return result
        return {"result": "error", "message": body, "http_status": error.code}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--prefix", default=DEFAULT_PREFIX,
                        help='remote folder (default witness-repo; use "" for the site root)')
    parser.add_argument("--dry-run", action="store_true",
                        help="list files that would be uploaded and exit")
    parser.add_argument("--batch", type=int, default=BATCH, help="files per API request")
    parser.add_argument("--inline-script", action="store_true",
                        help="embed script.js in uploaded index.html; keep local files separate")
    args = parser.parse_args(argv)

    if args.batch < 1:
        parser.error("--batch must be a positive integer")
    files = collect()
    overrides = {}
    if args.inline_script:
        overrides[HERE / "index.html"] = inline_index()
        files = [path for path in files if path != HERE / "script.js"]
    total = sum(len(overrides[path]) if path in overrides else path.stat().st_size for path in files)
    prefix = args.prefix.strip("/")
    destination = f"/{prefix}/" if prefix else "/ (site root)"
    print(f"{len(files)} files, {total / 1048576:.2f} MiB -> {destination}")
    if args.inline_script:
        print("script.js embedded in uploaded index.html (local files unchanged)")
    if args.dry_run:
        for path in files:
            print("  " + path.relative_to(HERE).as_posix())
        return 0

    key = api_key()
    try:
        with urllib.request.urlopen(urllib.request.Request(
                f"{API}/info", headers={"Authorization": f"Bearer {key}"}), timeout=60) as response:
            sitename = json.loads(response.read().decode("utf-8"))["info"]["sitename"]
    except urllib.error.HTTPError as error:
        sys.exit(f"Neocities rejected the API key: HTTP {error.code}")
    print(f"account: {sitename}")

    manifest = HERE / "witnesses" / "index.json"
    assets = [path for path in files if path != manifest]
    batches = [assets[index:index + args.batch] for index in range(0, len(assets), args.batch)]
    if manifest in files:
        batches.append([manifest])
    for index, batch in enumerate(batches):
        result = upload_batch(batch, prefix, key, overrides)
        status = result.get("result")
        label = " (manifest)" if batch == [manifest] else ""
        print(f"batch {index + 1}/{len(batches)}{label}: {len(batch)} files -> {status}")
        if status != "success":
            print(json.dumps(result)[:600])
            return 1
        time.sleep(1)
    print(f"published: https://{sitename}.neocities.org/{prefix + '/' if prefix else ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
