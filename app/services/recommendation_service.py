import json
from pathlib import Path

from app.core.recommendation_engine import RecommendationEngine


class RecommendationService:
    def __init__(self):
        knowledge_base = Path(__file__).resolve().parent.parent / "knowledge_base" / "products.json"
        with knowledge_base.open("r", encoding="utf-8") as products_file:
            self.products = json.load(products_file)

    def recommend(self, category, budget, purpose, minimum_ram, minimum_storage):
        if budget <= 0:
            return []

        engine = RecommendationEngine(self.products)
        return engine.recommend(category, budget, purpose, minimum_ram, minimum_storage)
