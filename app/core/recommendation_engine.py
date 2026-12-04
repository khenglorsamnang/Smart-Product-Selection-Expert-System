from app.core.scoring_engine import ScoringEngine


class RecommendationEngine:
    def __init__(self, products):
        self.products = products
        self.scoring_engine = ScoringEngine()

    def recommend(self, category, budget, purpose, minimum_ram, minimum_storage):
        ranked = []

        for product in self.products:
            if product["category"].lower() != category.lower():
                continue
            if product["price"] > budget:
                continue

            result = self.scoring_engine.score(
                product,
                purpose=purpose,
                minimum_ram=minimum_ram,
                minimum_storage=minimum_storage,
                budget=budget,
            )
            ranked.append({
                **product,
                "score": result["score"],
                "reasons": result["reasons"],
            })

        ranked.sort(key=lambda item: item["score"], reverse=True)
        return ranked
