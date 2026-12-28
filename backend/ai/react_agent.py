from .model import get_llm
from .code_review_tools import detect_code_bugs,scan_code_security,generate_code_tests,check_code_quality


def get_react_agent_model():
    """Return the LLM configured with our available tools."""

    llm = get_llm()

    tools = [detect_code_bugs,scan_code_security,generate_code_tests,check_code_quality]

    llm_with_tools = llm.bind_tools(tools)

    return llm_with_tools