from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from typing import ClassVar, Type
from app.database import engine


class DatabaseQueryInput(BaseModel):
    query: str = Field(description="SQL query to execute")


class DatabaseQueryTool(BaseTool):
    name: ClassVar[str] = "database_query"
    description: ClassVar[str] = "Execute SQL queries on the database"
    args_schema: ClassVar[Type[BaseModel]] = DatabaseQueryInput

    def _run(self, query: str) -> str:
        try:
            from sqlalchemy import text
            with engine.connect() as conn:
                result = conn.execute(text(query))
                if result.returns_rows:
                    rows = result.fetchall()
                    if rows:
                        columns = result.keys()
                        header = ", ".join(columns)
                        rows_str = "\n".join([", ".join(map(str, row)) for row in rows])
                        return f"{header}\n{rows_str}"
                    else:
                        return "No results found"
                else:
                    conn.commit()
                    return f"Query executed successfully. Rows affected: {result.rowcount}"
        except Exception as e:
            return f"Error: {str(e)}"
