# Orchestrates the full RAG pipeline.
# This is the only file the UI needs to import.

from rag.retriever  import retrieve
from rag.prompt     import build_prompt
from rag.generator  import generate
from rag.guardrails import check_input, check_retrieval, check_output
from rag.config     import TOP_K


def extract_sources(chunks: list[dict]) -> list[dict]:
    """Deduplicated list of {title, url} from retrieved chunks."""
    seen, sources = set(), []
    for chunk in chunks:
        url   = chunk.get("url", "")
        title = chunk.get("title", "Untitled")
        if url and url not in seen:
            seen.add(url)
            sources.append({"title": title, "url": url})
    return sources


def ask(question: str) -> dict:
    """
    Full RAG pipeline with guardrails.

    Args:
        question : User's natural language question

    Returns:
        {
            "answer":     str,
            "sources":    [{"title": str, "url": str}],
            "chunks":     list[dict],       # raw chunks, useful for debugging
            "guardrails": {
                "input":     dict,
                "retrieval": dict | None,
                "output":    dict | None,
            },
            "status": "ok" | "blocked" | "no_results" | "error"
        }
    """

    # Step 1: Input guardrail 
    input_check = check_input(question)

    if not input_check["allowed"]:
        return {
            "answer":     input_check["message"],
            "sources":    [],
            "chunks":     [],
            "guardrails": {"input": input_check, "retrieval": None, "output": None},
            "status":     "blocked"
        }

    # Step 2: Retrieve
    chunks = retrieve(question, top_k=TOP_K)

    #  Step 3: Retrieval guardrail 
    retrieval_check = check_retrieval(question, chunks, input_reason=input_check["reason"])

    if not retrieval_check["relevant"]:
        return {
            "answer":     (
                "I couldn't find relevant information in the GitLab Handbook for this query. "
                "Try rephrasing or asking something more specific to GitLab."
            ),
            "sources":    [],
            "chunks":     [],
            "guardrails": {"input": input_check, "retrieval": retrieval_check, "output": None},
            "status":     "no_results"
        }

    #  Step 4: Build prompt + Generate 
    prompt = build_prompt(question, chunks)
    answer = generate(prompt)

    #  Step 5: Output guardrail 
    output_check = check_output(answer, chunks)

    if output_check["flag"] == "no_information":
        return {
            "answer": answer,
            "sources": [],
            "chunks": [],
            "guardrails": {
                "input": input_check,
                "retrieval": retrieval_check,
                "output": output_check,
            },
            "status": "no_results"
        }

    sources = extract_sources(chunks)

    return {
        "answer": answer,
        "sources": sources,
        "chunks": chunks,
        "guardrails": {
            "input": input_check,
            "retrieval": retrieval_check,
            "output": output_check,
        },
        "status": "ok"
    }