#!/usr/bin/env python3
"""Download a user-selected Synapse entity only with the researcher's own credentials."""
import argparse
import os
from pathlib import Path

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--synapse-id", required=True,
        help="Entity/file ID selected from the official Synapse project after reviewing its terms")
    parser.add_argument("--output", default="data/raw/mpower")
    args = parser.parse_args()
    token = os.environ.get("SYNAPSE_AUTH_TOKEN")
    if not token:
        raise SystemExit("Set SYNAPSE_AUTH_TOKEN after your own qualified Synapse researcher access.")
    try:
        import synapseclient
    except ImportError:
        raise SystemExit("Install optional dependency: pip install synapseclient")
    destination = Path(args.output); destination.mkdir(parents=True, exist_ok=True)
    syn = synapseclient.Synapse()
    syn.login(authToken=token)
    entity = syn.get(args.synapse_id, downloadLocation=str(destination))
    print(f"Downloaded selected Synapse entity to: {entity.path}")
    print("Keep the downloaded data outside Git and follow the dataset's access and use terms.")

if __name__ == "__main__":
    main()
