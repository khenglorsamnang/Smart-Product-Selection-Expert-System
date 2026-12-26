from backend.app.models import User, Category, Product, Specification, ExpertRule, RecommendationHistory

models = [User, Category, Product, Specification, ExpertRule, RecommendationHistory]

print('\n=== REGISTERED MODELS ===')
for m in models:
    print(f'--- {m.__tablename__.upper()} ---')
    print([c.name for c in m.__table__.columns])
