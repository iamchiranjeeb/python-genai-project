
import asyncio
from dotenv import load_dotenv

load_dotenv()

from ai.change_explanation_agent import explain_code_changes


async def main():
    sample_diff = """
    diff --git a/app.py b/app.py
    --- a/app.py
    +++ b/app.py
    @@ -1,2 +1,5 @@
    +def divide(a, b):
    +    if b == 0:
    +        return None
    +    return a / b
    +
    -print("Hello World")
    +print(divide(10, 2))
    """

    try:
        explanation = await explain_code_changes(
            commit_title="Add division function",
            commit_message="Add division logic with zero check",
            diff=sample_diff,
        )

        print("\n--- Code Change Explanation ---\n")
        print(explanation)

    except Exception as error:
        print(f"Agent test failed: {error}")


if __name__ == "__main__":
    asyncio.run(main())
