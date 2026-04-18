from __future__ import annotations

import re
import subprocess
from pathlib import Path


class RepoCloneError(RuntimeError):
    pass


class RepoLoader:
    GITHUB_RE = re.compile(r"^https://github\.com/[^/]+/[^/]+/?$")

    def __init__(self) -> None:
        self.subprocess = subprocess

    def validate_github_url(self, repo_url: str) -> str:
        if not self.GITHUB_RE.match(repo_url):
            raise ValueError("Only GitHub repository URLs are supported.")
        return repo_url.rstrip("/")

    def clone_repo(self, repo_url: str, destination: Path) -> Path:
        try:
            self.subprocess.run(
                ["git", "clone", "--depth", "1", repo_url, str(destination)],
                check=True,
                capture_output=True,
                text=True,
            )
        except self.subprocess.CalledProcessError as exc:
            raise RepoCloneError(exc.stderr or "Failed to clone repository.") from exc
        return destination
