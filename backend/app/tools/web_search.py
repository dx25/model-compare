from langchain.tools import BaseTool
from pydantic import BaseModel, Field
from typing import ClassVar, Type
from app.config import get_settings


class WebSearchInput(BaseModel):
    query: str = Field(description="Search query")


class WebSearchTool(BaseTool):
    name: ClassVar[str] = "web_search"
    description: ClassVar[str] = "Search the web for information"
    args_schema: ClassVar[Type[BaseModel]] = WebSearchInput

    def _run(self, query: str) -> str:
        try:
            from tavily import TavilyClient
            settings = get_settings()
            if not settings.tavily_api_key:
                return "Error: TAVILY_API_KEY not configured"

            client = TavilyClient(api_key=settings.tavily_api_key)
            response = client.search(query, max_results=3)

            results = []
            for item in response.get("results", []):
                results.append(f"- {item['title']}: {item['url']}")
            return "\n".join(results) if results else "No results found"
        except ImportError:
            return "Error: tavily-python not installed"
        except Exception as e:
            return f"Error: {str(e)}"
