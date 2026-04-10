from typing import TypedDict, List, Dict, Any


class ContractState(TypedDict, total=False):
    # 🔹 Input
    input_data: Dict[str, Any]
    contract: Dict[str, Any]

    # 🔹 Validation
    status: str                 # PASS / FAIL
    errors: List[str]

    # 🔹 Semantic Validation
    semantic_issues: List[Dict[str, str]]  # [{"field": "", "issue": ""}]

    # 🔹 AI Outputs
    rca: str
    suggestions: str
    drift: str

    # 🔹 Metadata (optional, future use)
    row_id: int