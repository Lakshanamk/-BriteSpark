from typing import List, Dict, Any

def deduplicate_residents(residents: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Deduplicates resident records across paginated REST API calls.
    Uses canonical ID key ('id') to ensure unique resident representations.
    Preserves original encounter order.
    """
    seen_ids = set()
    deduped = []

    for res in residents:
        res_id = res.get("id")
        if res_id:
            res_id_clean = str(res_id).strip().upper()
            if res_id_clean not in seen_ids:
                seen_ids.add(res_id_clean)
                deduped.append(res)
        else:
            deduped.append(res)

    return deduped
