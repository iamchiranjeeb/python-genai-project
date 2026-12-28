# import os
# from dotenv import load_dotenv
# from langchain_nvidia_ai_endpoints import ChatNVIDIA

# # Load variables from .env
# load_dotenv()

# # Initialize the NVIDIA LLM
# llm = ChatNVIDIA(
#     model=os.getenv("NVIDIA_MODEL"),
#     api_key=os.getenv("NVIDIA_API_KEY"),
# )

# response = llm.invoke("Explain Python exceptions in two sentences.")
# print(response.content)

# from backend.ai.model import get_llm

# llm = get_llm()

# response = llm.invoke(
#     "Explain Python ZeroDivisionError in two sentences."
# )

# print(response.content)


from backend import get_strctured_llm

llm = get_strctured_llm()

code = """
a = 10
b = 0
print(a / b)
"""

result = llm.invoke(
    f"""
    Review this Python code for bugs.
    Return a structured review report.

    Code:
    {code}
    """
)

print(result)
print(type(result))



if __name__ == "__main__":
    ...