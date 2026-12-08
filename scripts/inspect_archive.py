#!/usr/bin/env python3
"""Safely inspect ZIP members and tabular headers without extracting participant data."""
import argparse
import csv
import zipfile

def main():
    p = argparse.ArgumentParser()
    p.add_argument("archive")
    p.add_argument("--max-files", type=int, default=200)
    a = p.parse_args()
    with zipfile.ZipFile(a.archive) as z:
        members = z.infolist()
        print(f"Members: {len(members)}")
        for info in members[:a.max_files]:
            print(f"{info.file_size:>12} bytes  {info.filename}")
        candidates = [i for i in members if i.filename.lower().endswith(".csv") and not i.is_dir()]
        for info in candidates[:20]:
            # Read only a small prefix; never extract the dataset.
            with z.open(info) as stream:
                sample = stream.read(65536).decode("utf-8-sig", errors="replace").splitlines()
            if sample:
                print(f"\nCSV: {info.filename}\nHeader: {sample[0][:1000]}")
if __name__ == "__main__":
    main()
