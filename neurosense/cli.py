import argparse, json
from .schema import load_feature_table
from .training.pipeline import run_experiment

def main():
    parser = argparse.ArgumentParser(prog="neurosense")
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate"); validate.add_argument("--input", required=True)
    train = sub.add_parser("train")
    train.add_argument("--input", required=True); train.add_argument("--target", default="target")
    train.add_argument("--group", default="participant_id"); train.add_argument("--track", required=True)
    train.add_argument("--output", required=True); train.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    frame, features = load_feature_table(args.input)
    if args.command == "validate":
        print(json.dumps({"rows": len(frame), "participants": int(frame.participant_id.nunique()),
                          "features": features}, indent=2))
        return
    if "track" in frame:
        frame = frame[frame.track == args.track].copy()
    result = run_experiment(frame, features, args.target, args.group, args.output, args.seed)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
