from pathlib import Path

import pytest

from app.services.repo_loader import RepoCloneError, RepoLoader


def test_validate_github_url_accepts_https_repo() -> None:
    loader = RepoLoader()

    assert (
        loader.validate_github_url("https://github.com/octocat/Hello-World")
        == "https://github.com/octocat/Hello-World"
    )


@pytest.mark.parametrize(
    "url",
    [
        "https://gitlab.com/octocat/Hello-World",
        "not-a-url",
        "https://github.com/octocat",
    ],
)
def test_validate_github_url_rejects_unsupported_urls(url: str) -> None:
    loader = RepoLoader()

    with pytest.raises(ValueError):
        loader.validate_github_url(url)


def test_clone_repo_raises_repo_clone_error_when_git_fails(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    loader = RepoLoader()

    def fake_run(*args, **kwargs):  # type: ignore[no-untyped-def]
        raise loader.subprocess.CalledProcessError(1, args[0], stderr="fatal: bad url")

    monkeypatch.setattr(loader.subprocess, "run", fake_run)

    with pytest.raises(RepoCloneError):
        loader.clone_repo("https://github.com/octocat/Hello-World", tmp_path / "repo")
