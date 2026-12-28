import asyncio
from dotenv import load_dotenv
load_dotenv()

from services import get_repositories


async def main():
    try:
        repositories = await get_repositories()

        print(f"Total repositories: {len(repositories)}")

        for repository in repositories[:5]:
            print(
                f"ID: {repository['id']}, "
                f"Path: {repository['path']}, "
                f"URL: {repository['web_url']}"
            )

    except Exception as error:
        print(f"Test failed: {error}")


if __name__ == "__main__":
    asyncio.run(main())
