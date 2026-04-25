import uuid
import time
import asyncio
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.models.provider import Provider
from app.models.eval_set import EvalCase
from app.models.history import CompareResult
from app.services.provider_manager import ProviderManager


class CompareResultResponse(BaseModel):
    case_id: str
    provider_id: str
    model: str
    response: str
    latency_ms: int
    token_usage: dict


class CompareEngine:
    def __init__(self, db: Session):
        self.db = db
        self.provider_manager = ProviderManager(db)

    def _extract_content(self, content) -> str:
        if isinstance(content, str):
            return content
        if isinstance(content, list):
            texts = []
            for block in content:
                if isinstance(block, dict):
                    if block.get("type") == "text":
                        texts.append(block.get("text", ""))
                elif hasattr(block, "text"):
                    texts.append(block.text)
            return "\n".join(texts)
        return str(content)

    async def _call_model(
        self,
        provider_id: str,
        model: str,
        prompt: str
    ) -> CompareResultResponse:
        llm = self.provider_manager.get_llm(provider_id, model)

        start_time = time.time()
        response = await llm.ainvoke(prompt)
        latency_ms = int((time.time() - start_time) * 1000)

        return CompareResultResponse(
            case_id="",
            provider_id=provider_id,
            model=model,
            response=self._extract_content(response.content),
            latency_ms=latency_ms,
            token_usage={
                "input_tokens": response.usage_metadata.get("input_tokens", 0),
                "output_tokens": response.usage_metadata.get("output_tokens", 0)
            }
        )

    async def run_compare(
        self,
        case: EvalCase,
        providers: list[tuple[str, str]]
    ) -> list[CompareResultResponse]:
        tasks = [
            self._call_model(provider_id, model, case.prompt)
            for provider_id, model in providers
        ]
        results = await asyncio.gather(*tasks)

        for result in results:
            result.case_id = case.id
            db_result = CompareResult(
                id=str(uuid.uuid4()),
                case_id=case.id,
                provider_id=result.provider_id,
                model=result.model,
                response=result.response,
                latency_ms=result.latency_ms,
                token_usage=result.token_usage
            )
            self.db.add(db_result)
        self.db.commit()

        return results

    async def run_batch_compare(
        self,
        cases: list[EvalCase],
        providers: list[tuple[str, str]]
    ) -> dict[str, list[CompareResultResponse]]:
        results = {}
        for case in cases:
            case_results = await self.run_compare(case, providers)
            results[case.id] = case_results
        return results

    def get_results(self, case_id: str) -> list[CompareResult]:
        return self.db.query(CompareResult).filter(
            CompareResult.case_id == case_id
        ).all()
