from .gitlab_service import get_commit_diff, get_file_content
from pathlib import PurePosixPath


SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
}


def detect_supported_language(file_path: str) -> str | None:
    """Return the language of a supported source file, or None."""

    extension = PurePosixPath(file_path).suffix.lower()

    return SUPPORTED_EXTENSIONS.get(extension)


async def prepare_commit_source_files(
    project_id: int,
    commit: dict,
) -> dict:
    """Prepare supported source files changed by a commit."""

    commit_id = commit.get("id")

    if not commit_id:
        raise ValueError("Commit must contain an ID.")

    changed_files = await get_commit_diff(
        project_id=project_id,
        commit_id=commit_id,
    )

    prepared_files = []
    skipped_files = []
    errors = []

    for changed_file in changed_files:
        file_path = (
            changed_file.get("new_path")
            or changed_file.get("old_path")
        )

        if not file_path:
            continue

        # Only process source files supported by our scanner.
        language = detect_supported_language(file_path)

        if language is None:
            skipped_files.append({
                "path": file_path,
                "reason": "Unsupported file type",
            })
            continue

        # A deleted file does not exist at the selected commit.
        if changed_file.get("deleted_file"):
            skipped_files.append({
                "path": file_path,
                "reason": "File was deleted in this commit",
            })
            continue

        try:
            source_code = await get_file_content(
                project_id=project_id,
                file_path=file_path,
                ref=commit_id,
            )

            prepared_files.append({
                "path": file_path,
                "language": language,
                "source_code": source_code,
                "diff": changed_file.get("diff", ""),
            })

        except Exception as error:
            errors.append({
                "path": file_path,
                "error": str(error),
            })

    return {
        "commit_id": commit_id,
        "commit_title": commit.get("title", ""),
        "files": prepared_files,
        "skipped_files": skipped_files,
        "errors": errors,
    }
