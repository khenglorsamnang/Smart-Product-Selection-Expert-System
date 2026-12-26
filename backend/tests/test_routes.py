from backend.app.extensions import db
from backend.app.models import Category, Product, RecommendationHistory, Specification


def _login(client):
    return client.post("/auth/login", data={
        "username": "admin",
        "password": "test-placeholder-password",
    })


def test_public_recommendation_page(client):
    response = client.get("/recommend")
    assert response.status_code == 200
    assert b"Find the right product" in response.data


def test_admin_routes_require_login(client):
    response = client.get("/admin/")
    assert response.status_code == 302
    assert "/auth/login" in response.headers["Location"]


def test_admin_login_and_dashboard(client):
    response = client.post("/auth/login", data={
        "username": "admin",
        "password": "test-placeholder-password",
    })
    assert response.status_code == 302
    response = client.get("/admin/")
    assert response.status_code == 200
    assert b"Welcome back" in response.data


def test_home_products_and_compare_pages_render(client, app):
    assert client.get("/").status_code == 200
    assert client.get("/products/").status_code == 200
    for asset in ("css/main.css", "js/app.js", "icons/favicon.svg"):
        assert client.get(f"/static/{asset}").status_code == 200
    with app.app_context():
        product_ids = [product.id for product in Product.query.filter_by(is_active=True).limit(2)]
    response = client.get("/compare", query_string=[("product", product_ids[0]), ("product", product_ids[1])])
    assert response.status_code == 200
    assert b"Product Comparison" in response.data


def test_product_catalog_displays_product_specific_images_and_fallback(client, app):
    with app.app_context():
        products = Product.query.filter_by(is_active=True).order_by(Product.id).limit(2).all()
        products[0].image_url = "https://images.example.test/catalog-first.jpg"
        products[1].image_url = None
        db.session.commit()

    response = client.get("/products/")
    assert response.status_code == 200
    assert b'src="https://images.example.test/catalog-first.jpg"' in response.data
    assert b'src="/static/images/placeholder.svg"' in response.data
    assert b"catalog-product-image" in response.data


def test_admin_logout_clears_session(client):
    _login(client)
    assert client.get("/admin/").status_code == 200
    response = client.post("/auth/logout")
    assert response.status_code == 302
    assert client.get("/admin/").status_code == 302


def test_expert_rule_list_hides_raw_condition_configuration(client):
    _login(client)
    response = client.get("/admin/rules")
    assert response.status_code == 200
    assert b"Recommendation" in response.data
    assert b"Category &amp; purpose" in response.data
    assert b"condition_config" not in response.data
    assert b"IF conditions" not in response.data


def test_category_duplicate_and_safe_delete(client, app):
    _login(client)
    with app.app_context():
        laptop = Category.query.filter_by(name="Laptop").first()
        empty_category = Category(name="Temporary Category")
        db.session.add(empty_category)
        db.session.commit()
        laptop_id = laptop.id
        empty_id = empty_category.id

    duplicate = client.post("/admin/categories", data={"name": "laptop", "description": ""})
    assert duplicate.status_code == 200
    assert b"already exists" in duplicate.data

    blocked = client.post(f"/admin/categories/{laptop_id}/delete")
    assert blocked.status_code == 302
    with app.app_context():
        assert Category.query.get(laptop_id) is not None
        assert Product.query.filter_by(category_id=laptop_id).count() > 0

    deleted = client.post(f"/admin/categories/{empty_id}/delete")
    assert deleted.status_code == 302
    with app.app_context():
        assert Category.query.get(empty_id) is None


def test_product_create_edit_delete_and_rule_crud(client, app):
    _login(client)
    form_response = client.get("/admin/products/create")
    assert form_response.status_code == 200
    assert b"productImagePreview" in form_response.data
    rule_form_response = client.get("/admin/rules/create")
    assert rule_form_response.status_code == 200
    assert b"Condition configuration (JSON)" not in rule_form_response.data
    assert client.get("/admin/categories").status_code == 200
    assert client.get("/admin/knowledge").status_code == 200
    assert client.get("/admin/products?status=active").status_code == 200
    with app.app_context():
        category = Category.query.filter_by(name="Laptop").first()
        category_id = category.id

    invalid = client.post("/admin/products/create", data={
        "name": "Invalid product", "brand": "Test", "price": "NaN",
        "category_id": str(category_id), "is_active": "on",
    })
    assert invalid.status_code == 200
    invalid_image = client.post("/admin/products/create", data={
        "name": "Unsafe image URL", "brand": "Test", "price": "10",
        "category_id": str(category_id), "image_url": "javascript:alert(1)",
        "is_active": "on",
    })
    assert invalid_image.status_code == 200
    assert b"Image URL must be an HTTP(S) URL" in invalid_image.data
    assert b'src="javascript:alert(1)"' not in invalid_image.data
    with app.app_context():
        assert Product.query.filter_by(name="Invalid product").first() is None
        assert Product.query.filter_by(name="Unsafe image URL").first() is None

    created = client.post("/admin/products/create", data={
        "name": "Route Test Product", "brand": "Test", "price": "123.45",
        "category_id": str(category_id), "description": "CRUD test",
        "image_url": "/static/images/placeholder.svg", "is_active": "on",
    })
    assert created.status_code == 302
    with app.app_context():
        product = Product.query.filter_by(name="Route Test Product").first()
        product_id = product.id
        assert product.image_url == "/static/images/placeholder.svg"
    assert client.post(f"/admin/products/{product_id}/edit", data={
        "name": "Route Test Product Updated", "brand": "Test", "price": "130",
        "category_id": str(category_id), "description": "Updated", "is_active": "on",
    }).status_code == 302
    with app.app_context():
        assert Product.query.get(product_id).name == "Route Test Product Updated"

    assert client.get("/admin/knowledge").status_code == 200
    assert client.post(f"/admin/products/{product_id}/specifications", data={
        "spec_name": "Test RAM", "spec_value": "8 GB", "numeric_value": "8", "unit": "GB",
    }).status_code == 302
    with app.app_context():
        spec = Specification.query.filter_by(product_id=product_id, spec_name="Test RAM").first()
        spec_id = spec.id
        assert spec.numeric_value == 8
    assert client.post(f"/admin/specifications/{spec_id}/delete").status_code == 302
    assert client.post(f"/admin/products/{product_id}/delete").status_code == 302

    rule_data = {
        "rule_code": "TEST-CUSTOM-RAM",
        "rule_name": "RAM suitability test",
        "category_id": str(category_id),
        "purpose": "Programming",
        "conclusion": "Requires at least 16 GB RAM",
        "weight": "20",
        "priority": "5",
        "is_active": "on",
    }
    assert client.post("/admin/rules/create", data=rule_data).status_code == 302
    evaluated = client.post("/recommend", data={
        "category_id": str(category_id),
        "budget_min": "",
        "budget_max": "1500",
        "purpose": "Programming",
        "preferred_brand": "Any",
    })
    assert evaluated.status_code == 200
    assert b"Requires at least 16 GB RAM" in evaluated.data
    with app.app_context():
        from backend.app.models import ExpertRule
        rule = ExpertRule.query.filter_by(rule_code="TEST-CUSTOM-RAM").first()
        rule_id = rule.id
        assert rule.condition_config == {"purpose": "Programming"}
        preserved_conditions = {
            "all": [
                {"purpose": "Programming"},
                {"specifications": {"RAM": {"gte": 16}}},
            ]
        }
        rule.condition_config = preserved_conditions
        db.session.commit()
    rule_data["conclusion"] = "Updated RAM condition"
    assert client.post(f"/admin/rules/{rule_id}/edit", data=rule_data).status_code == 302
    assert client.post(f"/admin/rules/{rule_id}/toggle").status_code == 302
    with app.app_context():
        from backend.app.models import ExpertRule
        rule = ExpertRule.query.get(rule_id)
        assert rule.conclusion == "Updated RAM condition"
        assert rule.condition_config == preserved_conditions
        assert not rule.is_active
    assert client.post(f"/admin/rules/{rule_id}/delete").status_code == 302


def test_recommendation_history_persists_inputs_and_explanations(client, app):
    with app.app_context():
        category = Category.query.filter_by(name="Laptop").first()
        category_id = category.id
    response = client.post("/recommend", data={
        "category_id": str(category_id),
        "budget_min": "500",
        "budget_max": "1500",
        "purpose": "Programming",
        "preferred_brand": "Any",
        "spec_RAM": "16",
    })
    assert response.status_code == 200
    _login(client)
    with app.app_context():
        history = RecommendationHistory.query.order_by(RecommendationHistory.id.desc()).first()
        history_id = history.id
        history_date = history.created_at.strftime("%Y-%m-%d")
        assert history.result_data["requirements"]["required_specs"] == {"RAM": 16.0}
        assert history.result_data["results"]
        assert history.result_data["results"][0]["explanation"]["summary"]
    detail = client.get(f"/admin/history/{history_id}")
    assert detail.status_code == 200
    assert b"Ranked results" in detail.data
    history_list = client.get("/admin/history", query_string={
        "date_from": history_date, "date_to": history_date,
    })
    assert history_list.status_code == 200
