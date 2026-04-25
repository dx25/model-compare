from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from typing import ClassVar, Literal, Type
import os


class FileOperationInput(BaseModel):
    action: Literal["read", "write", "list"] = Field(description="Action to perform")
    path: str = Field(description="File path")
    content: str = Field(default="", description="Content to write (for write action)")


class FileOperationTool(BaseTool):
    name: ClassVar[str] = "file_operation"
    description: ClassVar[str] = "Read, write, or list files"
    args_schema: ClassVar[Type[BaseModel]] = FileOperationInput

    def _run(self, action: str, path: str, content: str = "") -> str:
        try:
            if action == "read":
                with open(path, "r") as f:
                    return f.read()
            elif action == "write":
                with open(path, "w") as f:
                    f.write(content)
                return f"Successfully wrote to {path}"
            elif action == "list":
                if os.path.isdir(path):
                    files = os.listdir(path)
                    return "\n".join(files)
                else:
                    return f"Error: {path} is not a directory"
            else:
                return f"Error: Unknown action {action}"
        except Exception as e:
            return f"Error: {str(e)}"
