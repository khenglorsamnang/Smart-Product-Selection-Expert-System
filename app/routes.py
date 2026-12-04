from flask import Blueprint, render_template, request

from app.services.recommendation_service import RecommendationService


main = Blueprint("main", __name__)
recommendation_service = RecommendationService()


@main.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@main.route("/recommend", methods=["POST"])
def recommend():
    try:
        budget = float(request.form.get("budget", 0))
    except (TypeError, ValueError):
        budget = 0

    purpose = request.form.get("purpose", "general")
    category = request.form.get("category", "laptop")
    minimum_ram = int(request.form.get("minimum_ram", 0) or 0)
    minimum_storage = int(request.form.get("minimum_storage", 0) or 0)

    recommendations = recommendation_service.recommend(
        category=category,
        budget=budget,
        purpose=purpose,
        minimum_ram=minimum_ram,
        minimum_storage=minimum_storage,
    )

    return render_template(
        "recommendations.html",
        recommendations=recommendations,
        budget=budget,
        purpose=purpose,
        category=category,
    )
