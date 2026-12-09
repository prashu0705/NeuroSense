#!/usr/bin/env python3
"""List/download an explicitly selected public Zenodo file, verifying the source checksum."""
import argparse, hashlib, json
from pathlib import Path
from urllib.request import Request, urlopen

def get_json(url):
    req=Request(url,headers={"User-Agent":"NeuroSense-research/0.3"})
    with urlopen(req,timeout=60) as response:
        return json.load(response)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--record",required=True)
    parser.add_argument("--list",action="store_true")
    parser.add_argument("--filename")
    parser.add_argument("--output",default="data/raw")
    parser.add_argument("--allow-large",action="store_true",help="Required for files larger than 1 GiB")
    args=parser.parse_args()
    record=get_json(f"https://zenodo.org/api/records/{args.record}")
    metadata=record.get("metadata",{})
    files=record.get("files",[])
    if args.list or not args.filename:
        summary={"record_id":record.get("id"),"title":metadata.get("title"),
            "doi":metadata.get("doi"),"license":metadata.get("license"),
            "files":[{"key":f.get("key"),"size":f.get("size"),"checksum":f.get("checksum")}
                     for f in files]}
        print(json.dumps(summary,indent=2))
        if not args.filename: return
    item=next((f for f in files if f.get("key")==args.filename),None)
    if item is None: raise SystemExit(f"No file {args.filename!r} in record {args.record}")
    size=int(item.get("size",0))
    if size>1024**3 and not args.allow_large:
        raise SystemExit("File exceeds 1 GiB; review terms/storage and pass --allow-large")
    links=item.get("links",{})
    url=links.get("content") or links.get("download") or links.get("self")
    if not url: raise SystemExit("No direct download URL exposed for this file")
    dest_dir=Path(args.output); dest_dir.mkdir(parents=True,exist_ok=True)
    dest=dest_dir/item["key"]; temp=dest.with_suffix(dest.suffix+".part")
    algorithm,_,expected=(item.get("checksum") or "").partition(":")
    digest=hashlib.new(algorithm) if algorithm else None
    req=Request(url,headers={"User-Agent":"NeuroSense-research/0.3"})
    with urlopen(req,timeout=180) as response,temp.open("wb") as stream:
        while True:
            chunk=response.read(1024*1024)
            if not chunk: break
            stream.write(chunk)
            if digest: digest.update(chunk)
    if digest and digest.hexdigest().lower()!=expected.lower():
        temp.unlink(missing_ok=True)
        raise SystemExit("Checksum mismatch; incomplete download removed")
    temp.replace(dest)
    print(f"Downloaded and verified: {dest} ({dest.stat().st_size} bytes)")
if __name__=="__main__": main()
