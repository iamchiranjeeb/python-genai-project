import os
from urllib.parse import quote
import httpx
import base64
from dotenv import load_dotenv
load_dotenv()

GITLAB_URL = os.getenv(
    "GITLAB_URL",
    "https://gitlab.com",
).rstrip("/")

GITLAB_API_URL = f"{GITLAB_URL}/api/v4"


def get_gitlab_config():
    token = os.getenv("GITLAB_ACCESS_TOKEN")

    if not token:
        raise RuntimeError("GITLAB_ACCESS_TOKEN is not configured")

    group_ids = [
        item.strip()
        for item in os.getenv("GITLAB_GROUP_IDS", "").split(",")
        if item.strip()
    ]

    return token, group_ids


async def fetch_all_pages(client, url, params=None):
    results = []
    page = 1

    while True:
        request_params = {
            **(params or {}),
            "per_page": 100,
            "page": page,
        }

        response = await client.get(
            url,
            params=request_params,
        )
        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            raise RuntimeError(
                "Unexpected response from GitLab API"
            )

        results.extend(data)

        if len(data) < 100:
            break

        page += 1

    return results


async def get_repositories():
    token, group_ids = get_gitlab_config()

    headers = {"PRIVATE-TOKEN": token}

    print(f"Headers : {headers}")

    async with httpx.AsyncClient(
        headers=headers,
        timeout=20.0,
    ) as client:

        user_projects = await fetch_all_pages(
            client,
            f"{GITLAB_API_URL}/projects",
            params={
                "membership": "true",
                "simple": "true",
            },
        )

        projects_by_id = {
            project["id"]: project
            for project in user_projects
        }

        for group_id in group_ids:
            encoded_group_id = quote(group_id, safe="")

            group_projects = await fetch_all_pages(
                client,
                f"{GITLAB_API_URL}/groups/"
                f"{encoded_group_id}/projects",
                params={
                    "include_subgroups": "true",
                },
            )

            for project in group_projects:
                projects_by_id[project["id"]] = project

    repositories = []

    for project in projects_by_id.values():
        namespace = project.get("namespace") or {}

        repositories.append({
            "id": project["id"],
            "name": project["name"],
            "path": project["path_with_namespace"],
            "namespace": namespace.get("full_path"),
            "default_branch": project.get("default_branch"),
            "web_url": project["web_url"],
        })

    return sorted(
        repositories,
        key=lambda item: item["path"].lower(),
    )


async def get_branches(project_id: int):
    """Fetch all branches for a GitLab project."""

    token, _ = get_gitlab_config()

    headers = {"PRIVATE-TOKEN": token}
    url = f"{GITLAB_API_URL}/projects/{project_id}/repository/branches"

    async with httpx.AsyncClient(
        headers=headers,
        timeout=20.0,
    ) as client:

        branches = await fetch_all_pages(
            client,
            url,
        )

    return [
        {
            "name": branch["name"],
            "default": branch.get("default", False),
        }
        for branch in branches
    ]


async def get_commits(project_id: int, branch: str):
    """Fetch commits from a specific GitLab project branch."""

    token, _ = get_gitlab_config()

    headers = {"PRIVATE-TOKEN": token}
    url = (
        f"{GITLAB_API_URL}/projects/{project_id}"
        "/repository/commits"
    )

    async with httpx.AsyncClient(
        headers=headers,
        timeout=20.0,
    ) as client:

        commits = await fetch_all_pages(
            client,
            url,
            params={"ref_name": branch},
        )

    return [
        {
            "id": commit["id"],
            "short_id": commit["short_id"],
            "title": commit["title"],
            "message": commit["message"],
            "author_name": commit["author_name"],
            "author_email": commit["author_email"],
            "created_at": commit["created_at"],
            "web_url": commit["web_url"],
        }
        for commit in commits
    ]


async def get_commit_diff(project_id: int, commit_id: str):
    """Fetch changed files and diffs for a GitLab commit."""

    token, _ = get_gitlab_config()

    headers = {"PRIVATE-TOKEN": token}
    url = (
        f"{GITLAB_API_URL}/projects/{project_id}"
        f"/repository/commits/{quote(commit_id, safe='')}/diff"
    )

    async with httpx.AsyncClient(
        headers=headers,
        timeout=20.0,
    ) as client:
        response = await client.get(url)
        response.raise_for_status()

        diffs = response.json()

    return [
        {
            "old_path": item.get("old_path"),
            "new_path": item.get("new_path"),
            "new_file": item.get("new_file", False),
            "deleted_file": item.get("deleted_file", False),
            "renamed_file": item.get("renamed_file", False),
            "diff": item.get("diff", ""),
        }
        for item in diffs
    ]


async def get_file_content(
    project_id: int,
    file_path: str,
    ref: str,
) -> str:
    """Fetch a file's contents at a specific GitLab commit."""

    token, _ = get_gitlab_config()

    headers = {"PRIVATE-TOKEN": token}

    encoded_file_path = quote(file_path, safe="")

    url = (
        f"{GITLAB_API_URL}/projects/{project_id}"
        f"/repository/files/{encoded_file_path}"
    )

    async with httpx.AsyncClient(
        headers=headers,
        timeout=20.0,
    ) as client:
        response = await client.get(
            url,
            params={"ref": ref},
        )
        response.raise_for_status()

        file_data = response.json()

    encoded_content = file_data.get("content")

    if not encoded_content:
        raise RuntimeError(
            f"GitLab returned no content for file: {file_path}"
        )

    content = base64.b64decode(encoded_content)

    return content.decode("utf-8")