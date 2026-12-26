def build_explanation(result):
    return {
        "status": result["status"],
        "score": result["score"],
        "satisfied": result["satisfied"],
        "unsatisfied": result["unsatisfied"],
        "activated_rules": result["activated"],
        "purpose_details": result["purpose_details"],
        "summary": (
            f"{result['product'].name} is a {result['status'].lower()} product "
            f"with a deterministic suitability score of {result['score']}."
        ),
    }
