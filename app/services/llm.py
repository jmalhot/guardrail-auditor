"""LLM service — AWS Bedrock via LangChain ChatBedrockConverse with RAG fallback."""

import asyncio
import logging
from typing import Any

from langchain_aws import ChatBedrockConverse
from langchain_core.messages import HumanMessage, SystemMessage

from app.config import get_settings
from app.services.rag import RagChunk

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self) -> None:
        self.settings = get_settings()

    @property
    def is_configured(self) -> bool:
        return self.settings.llm_enabled and bool(self.settings.bedrock_model_id)

    def _build_bedrock_kwargs(self) -> dict[str, Any]:
        kwargs: dict[str, Any] = {
            "model": self.settings.bedrock_model_id,
            "region_name": self.settings.aws_default_region,
            "temperature": self.settings.llm_temperature,
            "max_tokens": self.settings.llm_max_tokens,
        }
        if self.settings.aws_access_key_id and self.settings.aws_secret_access_key:
            kwargs["aws_access_key_id"] = self.settings.aws_access_key_id
            kwargs["aws_secret_access_key"] = self.settings.aws_secret_access_key
        if self.settings.aws_session_token:
            kwargs["aws_session_token"] = self.settings.aws_session_token
        if self.settings.aws_profile:
            kwargs["credentials_profile_name"] = self.settings.aws_profile
        return kwargs

    def _get_bedrock_client(self) -> ChatBedrockConverse:
        return ChatBedrockConverse(**self._build_bedrock_kwargs())

    async def explain_finding(
        self,
        *,
        rule_id: str,
        title: str,
        description: str,
        severity: str,
        remediation: str,
        rag_chunks: list[RagChunk],
    ) -> dict:
        context = self._format_context(rag_chunks, remediation)

        if self.is_configured:
            try:
                narrative = await self._call_bedrock(
                    system_prompt=(
                        "You are a cloud security expert. Explain the finding clearly for a "
                        "platform engineer. Ground your answer in the provided baseline context. "
                        "Include concrete remediation steps. Be concise (3-5 sentences)."
                    ),
                    user_prompt=(
                        f"Finding: {rule_id} — {title}\n"
                        f"Severity: {severity}\n"
                        f"Description: {description}\n\n"
                        f"Baseline context:\n{context}"
                    ),
                )
                return {
                    "source": "aws-bedrock",
                    "model": self.settings.bedrock_model_id,
                    "explanation": narrative,
                    "rag_chunks_used": len(rag_chunks),
                }
            except Exception as exc:
                logger.warning("Bedrock call failed, using RAG fallback: %s", exc)

        return {
            "source": "rag-fallback",
            "model": None,
            "explanation": self._fallback_explanation(title, severity, remediation, rag_chunks),
            "rag_chunks_used": len(rag_chunks),
        }

    async def summarize_scan(self, scan_name: str, risk_score: float, findings: list[dict]) -> dict:
        finding_summary = "\n".join(
            f"- [{f['severity']}] {f['rule_id']}: {f['title']}" for f in findings[:10]
        )
        context = f"Scan: {scan_name}\nRisk score: {risk_score}\nFindings:\n{finding_summary}"

        if self.is_configured:
            try:
                summary = await self._call_bedrock(
                    system_prompt=(
                        "You are an SRE security analyst. Summarize the scan results "
                        "and prioritize remediation actions for the platform team."
                    ),
                    user_prompt=context,
                )
                return {
                    "source": "aws-bedrock",
                    "model": self.settings.bedrock_model_id,
                    "summary": summary,
                }
            except Exception as exc:
                logger.warning("Bedrock scan summary failed: %s", exc)

        critical = sum(1 for f in findings if f.get("severity") == "critical")
        return {
            "source": "rag-fallback",
            "model": None,
            "summary": (
                f"Scan '{scan_name}' scored {risk_score}/100 with {len(findings)} finding(s) "
                f"({critical} critical). Prioritize critical network and IAM issues first, "
                "then encryption and audit logging gaps."
            ),
        }

    async def _call_bedrock(self, system_prompt: str, user_prompt: str) -> str:
        llm = self._get_bedrock_client()
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ]

        if hasattr(llm, "ainvoke"):
            response = await llm.ainvoke(messages)
        else:
            response = await asyncio.to_thread(llm.invoke, messages)

        content = response.content
        if isinstance(content, list):
            content = " ".join(
                block.get("text", "") if isinstance(block, dict) else str(block)
                for block in content
            )
        return str(content).strip()

    @staticmethod
    def _format_context(chunks: list[RagChunk], remediation: str) -> str:
        parts = [f"Rule remediation: {remediation}"]
        for chunk in chunks:
            parts.append(f"[{chunk.doc_id}] {chunk.title}: {chunk.content[:400]}")
        return "\n\n".join(parts)

    @staticmethod
    def _fallback_explanation(
        title: str, severity: str, remediation: str, chunks: list[RagChunk]
    ) -> str:
        baseline = chunks[0].content[:300] if chunks else "No additional baseline context."
        return (
            f"{title} is rated {severity}. {remediation} "
            f"Baseline guidance: {baseline}"
        )


def get_llm_service() -> LLMService:
    return LLMService()
