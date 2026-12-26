from backend.app.expert_system.rule_engine import RuleEngine
from backend.app.expert_system.knowledge_base import purpose_requirements


class InferenceEngine:
    def __init__(self, products, rules):
        self.products = products
        self.rule_engine = RuleEngine(rules)

    def infer(self, requirements):
        category = requirements["category"]
        category_id = category.id
        purpose = requirements["purpose"]
        budget_min = requirements["budget_min"]
        budget_max = requirements["budget_max"]
        preferred_brand = requirements["preferred_brand"]
        required_specs = requirements["required_specs"]

        purpose_rules = self.rule_engine.active_rules_for(category_id, purpose)
        purpose_reqs = purpose_requirements(category.name, purpose)
        results = []

        for product in self.products:
            specs = {s.spec_name: s for s in product.specifications}
            score = 0
            satisfied = []
            unsatisfied = []
            activated = []

            within_budget = float(product.price) <= budget_max
            if budget_min is not None:
                within_budget = within_budget and float(product.price) >= budget_min
            if within_budget:
                score += 30
                satisfied.append("Budget: within the selected budget range")
            else:
                unsatisfied.append("Budget: exceeds or falls outside the selected budget range")

            purpose_matches = 0
            purpose_total = len(purpose_reqs)
            purpose_details = []
            for spec_name, condition in purpose_reqs.items():
                spec = specs.get(spec_name)
                actual = spec.numeric_value if spec and spec.numeric_value is not None else (spec.spec_value if spec else None)
                if spec and self.rule_engine.evaluate_condition(actual, condition):
                    purpose_matches += 1
                    purpose_details.append(f"{spec_name} meets the {purpose} requirement")
                else:
                    purpose_details.append(f"{spec_name} does not meet the {purpose} requirement")

            if purpose_total:
                purpose_ratio = purpose_matches / purpose_total
                score += 30 * purpose_ratio
                if purpose_ratio == 1:
                    satisfied.append(f"Purpose: suitable for {purpose}")
                    activated.append(f"Purpose rule: {purpose}")
                else:
                    unsatisfied.append(f"Purpose: partially suitable for {purpose}")
                    activated.append(f"Purpose rule: {purpose}")
            else:
                score += 30
                satisfied.append(f"Purpose: {purpose}")

            required_matches = 0
            for spec_name, required_value in required_specs.items():
                spec = specs.get(spec_name)
                if not spec:
                    unsatisfied.append(f"{spec_name}: specification is missing")
                    continue
                actual = spec.numeric_value if spec.numeric_value is not None else spec.spec_value
                passed = False
                if isinstance(required_value, dict):
                    passed = self.rule_engine.evaluate_condition(actual, required_value)
                elif isinstance(required_value, (int, float)):
                    try:
                        passed = float(actual) >= float(required_value)
                    except (TypeError, ValueError):
                        passed = False
                else:
                    passed = str(actual).strip().lower() == str(required_value).strip().lower()

                if passed:
                    required_matches += 1
                    satisfied.append(f"{spec_name}: meets required value")
                else:
                    unsatisfied.append(f"{spec_name}: required value not met")

            required_total = len(required_specs)
            if required_total:
                score += 30 * (required_matches / required_total)
            else:
                score += 30
                satisfied.append("Required specifications: no additional specifications selected")

            if preferred_brand and preferred_brand.lower() != "any":
                if product.brand.lower() == preferred_brand.lower():
                    score += 10
                    satisfied.append(f"Brand preference: matches {preferred_brand}")
                    activated.append("R4: preferred brand match")
                else:
                    unsatisfied.append(f"Brand preference: preferred {preferred_brand}, found {product.brand}")
            else:
                score += 10
                satisfied.append("Brand preference: no restriction")

            matching_rules = [
                rule for rule in purpose_rules
                if self.rule_engine.evaluate_rule(
                    rule,
                    category=category,
                    purpose=purpose,
                    product=product,
                    budget_min=budget_min,
                    budget_max=budget_max,
                )
            ]
            for rule in matching_rules:
                activated.append(
                    f"{rule.rule_code}: {rule.rule_name} — {rule.conclusion}"
                )

            score = max(0, min(100, round(score, 1)))
            all_required_met = required_total == required_matches
            exact_match = within_budget and all_required_met

            results.append({
                "product": product,
                "score": score,
                "status": "Matching" if exact_match else "Alternative",
                "satisfied": satisfied,
                "unsatisfied": unsatisfied,
                "activated": activated,
                "purpose_details": purpose_details,
            })

        results.sort(key=lambda item: (-item["score"], item["product"].name.lower()))
        matching = [item for item in results if item["status"] == "Matching"]
        alternatives = [item for item in results if item["status"] == "Alternative"]
        return {"matching": matching, "alternatives": alternatives, "all": results}
