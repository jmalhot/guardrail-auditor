"""Tests for RAG retrieval."""

from app.services.rag import SecurityBaselineRAG


def test_rag_loads_corpus():
    rag = SecurityBaselineRAG()
    assert len(rag.chunks) >= 10


def test_rag_retrieves_s3_rule():
    rag = SecurityBaselineRAG()
    chunks = rag.retrieve("public S3 bucket ACL", rule_id="SEC-001")
    assert chunks
    assert any("SEC-001" in c.rule_ids or "S3" in c.title for c in chunks)


def test_rag_retrieves_ssh_rule():
    rag = SecurityBaselineRAG()
    chunks = rag.retrieve("SSH port 22 open", rule_id="SEC-002")
    assert chunks
    assert chunks[0].score > 0
