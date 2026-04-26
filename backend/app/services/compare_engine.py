import uuid
import json
import time
import asyncio
from typing import AsyncGenerator
from pydantic import BaseModel
from sqlalchemy.orm import Session
from app.models.provider import Provider
from app.models.eval_set import EvalCase
from app.models.history import CompareResult
from app.models.compare_session import CompareSession
from langchain_core.messages import HumanMessage, AIMessage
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

    def _build_messages(self, history: list[dict], new_prompt: str) -> list:
        """将历史消息 + 新 prompt 构建为 LangChain 消息列表"""
        messages = []
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))
        messages.append(HumanMessage(content=new_prompt))
        return messages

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

    async def _stream_single_provider(
        self,
        provider_id: str,
        model: str,
        messages: list,
        provider_key: str
    ) -> AsyncGenerator[str, None]:
        """流式调用单个 provider，yield SSE 事件字符串"""
        try:
            llm = self.provider_manager.get_llm(provider_id, model)
            start_time = time.time()
            full_response = ""
            input_tokens = 0
            output_tokens = 0

            yield f"event: start\ndata: {json.dumps({'provider_key': provider_key, 'provider_id': provider_id, 'model': model})}\n\n"

            async for chunk in llm.astream(messages):
                token = self._extract_content(chunk.content) if hasattr(chunk, 'content') else ""
                if token:
                    full_response += token
                    yield f"event: token\ndata: {json.dumps({'provider_key': provider_key, 'token': token})}\n\n"

                if hasattr(chunk, 'usage_metadata') and chunk.usage_metadata:
                    input_tokens = chunk.usage_metadata.get('input_tokens', input_tokens)
                    output_tokens = chunk.usage_metadata.get('output_tokens', output_tokens)

            latency_ms = int((time.time() - start_time) * 1000)

            yield f"event: done\ndata: {json.dumps({'provider_key': provider_key, 'provider_id': provider_id, 'model': model, 'latency_ms': latency_ms, 'token_usage': {'input_tokens': input_tokens, 'output_tokens': output_tokens}, 'full_response': full_response})}\n\n"

        except Exception as e:
            yield f"event: error\ndata: {json.dumps({'provider_key': provider_key, 'error': str(e)})}\n\n"

    async def run_compare_stream(
        self,
        prompt: str | None,
        providers: list[tuple[str, str]],
        case_id: str | None = None,
        session_id: str | None = None
    ) -> AsyncGenerator[str, None]:
        """并发运行所有 provider 的流式对比，支持多轮对话"""
        queue = asyncio.Queue()
        collected_results = []
        collected_messages = []

        # 加载或创建会话
        session = None
        history = []
        if session_id:
            session = self.db.query(CompareSession).filter(CompareSession.id == session_id).first()
            if not session:
                yield f"event: error\ndata: {json.dumps({'provider_key': 'all', 'error': 'Session not found'})}\n\n"
                return
            history = session.messages or []
            if not prompt:
                yield f"event: error\ndata: {json.dumps({'provider_key': 'all', 'error': 'Prompt is required for follow-up'})}\n\n"
                return
        elif not prompt:
            yield f"event: error\ndata: {json.dumps({'provider_key': 'all', 'error': 'Either prompt or session_id must be provided'})}\n\n"
            return

        # 构建 LangChain 消息列表
        messages = self._build_messages(history, prompt)

        async def run_provider(idx, provider_id, model):
            provider_key = f"{provider_id}:{model}"
            async for event in self._stream_single_provider(
                provider_id, model, messages, provider_key
            ):
                await queue.put(event)
            await queue.put(None)  # sentinel: this provider is done

        tasks = [
            asyncio.create_task(run_provider(i, pid, model))
            for i, (pid, model) in enumerate(providers)
        ]

        done_count = 0
        total = len(providers)

        while done_count < total:
            event = await queue.get()
            if event is None:
                done_count += 1
            else:
                # 收集 done 事件中的结果
                if event.startswith("event: done"):
                    try:
                        data = json.loads(event.split("data: ", 1)[1])
                        collected_results.append({
                            "provider_id": data["provider_id"],
                            "model": data["model"],
                            "response": data["full_response"],
                            "latency_ms": data["latency_ms"],
                            "token_usage": data["token_usage"],
                        })
                        collected_messages.append({
                            "role": "assistant",
                            "provider_key": f"{data['provider_id']}:{data['model']}",
                            "provider_id": data["provider_id"],
                            "model": data["model"],
                            "content": data["full_response"],
                            "latency_ms": data["latency_ms"],
                            "token_usage": data["token_usage"],
                        })
                    except (json.JSONDecodeError, KeyError):
                        pass
                yield event

        await asyncio.gather(*tasks)

        # 构建本轮 user 消息
        user_message = {
            "role": "user",
            "content": prompt,
        }

        # 保存或更新会话
        if session:
            # 追加到已有会话
            session.messages = (session.messages or []) + [user_message] + collected_messages
            session.results = collected_results
            self.db.commit()
            session_id_out = session.id
        else:
            # 创建新会话
            session_id_out = str(uuid.uuid4())
            new_session = CompareSession(
                id=session_id_out,
                title=prompt[:50] if prompt else "New Session",
                prompt=prompt,
                providers=[[pid, model] for pid, model in providers],
                results=collected_results,
                messages=[user_message] + collected_messages,
            )
            self.db.add(new_session)
            self.db.commit()

        yield f"event: complete\ndata: {json.dumps({'status': 'all_done', 'session_id': session_id_out})}\n\n"
