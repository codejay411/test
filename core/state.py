from typing import TypedDict

class ContractState(TypedDict):
    input_data: dict
    contract: dict
    status: str
    errors: list
    semantic_issues: list
    rca: str
    suggestions: str
    drift_analysis: str