from pathlib import Path
import json
import os
from src.errors import ArtifactError
def write_json(path, data):
    """Gets the data as input writes to json file, ensures atomic write"""
    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        text = json.dumps(data, ensure_ascii=False, allow_nan=True)
        _write_atomic(path, text)
    except (OSError, TypeError, ValueError) as e:
        raise ArtifactError("Could not write to the path", path=path, operation="write") from e

def _write_atomic(path: Path, text: str):
    temp = path.with_suffix(path.suffix + ".tmp")
    with temp.open(mode='w', encoding="utf-8") as f:
        f.write(text)
        f.close()
    os.replace(temp, path)

def read_json(path):
    """Read json file"""
    path = Path(path)
    try:
        with path.open(mode="r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError as e:
        raise ArtifactError("File not found", path=path, operation="read") from e
    except json.JSONDecodeError as e:
        raise ArtifactError("File corrupted", path=path, operation="read") from e
    except OSError as e:
        raise ArtifactError("Error in opening file", path=path, operation="read") from e

def write_text(path, data):
    path = Path(path)
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        _write_atomic(path, data)
    except (OSError, TypeError, ValueError) as e:
        raise ArtifactError("Could not write to the path", path=path, operation="write") from e

def read_text(path):
    path = Path(path)
    try:
        with path.open(mode="r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError as e:
        raise ArtifactError("File not found", path=path, operation="read") from e
    except json.JSONDecodeError as e:
        raise ArtifactError("File corrupted", path=path, operation="read") from e
    except OSError as e:
        raise ArtifactError("Error in opening file", path=path, operation="read") from e