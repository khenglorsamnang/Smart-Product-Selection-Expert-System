class ScoringEngine:
    PURPOSE_WEIGHTS = {
        "programming": {"ram": 16, "storage": 512, "cpu_level": 3},
        "gaming": {"ram": 16, "storage": 1000, "cpu_level": 4},
        "design": {"ram": 16, "storage": 512, "cpu_level": 4},
        "office": {"ram": 8, "storage": 256, "cpu_level": 2},
        "general": {"ram": 8, "storage": 256, "cpu_level": 2},
    }

    def score(self, product, purpose, minimum_ram, minimum_storage, budget):
        requirements = self.PURPOSE_WEIGHTS.get(purpose, self.PURPOSE_WEIGHTS["general"])
        required_ram = max(minimum_ram, requirements["ram"])
        required_storage = max(minimum_storage, requirements["storage"])

        score = 100
        reasons = []

        price_ratio = product["price"] / budget
        budget_score = max(0, 30 - (price_ratio * 20))
        score -= 30 - budget_score
        reasons.append("Within your ${:.0f} budget".format(budget))

        ram_value = product.get("ram", 0)
        if ram_value >= required_ram:
            score += 15
            reasons.append("{}GB RAM meets the requirement".format(ram_value))
        else:
            score -= 20
            reasons.append("{}GB RAM is below the {}GB requirement".format(ram_value, required_ram))

        storage_value = product.get("storage", 0)
        if storage_value >= required_storage:
            score += 15
            reasons.append("{}GB storage meets the requirement".format(storage_value))
        else:
            score -= 15
            reasons.append("{}GB storage is below the {}GB requirement".format(storage_value, required_storage))

        cpu_level = product.get("cpu_level", 1)
        required_cpu = requirements["cpu_level"]
        if cpu_level >= required_cpu:
            score += 20
            reasons.append("{} CPU level is suitable".format(product["cpu"]))
        else:
            score -= 10
            reasons.append("{} CPU may be below this use case".format(product["cpu"]))

        return {"score": max(0, round(score, 1)), "reasons": reasons}
