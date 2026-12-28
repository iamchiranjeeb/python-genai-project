import os
from pathlib import Path
from dotenv import load_dotenv
from langchain_nvidia_ai_endpoints import ChatNVIDIA
from models import CodeReviewReport

# Load the .env file from the project root
PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"
load_dotenv(ENV_FILE,override=True)

print("Expected .env:", ENV_FILE)
print("File exists:", ENV_FILE.exists())
print("Detected model:", repr(os.getenv("NVIDIA_MODEL")))

def get_llm() -> ChatNVIDIA:
    """Create and return the NVIDIA-hosted language model."""

    api_key = os.getenv("NVIDIA_API_KEY")
    nvidia_model = os.getenv("NVIDIA_MODEL")

    print(f'Model Got Detected. {nvidia_model}')

    if not api_key:
        raise ValueError(
            "NVIDIA_API_KEY is missing. Check the .env file."
        )

    return ChatNVIDIA(
        model=nvidia_model,
        api_key=api_key,
        max_tokens=32768,
        temperature=0.3,
        top_p=0.5,
        timeout=150,
    )


def get_strctured_llm():

    llm = get_llm()
    return llm.with_structured_output(CodeReviewReport)