from app.core.recommendation_engine import RecommendationEngine


PRODUCTS = [
    {
        "id": "lap-1",
        "name": "Programming Laptop",
        "category": "laptop",
        "price": 499,
        "cpu": "AMD Ryzen 5",
        "cpu_level": 3,
        "ram": 16,
        "storage": 512,
    },
    {
        "id": "lap-2",
        "name": "Expensive Laptop",
        "category": "laptop",
        "price": 900,
        "cpu": "Intel Core i7",
        "cpu_level": 4,
        "ram": 32,
        "storage": 1000,
    },
]


def test_budget_excludes_expensive_products():
    engine = RecommendationEngine(PRODUCTS)
    recommendations = engine.recommend(
        category="laptop",
        budget=500,
        purpose="programming",
        minimum_ram=16,
        minimum_storage=512,
    )

    assert len(recommendations) == 1
    assert recommendations[0]["name"] == "Programming Laptop"
