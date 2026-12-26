

def test_recommendation_route_requires_valid_budget(client):
    response = client.post("/recommend", data={
        "category_id": "1",
        "budget_min": "",
        "budget_max": "-100",
        "purpose": "Study",
        "preferred_brand": "Any",
    })
    assert response.status_code == 200
    assert b"Please enter a valid budget" in response.data


def test_recommendation_route_returns_results(client, app):
    from backend.app.extensions import db
    from backend.app.models import Category, Product

    with app.app_context():
        categories = Category.query.filter(
            Category.name.in_(("Laptop", "Smartphone", "Headphones"))
        ).order_by(Category.id).all()
        category_images = {}
        for category in categories:
            products = Product.query.filter_by(category_id=category.id).order_by(Product.id).all()
            image_url = f"https://images.example.test/{category.name.lower()}.png"
            products[0].image_url = image_url
            products[-1].image_url = None
            category_images[category.id] = image_url
        db.session.commit()

    assert len(category_images) == 3
    for category_id, image_url in category_images.items():
        response = client.post("/recommend", data={
            "category_id": str(category_id),
            "budget_min": "",
            "budget_max": "2500",
            "purpose": "General Use",
            "preferred_brand": "Any",
        })
        assert response.status_code == 200
        assert b"recommendations" in response.data.lower()
        assert b"product-result-image" in response.data
        assert b"data-fallback-src=\"/static/images/placeholder.svg\"" in response.data
        assert f'src="{image_url}"'.encode() in response.data
        assert b'src="/static/images/placeholder.svg"' in response.data
