import json
from pathlib import Path


class RuleEngine:
    def __init__(self):
        rules_path = Path(__file__).resolve().parent.parent / "knowledge_base" / "rules.json"
        with rules_path.open("r", encoding="utf-8") as rules_file:
            self.rules = json.load(rules_file)

    def get_rules_for_purpose(self, purpose):
        return self.rules.get(purpose, self.rules.get("general", {}))
