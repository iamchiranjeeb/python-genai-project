import json
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile


def analyze_security(source_code: str) -> dict:
    """
    Scan Python source code using Bandit and return security findings.
    """

    with NamedTemporaryFile(
        mode="w",
        suffix=".py",
        encoding="utf-8",
        delete=False,
    ) as temp_file:
        temp_file.write(source_code)
        temp_path = Path(temp_file.name)

    try:
        
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "bandit",
                "-f",
                "json",
                "-t",
                "B307",
                str(temp_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=False,
        )


        if result.returncode not in (0, 1):
            raise RuntimeError(
                f"Bandit failed: {result.stderr.strip()}"
            )

        report = json.loads(result.stdout)

        return {
            "findings": report.get("results", []),
            "metrics": report.get("metrics", {}),
        }

    finally:
        temp_path.unlink(missing_ok=True)
