from app.core.rule_engine import RuleEngine


class InferenceEngine:
    def __init__(self):
        self.rule_engine = RuleEngine()

    def infer_requirements(self, purpose, minimum_ram, minimum_storage):
        rules = self.rule_engine.get_rules_for_purpose(purpose)
        return {
            "minimum_ram": max(minimum_ram, rules.get("minimum_ram", 8)),
            "minimum_storage": max(minimum_storage, rules.get("minimum_storage", 256)),
            "cpu_level": rules.get("minimum_cpu_level", 2),
        }
