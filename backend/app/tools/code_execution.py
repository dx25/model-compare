from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from typing import ClassVar, Type
import subprocess
import sys


class CodeExecutionInput(BaseModel):
    code: str = Field(description="Python code to execute")


class CodeExecutionTool(BaseTool):
    name: ClassVar[str] = "code_execution"
    description: ClassVar[str] = "Execute Python code and return the output"
    args_schema: ClassVar[Type[BaseModel]] = CodeExecutionInput

    def _run(self, code: str) -> str:
        try:
            result = subprocess.run(
                [sys.executable, "-c", code],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                return result.stdout
            else:
                return f"Error: {result.stderr}"
        except subprocess.TimeoutExpired:
            return "Error: Code execution timed out"
        except Exception as e:
            return f"Error: {str(e)}"
