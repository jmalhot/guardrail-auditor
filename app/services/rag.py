"""Retrieval-Augmented Generation (RAG) over the security baseline knowledge base."""

from dataclasses import dataclass
from pathlib import Path

BASELINE_DIR = Path(__file__).resolve().parents[2] / "docs" / "baseline"


@dataclass
class RagChunk:
    doc_id: str
    title: str
    content: str
    rule_ids: list[str]
    score: float = 0.0


class SecurityBaselineRAG:
    """Lightweight keyword RAG — retrieves relevant baseline chunks without external vector DB."""

    def __init__(self, baseline_dir: Path = BASELINE_DIR):
        self.chunks: list[RagChunk] = []
        self._load_corpus(baseline_dir)

    def _load_corpus(self, baseline_dir: Path) -> None:
        if not baseline_dir.exists():
            return

        for doc_path in sorted(baseline_dir.glob("*.md")):
            sections = self._split_sections(doc_path.read_text(encoding="utf-8"))
            for title, body in sections:
                rule_ids = [
                    token.strip(".")
                    for token in body.split()
                    if token.startswith("SEC-") and token[4:7].isdigit()
                ]
                rule_ids += [
                    part.strip("#").strip()
                    for part in title.split()
                    if part.startswith("SEC-")
                ]
                self.chunks.append(
                    RagChunk(
                        doc_id=doc_path.stem,
                        title=title.strip("# ").strip(),
                        content=body.strip(),
                        rule_ids=sorted(set(rule_ids)),
                    )
                )

        from app.services.rules import SECURITY_BASELINE

        for rule in SECURITY_BASELINE:
            self.chunks.append(
                RagChunk(
                    doc_id="rules-engine",
                    title=rule.title,
                    content=f"{rule.description}\n\nRemediation: {rule.remediation}",
                    rule_ids=[rule.rule_id],
                )
            )

    def _split_sections(self, text: str) -> list[tuple[str, str]]:
        sections: list[tuple[str, str]] = []
        current_title = "Overview"
        current_lines: list[str] = []

        for line in text.splitlines():
            if line.startswith("## "):
                if current_lines:
                    sections.append((current_title, "\n".join(current_lines)))
                current_title = line[3:]
                current_lines = []
            else:
                current_lines.append(line)

        if current_lines:
            sections.append((current_title, "\n".join(current_lines)))

        return sections

    def retrieve(self, query: str, rule_id: str | None = None, top_k: int = 3) -> list[RagChunk]:
        if not self.chunks:
            return []

        query_tokens = set(self._tokenize(query))
        if rule_id:
            query_tokens.update(self._tokenize(rule_id))

        scored: list[RagChunk] = []
        for chunk in self.chunks:
            score = self._score_chunk(chunk, query_tokens, rule_id)
            if score > 0:
                scored.append(
                    RagChunk(
                        doc_id=chunk.doc_id,
                        title=chunk.title,
                        content=chunk.content,
                        rule_ids=chunk.rule_ids,
                        score=score,
                    )
                )

        scored.sort(key=lambda c: c.score, reverse=True)
        return scored[:top_k]

    def _score_chunk(self, chunk: RagChunk, query_tokens: set[str], rule_id: str | None) -> float:
        score = 0.0
        if rule_id and rule_id in chunk.rule_ids:
            score += 10.0

        chunk_tokens = set(self._tokenize(chunk.title + " " + chunk.content))
        overlap = query_tokens & chunk_tokens
        score += len(overlap) * 1.5

        return score

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return [t.lower() for t in text.replace("-", " ").split() if len(t) > 2]


_rag_instance: SecurityBaselineRAG | None = None


def get_rag() -> SecurityBaselineRAG:
    global _rag_instance
    if _rag_instance is None:
        _rag_instance = SecurityBaselineRAG()
    return _rag_instance
