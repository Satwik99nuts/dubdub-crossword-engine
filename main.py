import argparse

from src.pipeline import final, train

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Build news crosswords and replay three fixed readers"
    )
    parser.add_argument("command", choices=["train", "final"])
    args = parser.parse_args()
    try:
        raise SystemExit(train() if args.command == "train" else final())
    except (ValueError, FileNotFoundError) as exc:
        parser.error(str(exc))
