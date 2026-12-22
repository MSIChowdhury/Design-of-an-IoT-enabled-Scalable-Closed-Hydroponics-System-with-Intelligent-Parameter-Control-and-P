"""Fetch the pinned Mycodo source into an ignored cache and verify its hashes."""
from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
REVISION = "f243e649c0a846fe83fe94907c7f2c23bdc2c473"
CACHE = ROOT / "data/third_party/mycodo_v8.20.3"
SOURCES = {
    "LICENSE.txt": "d62f065830aa3739cc031156b9690805c7b2e811b4a178c8b4acd8725d561c94",
    "mycodo/functions/regulate_ph_ec.py": "e639456aa6a94f990ca997dce7872d27d227ef73e65a7e869deab2b2e69edc19",
    "mycodo/functions/verification.py": "d0334fc47d53da7e1d634681d3991aa962def52143daa7433d5e812537fe541c",
    "mycodo/utils/influx.py": "284c45027306ba006b542ebfa623cfae74db267869e0ab7568bbb1e213ab7970",
    "mycodo/databases/models/input.py": "6a47f4e023e11ce5068bedba3b0323eb6edb0c948b8c0828c6b5932bfdd43064",
    "mycodo/mycodo_flask/utils/utils_input.py": "0374d42af11ce9d90818f946f03899a5ea2cdc0be0e8b88fe11dec244e991542",
    "mycodo/inputs/atlas_ph.py": "e5fca76ff2713c8b2ff7492daf621b46dd5bead94b6992a105e7573822a5bd40",
    "mycodo/abstract_base_controller.py": "0898ea10a681de6d1c84d89b482a83349a983062574646c89b7170d144e1cfef",
    "mycodo/functions/base_function.py": "194b905de412d81416ee1eff03c89f53b337553549c48dc1c195463d8fdfb1db",
    "mycodo/controllers/controller_function.py": "36a452f6687aa8ffe7aacfeb8280d4bc724e54052b3288d8166a9b853a97cfb7",
}


def verify_sources(cache=CACHE):
    for name, expected in SOURCES.items():
        path = cache / name
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f"Pinned source hash mismatch: {name}")
    return dict(SOURCES)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--manifest", type=Path,
                        default=ROOT / "results/mycodo_study/source_manifest.json")
    args = parser.parse_args()
    if args.manifest.exists():
        raise FileExistsError(args.manifest)
    base = f"https://raw.githubusercontent.com/kizniche/Mycodo/{REVISION}/"
    for name, expected in SOURCES.items():
        path = args.cache / name
        if path.exists():
            data = path.read_bytes()
        else:
            with urlopen(base + name, timeout=30) as response:
                data = response.read()
        if hashlib.sha256(data).hexdigest() != expected:
            raise ValueError(f"Pinned source hash mismatch: {name}")
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
    verified = verify_sources(args.cache)
    result = dict(verified_utc=datetime.now(timezone.utc).isoformat(),
                  repository="https://github.com/kizniche/Mycodo", tag="v8.20.3",
                  revision=REVISION, source_base=base, sha256=verified,
                  license="GPL-3.0-or-later; original LICENSE.txt retained in cache",
                  cache=str(args.cache), execution="source retrieval/check only")
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    with args.manifest.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    print(json.dumps(dict(verified_files=len(verified), manifest=str(args.manifest))))


if __name__ == "__main__":
    main()
