import asyncio
from services import get_file_content


PROJECT_ID = 43791890             # Replace with your GitLab project ID
FILE_PATH = "imdb/admin.py"      # Replace with an existing source file
REF = "master"                   # Use a branch name or commit SHA


async def test_get_file_content():
    content = await get_file_content(
        project_id=PROJECT_ID,
        file_path=FILE_PATH,
        ref=REF,
    )

    assert isinstance(content, str), "File content should be a string."
    assert content.strip(), "The retrieved file should not be empty."

    print("\n===== RETRIEVED FILE CONTENT =====")
    print(content)
    print("\nFile content test passed!")


import asyncio

from services.gitlab_service import get_commits, get_commit_diff


PROJECT_ID = 43791890
BRANCH = "master"


async def test_get_commit_diff():
    # Retrieve commits from the selected branch.
    commits = await get_commits(
        project_id=PROJECT_ID,
        branch=BRANCH,
    )

    assert commits, "No commits were returned from GitLab."

    # GitLab returns the newest commits first by default.
    commit = commits[0]

    print("\n===== SELECTED COMMIT =====")
    print("Commit ID:", commit["id"])
    print("Title:", commit["title"])

    # Retrieve the changed files and diffs for this commit.
    files = await get_commit_diff(
        project_id=PROJECT_ID,
        commit_id=commit["id"],
    )

    assert isinstance(files, list), "Expected a list of changed files."

    print("\n===== COMMIT DIFF =====")
    print("Changed files:", len(files))

    for item in files:
        print("\nFile:", item["new_path"])
        print("Added file:", item["new_file"])
        print("Deleted file:", item["deleted_file"])
        print("Renamed file:", item["renamed_file"])
        print("Diff:")
        print(item["diff"])

    print("\nCommit diff test completed!")


if __name__ == "__main__":
    asyncio.run(test_get_commit_diff())


