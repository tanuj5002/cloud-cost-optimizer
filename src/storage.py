from pathlib import Path
import json
import os
from src.errors import ArtifactError
def write_json(path: Path, data):
    """Gets the data as input writes to json file, ensures atomic write"""
    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(data, ensure_ascii=False, allow_nan=True)
        _write_atomic(path, text)
    except (OSError, ) as e:
        raise ArtifactError("Could not write to the path", path=path, operation="write")

def _write_atomic(path: Path, text: str):
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open(mode='w', encoding="utf-8") as f:
        f.write(text)
        f.close()
    os.replace(temp, path)
    