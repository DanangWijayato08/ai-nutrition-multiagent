"""Prompt loader with project-root-safe paths."""

from pathlib import Path
from typing import Dict

from services.path_utils import PROMPT_DIR


class PromptLoader:
    """Load prompt files from ``knowledge_base/prompts``."""

    def __init__(self, prompt_directory: str | Path | None = None) -> None:
        self.prompt_directory = Path(prompt_directory) if prompt_directory else PROMPT_DIR
        if not self.prompt_directory.exists():
            raise FileNotFoundError(f"Prompt directory not found: {self.prompt_directory}")

    def load(self, filename: str) -> str:
        file_path = self.prompt_directory / filename
        if not file_path.exists():
            raise FileNotFoundError(f"Prompt file not found: {file_path}")
        return file_path.read_text(encoding="utf-8").strip()

    def load_all(self) -> Dict[str, str]:
        return {path.name: self.load(path.name) for path in self.prompt_directory.glob("*.md")}

    def list_prompts(self) -> list[str]:
        return sorted(path.name for path in self.prompt_directory.glob("*.md"))
