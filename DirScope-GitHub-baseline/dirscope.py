import argparse
import json
import os
import stat
import sys
from collections import defaultdict
from pathlib import Path


def scan(root):
    pending = [root]
    groups = defaultdict(lambda: {"files": 0, "bytes": 0})
    warnings = []
    while pending:
        directory = pending.pop()
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    path = Path(entry.path)
                    try:
                        info = entry.stat(follow_symlinks=False)
                        if getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT:
                            continue  # Windows reparse point
                        if stat.S_ISDIR(info.st_mode):
                            pending.append(path)
                        elif stat.S_ISREG(info.st_mode):
                            group = groups[path.suffix.lower() or "(none)"]
                            group["files"] += 1
                            group["bytes"] += info.st_size
                    except OSError as exc:
                        warnings.append(str(exc))
        except OSError as exc:
            warnings.append(str(exc))
    return {
        "files": sum(group["files"] for group in groups.values()),
        "bytes": sum(group["bytes"] for group in groups.values()),
        "extensions": dict(sorted(groups.items(), key=lambda pair: (-pair[1]["bytes"], pair[0]))),
        "warnings": sorted(warnings),
    }


def main():
    parser = argparse.ArgumentParser(description="Summarize logical file sizes by extension.")
    parser.add_argument("directory", type=Path)
    parser.add_argument("--json", action="store_true", help="emit JSON to stdout")
    args = parser.parse_args()
    if not args.directory.is_dir():
        parser.error("directory must exist")
    result = scan(args.directory.resolve())
    if args.json:
        print(json.dumps(result, ensure_ascii=True, indent=2))
    else:
        print(f'{result["files"]} files, {result["bytes"]} bytes')
        for extension, group in result["extensions"].items():
            print(f'{extension:20} {group["files"]:8} files {group["bytes"]:12} bytes')
        for warning in result["warnings"]:
            print(warning, file=sys.stderr)
    return int(bool(result["warnings"]))


if __name__ == "__main__":
    raise SystemExit(main())
