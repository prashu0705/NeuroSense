#!/usr/bin/env python3
"""List/download files from a public Zenodo record; checks the repository checksum."""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import Request, urlopen

def get_json(url):
    req = Request(url, headers={"User-Agent": "NeuroSense-research/0.1"})
    with urlopen(req, timeout=60) as response:
        return json.load(response)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--record", default="10497826")
    p.add_argument("--list", action="store_true")
    p.add_argument("--filename")
    p.add_argument("--output", default="data/raw")
    p.add_argument("--allow-large", action="store_true",
                   help="Required for files larger than 1 GiB")
    a = p.parse_args()
    record = get_json(f"https://zenodo.org/api/records/{a.record}")
    files = record.get("files", [])
    if a.list or not a.filename:
        print(json.dumps([{"key": f.get("key"), "size": f.get("size"),
                           "checksum": f.get("checksum"), "links": f.get("links")}
                          for f in files], indent=2))
        if not a.filename:
            return
    selected = next((f for f in files if f.get("key") == a.filename), None)
    if selected is None:
        raise SystemExit(f"File {a.filename!r} not in record {a.record}")
    size = int(selected.get("size", 0))
    if size > 1024**3 and not a.allow_large:
        raise SystemExit("File exceeds 1 GiB. Review source terms/storage, then pass --allow-large.")
    url = selected.get("links", {}).get("self") or selected.get("links", {}).get("download")
    if not url:
        raise SystemExit("No direct download URL is exposed for this file.")
    dest_dir = Path(a.output); dest_dir.mkdir(parents=True, exist_ok=True)
    dest = dest_dir / selected["key"]
    digest_name, _, expected = (selected.get("checksum") or "").partition(":")
    digest = hashlib.new(digest_name) if digest_name else None
    tmp = dest.with_suffix(dest.suffix + ".part")
    req = Request(url, headers={"User-Agent": "NeuroSense-research/0.1"})
    with urlopen(req, timeout=120) as response, tmp.open("wb") as out:
        while True:
            chunk = response.read(1024 * 1024)
            if not chunk: break
            out.write(chunk)
            if digest: digest.update(chunk)
    if digest and digest.hexdigest().lower() != expected.lower():
        tmp.unlink(missing_ok=True)
        raise SystemExit("Checksum mismatch; partial download deleted.")
    tmp.replace(dest)
    print(f"Downloaded and verified: {dest} ({dest.stat().st_size} bytes)")

if __name__ == "__main__":
    main()
