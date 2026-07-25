from __future__ import annotations

import json
import shutil

from cloudmentor.config import CloudMentorConfig


def main() -> None:
    config = CloudMentorConfig.from_env()
    config.ensure_directories()
    total_records = 0
    copied_files = 0
    for source in sorted(config.sample_dir.glob("*.json")):
        target = config.raw_dir / source.name
        shutil.copy2(source, target)
        records = json.loads(target.read_text(encoding="utf-8"))
        total_records += len(records)
        copied_files += 1
    if copied_files == 0:
        raise SystemExit(f"No sample JSON sources found in {config.sample_dir}")
    print(f"Seeded {total_records} sample AWS knowledge records from {copied_files} files to {config.raw_dir}")


if __name__ == "__main__":
    main()
