from typing import Dict, Any, Optional

def calculate_data_quality(
    resident: Optional[Dict[str, Any]],
    benefits: Optional[Dict[str, Any]],
    identity_confidence: float,
    resident_source_status: str,
    benefits_source_status: str,
    is_stale: bool
) -> Dict[str, Any]:
    """
    Computes transparent data quality score (0.0 to 1.0) and breakdown.
    """
    scores = {}

    # 1. Identity match confidence score (max 40 pts)
    id_score = identity_confidence * 40.0 if benefits else 20.0
    scores["identity_match"] = round(id_score, 1)

    # 2. Source availability score (max 30 pts)
    avail_score = 0.0
    if resident_source_status == "available":
        avail_score += 15.0
    if benefits_source_status == "available":
        avail_score += 15.0
    elif benefits_source_status == "degraded" and is_stale:
        avail_score += 7.5
    scores["source_availability"] = round(avail_score, 1)

    # 3. Data freshness (max 15 pts)
    freshness_score = 15.0 if not is_stale else 5.0
    scores["data_freshness"] = freshness_score

    # 4. Field completeness (max 15 pts)
    completeness = 0.0
    if resident:
        if resident.get("first_name") and resident.get("last_name"):
            completeness += 3.0
        if resident.get("date_of_birth"):
            completeness += 3.0
        if resident.get("address"):
            completeness += 3.0
        if resident.get("phone"):
            completeness += 3.0
    if benefits:
        if benefits.get("benefit_code"):
            completeness += 3.0
    scores["field_completeness"] = round(completeness, 1)

    total_score = id_score + avail_score + freshness_score + completeness
    overall_confidence = min(1.0, round(total_score / 100.0, 2))

    is_partial = (resident_source_status != "available") or (benefits_source_status != "available")

    if overall_confidence >= 0.85 and not is_partial:
        confidence_tier = "HIGH CONFIDENCE"
    elif is_partial or overall_confidence >= 0.65:
        confidence_tier = "PARTIAL DATA"
    else:
        confidence_tier = "LOW CONFIDENCE"

    return {
        "overall_confidence": overall_confidence,
        "confidence_tier": confidence_tier,
        "is_partial": is_partial,
        "is_stale": is_stale,
        "score_breakdown": scores
    }
