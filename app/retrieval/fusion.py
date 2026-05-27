from typing import List, Dict, Any 

def reciprocal_rank_fusion(
            result_sets: List[List[Dict[str, Any]]],
            k: int = 60
        )-> List[Dict[str, Any]]:
    """
    Combine multiple ranked result lists using reciprocal rank fusion.

    Why RRF?
    - It is simple and effective
    - It does not require scores from different systems to be directly comparable.
    - It rewards documents that appear high in multiple retrievers.
    """

    fused_results = {}

    for results in result_sets:
        for result in results:
            chunk_id =  result["chunk_id"]
            rank = result["rank"]

            if chunk_id not in fused_results:
                fused_results[chunk_id]= {
                    "chunk_id": chunk_id,
                    "text": result["text"],
                    "source": result["source"],
                    "metadata": result["metadata"],
                    "rrf_score": 0.0,
                    "retrievers": set(),
                    "raw_scores": {},
                }

            # RRF score uses rank rather than raw score
            # This avoids score-scale mismatch between BM25 and vector search.
            fused_results[chunk_id]["rrf_score"] += 1.0 /(k + rank)

            # Keep traceability for debugging and evaluation.
            fused_results[chunk_id]["retrievers"].add(result["retriever"])
            fused_results[chunk_id]["raw_scores"][result["retriever"]] = result["score"]

    ranked_results = sorted(
        fused_results.values(),
        key=lambda item: item["rrf_score"],
        reverse=True,
    )

    # Convert set to list so response can be JSON-seralized.
    for item in ranked_results:
        item["retrievers"] = list(item[retrievers])

    return ranked_results
            