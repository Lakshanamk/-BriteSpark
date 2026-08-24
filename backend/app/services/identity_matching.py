import re
from typing import Dict, Any, Tuple, List, Optional
from difflib import SequenceMatcher

def normalize_text(text: str) -> str:
    if not text:
        return ""
    text = text.lower().strip()
    text = re.sub(r'[^\w\s]', '', text)
    return re.sub(r'\s+', ' ', text)

def normalize_name(name: str) -> str:
    if not name:
        return ""
    # Check if "LAST, First" format
    if "," in name:
        parts = name.split(",", 1)
        name = f"{parts[1].strip()} {parts[0].strip()}"
    return normalize_text(name)

def normalize_address(address: str) -> str:
    if not address:
        return ""
    text = normalize_text(address)
    abbreviations = {
        r'\bst\b': 'street',
        r'\bave\b': 'avenue',
        r'\brd\b': 'road',
        r'\bdr\b': 'drive',
        r'\bblvd\b': 'boulevard',
        r'\bterr\b': 'terrace',
        r'\bln\b': 'lane',
        r'\bct\b': 'court',
        r'\bhwy\b': 'highway'
    }
    for pattern, replacement in abbreviations.items():
        text = re.sub(pattern, replacement, text)
    return text

def calculate_string_similarity(a: str, b: str) -> float:
    if not a or not b:
        return 0.0
    a_norm = normalize_text(a)
    b_norm = normalize_text(b)
    if a_norm == b_norm:
        return 1.0
    return SequenceMatcher(None, a_norm, b_norm).ratio()

def calculate_name_similarity(name1: str, name2: str) -> float:
    norm1 = normalize_name(name1)
    norm2 = normalize_name(name2)
    if not norm1 or not norm2:
        return 0.0
    if norm1 == norm2:
        return 1.0
    
    # Compare token set (handles first/last order differences)
    tokens1 = set(norm1.split())
    tokens2 = set(norm2.split())
    if tokens1 == tokens2:
        return 0.98

    # Sequence matcher ratio
    seq_ratio = SequenceMatcher(None, norm1, norm2).ratio()
    # Token intersection ratio
    intersection = tokens1.intersection(tokens2)
    union = tokens1.union(tokens2)
    jaccard = len(intersection) / len(union) if union else 0.0

    return max(seq_ratio, jaccard)

class IdentityMatcher:
    """
    Weighted probabilistic identity matcher.
    """

    @staticmethod
    def match_resident_and_benefit(
        resident: Dict[str, Any],
        benefit: Dict[str, Any]
    ) -> Tuple[str, float, str, List[str]]:
        """
        Compares resident record dict with benefit record dict.
        Returns (status, confidence, method, reasons)
        status: 'matched', 'possible_match', 'unmatched'
        """
        reasons = []
        
        # 1. Name comparison (Weight: 40%)
        res_full_name = f"{resident.get('first_name', '')} {resident.get('last_name', '')}"
        ben_full_name = benefit.get("full_name", "")
        name_sim = calculate_name_similarity(res_full_name, ben_full_name)
        if name_sim >= 0.9:
            reasons.append("Name similarity high")
        elif name_sim >= 0.7:
            reasons.append("Name partially matches")
        else:
            reasons.append("Name similarity low")

        # 2. Date of Birth comparison (Weight: 30%)
        res_dob = normalize_text(resident.get("date_of_birth", ""))
        ben_dob = normalize_text(benefit.get("date_of_birth", ""))
        dob_sim = 1.0 if (res_dob and ben_dob and res_dob == ben_dob) else 0.0
        if dob_sim == 1.0:
            reasons.append("DOB matches exactly")
        else:
            reasons.append("DOB differs or missing")

        # 3. Address Line comparison (Weight: 20%)
        res_addr_line = resident.get("address", {}).get("line", "") if isinstance(resident.get("address"), dict) else str(resident.get("address", ""))
        ben_addr = benefit.get("address", "")
        
        addr_sim = calculate_string_similarity(normalize_address(res_addr_line), normalize_address(ben_addr))
        if addr_sim >= 0.8:
            reasons.append("Address matches")
        elif addr_sim >= 0.5:
            reasons.append("Address partially matches")
        else:
            reasons.append("Address differs")

        # 4. Town / City comparison (Weight: 10%)
        res_city = resident.get("address", {}).get("city", "") if isinstance(resident.get("address"), dict) else ""
        city_sim = calculate_string_similarity(res_city, ben_addr)
        if city_sim >= 0.7:
            reasons.append("Town/city matches")

        # Weighted calculation
        confidence = (name_sim * 0.40) + (dob_sim * 0.30) + (addr_sim * 0.20) + (city_sim * 0.10)
        confidence = round(confidence, 2)

        method = "name (40%) + dob (30%) + address (20%) + city (10%)"

        if confidence >= 0.90:
            status = "matched"
        elif confidence >= 0.70:
            status = "possible_match"
        else:
            status = "unmatched"

        return status, confidence, method, reasons
