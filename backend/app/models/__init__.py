
from datetime import datetime

from backend.app.extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


class Category(db.Model):
    __tablename__ = "categories"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False, index=True)
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    products = db.relationship(
        "Product", back_populates="category"
    )
    roles = db.relationship(
        "Role", back_populates="category"
    )
    knowledges = db.relationship(
        "Knowledge", back_populates="category"
    )
    cases = db.relationship(
        "Case", back_populates="category"
    )

    # Temporary compatibility for existing routes/templates.
    @property
    def expert_rules(self):
        return self.roles


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id"),
        nullable=False, index=True
    )
    name = db.Column(db.String(160), nullable=False, index=True)
    brand = db.Column(db.String(80), nullable=False, index=True)
    price = db.Column(db.Float, nullable=False)
    image_url = db.Column(db.String(255))
    description = db.Column(db.Text)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    category = db.relationship("Category", back_populates="products")
    specifications = db.relationship(
        "Specification", back_populates="product"
    )
    case_recommendations = db.relationship(
        "CaseRecommendation", back_populates="product"
    )


class Specification(db.Model):
    __tablename__ = "specifications"

    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(
        db.Integer, db.ForeignKey("products.id"),
        nullable=False, index=True
    )
    spec_name = db.Column(db.String(100), nullable=False)
    spec_value = db.Column(db.String(255))
    numeric_value = db.Column(db.Float)
    unit = db.Column(db.String(30))

    product = db.relationship("Product", back_populates="specifications")

    __table_args__ = (
        db.UniqueConstraint(
            "product_id", "spec_name",
            name="uq_product_spec_name"
        ),
    )


class Knowledge(db.Model):
    __tablename__ = "knowledges"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id"),
        nullable=False, index=True
    )
    purpose = db.Column(db.String(80), nullable=False)
    requirements = db.Column(db.JSON, nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime)

    category = db.relationship("Category", back_populates="knowledges")

    __table_args__ = (
        db.UniqueConstraint(
            "category_id", "purpose",
            name="uq_knowledge_category_purpose"
        ),
    )


class Role(db.Model):
    __tablename__ = "roles"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id"),
        nullable=False, index=True
    )
    rule_code = db.Column(db.String(40), unique=True, nullable=False)
    rule_name = db.Column(db.String(120), nullable=False)
    purpose = db.Column(db.String(80), index=True)
    condition_config = db.Column(db.JSON, nullable=False)
    conclusion = db.Column(db.String(255), nullable=False)
    weight = db.Column(db.Integer, nullable=False, default=10)
    priority = db.Column(db.Integer, nullable=False, default=100)
    is_active = db.Column(db.Boolean, nullable=False, default=True)
    created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    category = db.relationship("Category", back_populates="roles")
    fired_rules = db.relationship(
        "CaseFiredRule", back_populates="role"
    )


class Case(db.Model):
    __tablename__ = "cases"

    id = db.Column(db.Integer, primary_key=True)
    category_id = db.Column(
        db.Integer, db.ForeignKey("categories.id"),
        nullable=False, index=True
    )
    budget_min = db.Column(db.Float)
    budget_max = db.Column(db.Float, nullable=False)
    purpose = db.Column(db.String(80), nullable=False)
    preferred_brand = db.Column(db.String(80))
    result_data = db.Column(db.JSON, nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False, default=datetime.utcnow, index=True
    )

    category = db.relationship("Category", back_populates="cases")
    recommendations = db.relationship(
        "CaseRecommendation", back_populates="case"
    )


class CaseRecommendation(db.Model):
    __tablename__ = "cases_recommendations"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(
        db.Integer, db.ForeignKey("cases.id", ondelete="CASCADE"),
        nullable=False, index=True
    )
    product_id = db.Column(
        db.Integer, db.ForeignKey("products.id"),
        nullable=False, index=True
    )
    product_name_snapshot = db.Column(db.String(160), nullable=False)
    brand_snapshot = db.Column(db.String(80), nullable=False)
    price_snapshot = db.Column(db.Float, nullable=False)
    score = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(40), nullable=False)
    explanation = db.Column(db.JSON, nullable=False)
    recommendation_order = db.Column(db.Integer, nullable=False)

    case = db.relationship("Case", back_populates="recommendations")
    product = db.relationship("Product", back_populates="case_recommendations")
    fired_rules = db.relationship(
        "CaseFiredRule", back_populates="recommendation"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "case_id", "recommendation_order",
            name="uq_case_recommendation_order"
        ),
    )


class CaseFiredRule(db.Model):
    __tablename__ = "case_fired_rules"

    id = db.Column(db.Integer, primary_key=True)
    case_id = db.Column(
        db.Integer, db.ForeignKey("cases.id", ondelete="CASCADE"),
        nullable=False, index=True
    )
    recommendation_id = db.Column(
        db.Integer,
        db.ForeignKey("cases_recommendations.id", ondelete="CASCADE"),
        nullable=False, index=True
    )
    role_id = db.Column(
        db.Integer, db.ForeignKey("roles.id"), index=True
    )
    rule_code = db.Column(db.String(40))
    rule_name = db.Column(db.String(255))
    fired_order = db.Column(db.Integer, nullable=False)
    raw_rule_text = db.Column(db.Text, nullable=False)
    source = db.Column(
        db.String(80), nullable=False, default="legacy_explanation"
    )

    case = db.relationship("Case")
    recommendation = db.relationship(
        "CaseRecommendation", back_populates="fired_rules"
    )
    role = db.relationship("Role", back_populates="fired_rules")


# Temporary compatibility aliases.
# These aliases map to the new tables; they do not create old tables.
ExpertRule = Role
RecommendationHistory = Case
