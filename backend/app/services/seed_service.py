from werkzeug.security import generate_password_hash

from backend.app.extensions import db
from backend.app.models import Category, Product, Specification, Role, User


def ensure_category(name, description):
    category = Category.query.filter_by(name=name).first()
    if not category:
        category = Category(name=name, description=description)
        db.session.add(category)
        db.session.flush()
    return category


def ensure_product(category, name, brand, price, description, specs):
    product = Product.query.filter_by(category_id=category.id, name=name).first()
    if not product:
        product = Product(
            category_id=category.id,
            name=name,
            brand=brand,
            price=price,
            description=description,
            image_url="/static/images/placeholder.svg",
        )
        db.session.add(product)
        db.session.flush()
    for spec_name, spec_value, numeric_value, unit in specs:
        spec = Specification.query.filter_by(product_id=product.id, spec_name=spec_name).first()
        if not spec:
            db.session.add(Specification(
                product_id=product.id,
                spec_name=spec_name,
                spec_value=spec_value,
                numeric_value=numeric_value,
                unit=unit,
            ))


def ensure_rule(category, code, name, purpose, config, conclusion, weight, priority):
    rule = Role.query.filter_by(rule_code=code).first()
    if not rule:
        db.session.add(Role(
            category_id=category.id,
            rule_code=code,
            rule_name=name,
            purpose=purpose,
            condition_config=config,
            conclusion=conclusion,
            weight=weight,
            priority=priority,
        ))


def seed_database(app):
    laptop = ensure_category("Laptop", "Portable computers for study, work, development, and gaming.")
    smartphone = ensure_category("Smartphone", "Mobile phones for communication, productivity, and entertainment.")
    headphones = ensure_category("Headphones", "Wired and wireless audio products.")

    ensure_product(laptop, "DemoBook Air 14", "DemoTech", 899, "Demonstration ultraportable laptop.", [
        ("CPU", "Intel Core i5-1335U", None, ""),
        ("RAM", "16 GB", 16, "GB"),
        ("Storage", "512 GB SSD", 512, "GB"),
        ("GPU", "Integrated Intel Iris Xe", None, ""),
        ("Screen Size", "14 inch", 14, "inch"),
        ("Battery Life", "12 hours", 12, "hours"),
    ])
    ensure_product(laptop, "DemoForge Gaming 15", "DemoForge", 1299, "Demonstration gaming laptop.", [
        ("CPU", "AMD Ryzen 7 7840HS", None, ""),
        ("RAM", "32 GB", 32, "GB"),
        ("Storage", "1 TB SSD", 1024, "GB"),
        ("GPU", "Dedicated NVIDIA RTX 4060", None, ""),
        ("Screen Size", "15.6 inch", 15.6, "inch"),
        ("Battery Life", "8 hours", 8, "hours"),
    ])
    ensure_product(laptop, "DemoOffice 13", "Northstar", 749, "Demonstration compact office laptop.", [
        ("CPU", "Intel Core i5-1240P", None, ""),
        ("RAM", "8 GB", 8, "GB"),
        ("Storage", "256 GB SSD", 256, "GB"),
        ("GPU", "Integrated Intel Iris Xe", None, ""),
        ("Screen Size", "13.3 inch", 13.3, "inch"),
        ("Battery Life", "10 hours", 10, "hours"),
    ])

    ensure_product(smartphone, "Nova 8X", "Nova", 549, "Demonstration all-purpose smartphone.", [
        ("RAM", "8 GB", 8, "GB"),
        ("Storage", "128 GB", 128, "GB"),
        ("Battery Capacity", "5000 mAh", 5000, "mAh"),
        ("Camera", "50 MP triple camera", 50, "MP"),
        ("Screen Size", "6.5 inch", 6.5, "inch"),
        ("Processor", "Octa-core 3.2 GHz", 3.2, "GHz"),
    ])
    ensure_product(smartphone, "Nova Lite", "Nova", 349, "Demonstration budget smartphone.", [
        ("RAM", "6 GB", 6, "GB"),
        ("Storage", "128 GB", 128, "GB"),
        ("Battery Capacity", "4500 mAh", 4500, "mAh"),
        ("Camera", "48 MP dual camera", 48, "MP"),
        ("Screen Size", "6.1 inch", 6.1, "inch"),
        ("Processor", "Octa-core 2.4 GHz", 2.4, "GHz"),
    ])
    ensure_product(smartphone, "North One", "Northstar", 699, "Demonstration premium smartphone.", [
        ("RAM", "12 GB", 12, "GB"),
        ("Storage", "256 GB", 256, "GB"),
        ("Battery Capacity", "4700 mAh", 4700, "mAh"),
        ("Camera", "108 MP triple camera", 108, "MP"),
        ("Screen Size", "6.7 inch", 6.7, "inch"),
        ("Processor", "Octa-core 3.4 GHz", 3.4, "GHz"),
    ])

    ensure_product(headphones, "Quiet Studio", "Aural", 179, "Demonstration noise-cancelling headphones.", [
        ("Type", "Over-ear", None, ""),
        ("Connection", "Wireless Bluetooth", None, ""),
        ("Battery Life", "40 hours", 40, "hours"),
        ("Noise Cancellation", "Yes", None, ""),
        ("Microphone", "Yes", None, ""),
        ("Sound Quality", "Premium balanced", None, ""),
    ])
    ensure_product(headphones, "GameLink Pro", "Vector", 129, "Demonstration gaming headset.", [
        ("Type", "Over-ear", None, ""),
        ("Connection", "Wireless 2.4 GHz", None, ""),
        ("Battery Life", "30 hours", 30, "hours"),
        ("Noise Cancellation", "No", None, ""),
        ("Microphone", "Yes", None, ""),
        ("Sound Quality", "Gaming clear", None, ""),
    ])
    ensure_product(headphones, "Daily Beats", "Aural", 69, "Demonstration everyday headphones.", [
        ("Type", "On-ear", None, ""),
        ("Connection", "Wired", None, ""),
        ("Battery Life", "N/A", None, ""),
        ("Noise Cancellation", "No", None, ""),
        ("Microphone", "Yes", None, ""),
        ("Sound Quality", "Standard", None, ""),
    ])

    for category in (laptop, smartphone, headphones):
        for purpose in ("Study", "Office", "Programming", "Gaming", "Business", "Entertainment", "General Use"):
            ensure_rule(
                category,
                f"{category.name[:3].upper()}-{purpose.upper().replace(' ', '-')}",
                f"{purpose} suitability rule",
                purpose,
                {"purpose": purpose},
                f"Recommend products suitable for {purpose}",
                30,
                100,
            )

    username = app.config["DEMO_ADMIN_USERNAME"]
    user = User.query.filter_by(username=username).first()
    if not user:
        db.session.add(User(
            username=username,
            email=f"{username}@example.local",
            password_hash=generate_password_hash(app.config["DEMO_ADMIN_PASSWORD"]),
            role="admin",
        ))
    db.session.commit()
