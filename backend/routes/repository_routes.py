from fastapi import APIRouter, HTTPException
from services import get_repositories


router = APIRouter(
    prefix="/api",
    tags=["Repositories"],
)


@router.get("/repositories")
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
