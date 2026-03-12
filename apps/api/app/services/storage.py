from dataclasses import dataclass
from pathlib import Path
from uuid import uuid4

from app.config import get_settings


@dataclass(slots=True)
class StoredFile:
    file_name: str
    relative_path: str
    absolute_path: Path


class LocalStorageService:
    def __init__(self, root: Path | None = None) -> None:
        self.root = root or get_settings().storage_root
        self.root.mkdir(parents=True, exist_ok=True)

    def _resolve(self, relative_path: str) -> Path:
        absolute_path = (self.root / relative_path).resolve()
        if self.root not in absolute_path.parents and absolute_path != self.root:
            raise ValueError("Invalid storage path.")
        return absolute_path

    def save_bytes(self, *, namespace: str, original_name: str, payload: bytes) -> StoredFile:
        safe_name = f"{uuid4().hex}-{Path(original_name).name.replace(' ', '-')}"
        relative_path = f"{namespace}/{safe_name}"
        absolute_path = self._resolve(relative_path)
        absolute_path.parent.mkdir(parents=True, exist_ok=True)
        absolute_path.write_bytes(payload)
        return StoredFile(file_name=Path(original_name).name, relative_path=relative_path, absolute_path=absolute_path)

    def read_path(self, relative_path: str) -> Path:
        path = self._resolve(relative_path)
        if not path.exists():
            raise FileNotFoundError(relative_path)
        return path

    def delete(self, relative_path: str | None) -> None:
        if not relative_path:
            return
        path = self._resolve(relative_path)
        if path.exists():
            path.unlink()
