from fastapi import FastAPI,HTTPException
from dotenv import load_dotenv
load_dotenv()
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, Field
from ai import explain_code_changes
from graphs import build_supervisor_graph
from services import (
    get_repositories,
    get_branches,
    get_commits,
    get_commit_diff,
    prepare_commit_source_files,
)

ENV_FILE = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=ENV_FILE, override=True)

app = FastAPI(
    title="Code Review System API",
    description="APIs for reviewing GitLab repositories",
    version="1.0.0",
)

class BranchRequest(BaseModel):
    project_id: int = Field(gt=0)

class CommitRequest(BaseModel):
    project_id: int = Field(gt=0)
    branch: str = Field(min_length=1)

class ChangeExplanationRequest(BaseModel):
    project_id: int = Field(gt=0)
    commit_id: str = Field(min_length=1)

class ScanCommitsRequest(BaseModel):
    project_id: int = Field(gt=0)
    branch: str = Field(min_length=1)
    no_of_commits: int = Field(ge=1, le=5)

    what_needs_to_be_done: list[
        Literal[
            "security_scan",
            "bug_findings",
            "test_case_generation",
            "code_quality_check",
        ]
    ] = Field(min_length=1)

class ScanSingleCommitRequest(BaseModel):
    project_id: int = Field(gt=0)
    commit_id: str = Field(min_length=1)

    what_needs_to_be_done: list[
        Literal[
            "security_scan",
            "bug_findings",
            "test_case_generation",
            "code_quality_check",
        ]
    ] = Field(min_length=1)


@app.get("/")
async def root():
    return {
        "message": "Code Review System API is running"
    }

@app.get("/api/repositories")
async def list_repositories():
    try:
        repositories = await get_repositories()

        return {
            "total": len(repositories),
            "repositories": repositories,
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Failed to retrieve repositories from GitLab",
        ) from error

@app.post("/api/get/branches")
async def list_branches(request: BranchRequest):
    try:
        branches = await get_branches(request.project_id)

        return {
            "project_id": request.project_id,
            "total": len(branches),
            "branches": branches,
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Failed to retrieve branches from GitLab",
        ) from error

@app.post("/api/get/commits")
async def list_commits(request: CommitRequest):
    try:
        commits = await get_commits(
            request.project_id,
            request.branch,
        )

        return {
            "project_id": request.project_id,
            "branch": request.branch,
            "total": len(commits),
            "commits": commits,
        }

    except RuntimeError as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        ) from error

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Failed to retrieve commits from GitLab",
        ) from error

@app.post("/api/explain/changes")
async def explain_commit_changes(
    request: ChangeExplanationRequest,
):
    try:
        files = await get_commit_diff(
            request.project_id,
            request.commit_id,
        )

        if not files:
            return {
                "project_id": request.project_id,
                "commit_id": request.commit_id,
                "total_files": 0,
                "files": [],
                "explanation": "No file changes were returned for this commit.",
            }

        combined_diff = "\n\n".join(
            f"File: {item['new_path']}\n{item['diff']}"
            for item in files
        )

        print("Combined Difff: ")
        print(combined_diff)

        if not combined_diff.strip():
            raise HTTPException(
                status_code=422,
                detail="The commit contains no usable diff content.",
            )

        explanation = await explain_code_changes(
            commit_title="GitLab commit",
            commit_message="Explain the changes in this commit.",
            diff=combined_diff,
        )

        return {
            "project_id": request.project_id,
            "commit_id": request.commit_id,
            "total_files": len(files),
            "files": files,
            "explanation": explanation,
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Failed to retrieve or explain commit changes.",
        ) from error



@app.post("/api/scan/commits")
async def scan_commits(request: ScanCommitsRequest):
    try:
        # 1. Retrieve commits from the selected GitLab branch.
        commits = await get_commits(
            project_id=request.project_id,
            branch=request.branch,
        )

        # Keep only the number of commits requested by the user.
        selected_commits = commits[:request.no_of_commits]

        if not selected_commits:
            raise HTTPException(
                status_code=404,
                detail="No commits found for the selected branch.",
            )

        # 2. Convert API check names to Supervisor agent names.
        agent_mapping = {
            "bug_findings": "bug_detection",
            "security_scan": "security_review",
            "code_quality_check": "code_quality",
            "test_case_generation": "test_generation",
        }

        selected_agents = list(dict.fromkeys(
            agent_mapping[check]
            for check in request.what_needs_to_be_done
        ))

        # 3. Build the graph once and reuse it for each file.
        supervisor_graph = build_supervisor_graph()

        commit_results = []

        for commit in selected_commits:
            try:
                # 4. Fetch changed files and their source code.
                prepared = await prepare_commit_source_files(
                    project_id=request.project_id,
                    commit=commit,
                )

                file_results = []

                for file_info in prepared["files"]:
                    # 5. Prepare the shared state for one source file.
                    initial_state = {
                        "code": file_info["source_code"],
                        "language": file_info["language"],
                        "filename": file_info["path"],
                        "review_request": (
                            f"Review file {file_info['path']} "
                            f"from commit {commit['id']}."
                        ),
                        "selected_agents": selected_agents,
                        "errors": [],
                    }

                    try:
                        # 6. Run the selected agents through the Supervisor.
                        result = await supervisor_graph.ainvoke(
                            initial_state
                        )

                        final_report = result.get("final_report")
                        test_report = result.get("test_report")

                        file_results.append({
                            "file_path": file_info["path"],
                            "language": file_info["language"],
                            "report": (
                                final_report.model_dump(mode="json")
                                if final_report is not None
                                else None
                            ),
                            "test_report": (
                                test_report.model_dump(mode="json")
                                if test_report is not None
                                else None
                            ),
                            "test_execution_results": result.get("test_execution_results"),
                            "errors": result.get("errors", []),
                        })

                    except Exception as error:
                        file_results.append({
                            "file_path": file_info["path"],
                            "language": file_info["language"],
                            "report": None,
                            "test_report": None,
                            "test_execution_results": None,
                            "errors": [
                                f"Supervisor execution failed: {error}"
                            ],
                        })

                commit_results.append({
                    "commit_id": commit["id"],
                    "title": commit["title"],
                    "message": commit["message"],
                    "author": commit["author_name"],
                    "created_at": commit["created_at"],
                    "files_reviewed": file_results,
                    "skipped_files": prepared["skipped_files"],
                    "file_errors": prepared["errors"],
                })

            except Exception as error:
                # A failure on one commit should not prevent us from
                # attempting the remaining selected commits.
                commit_results.append({
                    "commit_id": commit["id"],
                    "title": commit["title"],
                    "error": f"Failed to process commit: {error}",
                })

        return {
            "project_id": request.project_id,
            "branch": request.branch,
            "requested_commit_count": request.no_of_commits,
            "processed_commit_count": len(commit_results),
            "selected_checks": request.what_needs_to_be_done,
            "commits": commit_results,
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Failed to scan GitLab commits.",
        ) from error


@app.post("/api/scan/commit")
async def scan_single_commit(request: ScanSingleCommitRequest):
    try:
        # 1. Prepare the source files changed by this commit.
        commit = {"id": request.commit_id}

        prepared = await prepare_commit_source_files(
            project_id=request.project_id,
            commit=commit,
        )

        # 2. Map API check names to Supervisor agent names.
        agent_mapping = {
            "bug_findings": "bug_detection",
            "security_scan": "security_review",
            "code_quality_check": "code_quality",
            "test_case_generation": "test_generation",
        }

        selected_agents = list(dict.fromkeys(
            agent_mapping[check]
            for check in request.what_needs_to_be_done
        ))

        # 3. If no supported source files changed, return the details.
        if not prepared["files"]:
            return {
                "project_id": request.project_id,
                "commit_id": request.commit_id,
                "selected_checks": request.what_needs_to_be_done,
                "files_reviewed": [],
                "skipped_files": prepared["skipped_files"],
                "file_errors": prepared["errors"],
                "message": "No supported source files were available for review.",
            }

        # 4. Build the Supervisor Graph.
        supervisor_graph = build_supervisor_graph()
        file_results = []

        # 5. Review each supported changed source file.
        for file_info in prepared["files"]:
            try:
                
                initial_state = {
                    "code": file_info["source_code"],
                    "language": file_info["language"],
                    "filename": file_info["path"],
                    "review_request": (
                        f"Review file {file_info['path']} "
                        f"from commit {commit['id']}."
                    ),
                    "selected_agents": selected_agents,
                    "errors": [],
                }

                result = await supervisor_graph.ainvoke(initial_state)

                final_report = result.get("final_report")
                test_report = result.get("test_report")

                file_results.append({
                    "file_path": file_info["path"],
                    "language": file_info["language"],
                    "diff": file_info["diff"],
                    "report": (
                        final_report.model_dump(mode="json")
                        if final_report is not None
                        else None
                    ),
                    "test_report": (
                        test_report.model_dump(mode="json")
                        if test_report is not None
                        else None
                    ),
                    "test_execution_results": result.get("test_execution_results"),
                    "errors": result.get("errors", []),
                })

            except Exception as error:
                # Preserve the failure without losing other file results.
                file_results.append({
                    "file_path": file_info["path"],
                    "language": file_info["language"],
                    "report": None,
                    "test_report": None,
                    "test_execution_results": None,
                    "errors": [str(error)],
                })

        # 6. Return the complete single-commit review response.
        return {
            "project_id": request.project_id,
            "commit_id": request.commit_id,
            "selected_checks": request.what_needs_to_be_done,
            "total_files": len(prepared["files"]),
            "files_reviewed": file_results,
            "skipped_files": prepared["skipped_files"],
            "file_errors": prepared["errors"],
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=502,
            detail="Failed to scan the GitLab commit.",
        ) from error