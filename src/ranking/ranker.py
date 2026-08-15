from typing import List, Dict


def rank_candidates(
    screening_results: List[Dict],
) -> List[Dict]:
    """
    Rank candidates from highest overall score to lowest.

    Args:
        screening_results:
            List of candidate screening result dictionaries.

    Returns:
        Ordered list of candidates with ranking positions.
    """

    if not screening_results:
        return []

    ranked = sorted(
        screening_results,
        key=lambda result: result.get("overall_score", 0.0),
        reverse=True,
    )

    for rank, result in enumerate(ranked, start=1):
        result["rank"] = rank

    return ranked