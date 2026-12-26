
from __future__ import annotations

import json
import sqlite3
import sys
from pathlib import Path
from datetime import datetime


# ============================================================
# PATHS
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]
INSTANCE_DIR = PROJECT_ROOT / "backend" / "instance"
DATA_DIR = PROJECT_ROOT / "backend" / "data"

SOURCE_DB = INSTANCE_DIR / "sps_es.db"
TARGET_DB = INSTANCE_DIR / "SSPXS.db"

JSON_FILES = {
    "categories": DATA_DIR / "categories.json",
    "products": DATA_DIR / "products.json",
    "knowledges": DATA_DIR / "knowledges.json",
    "roles": DATA_DIR / "roles.json",
    "cases": DATA_DIR / "cases.json",
}

EXPECTED_COUNTS = {
    "categories": 3,
    "products": 11,
    "specifications": 66,
    "knowledges": 21,
    "roles": 21,
    "cases": 13,
    "cases_recommendations": 21,
    "case_fired_rules": 46,
    "users": 2,
}


# ============================================================
# HELPERS
# ============================================================

def load_json(path: Path):
    if not path.is_file():
        raise FileNotFoundError(f"Missing JSON file: {path}")

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def json_text(value):
    return json.dumps(
        value,
        ensure_ascii=False,
        separators=(",", ":"),
    )


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def table_count(conn, table):
    return conn.execute(
        f'SELECT COUNT(*) FROM "{table}"'
    ).fetchone()[0]


def parse_datetime(value):
    if not value:
        return None

    if isinstance(value, datetime):
        return value.isoformat(sep=" ")

    return str(value)


# ============================================================
# SCHEMA
# ============================================================

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    name VARCHAR(80) NOT NULL UNIQUE,
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL
);

CREATE INDEX ix_categories_name ON categories(name);


CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    category_id INTEGER NOT NULL,
    name VARCHAR(160) NOT NULL,
    brand VARCHAR(80) NOT NULL,
    price FLOAT NOT NULL,
    image_url VARCHAR(255),
    description TEXT,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE INDEX ix_products_category_id ON products(category_id);
CREATE INDEX ix_products_name ON products(name);
CREATE INDEX ix_products_brand ON products(brand);


CREATE TABLE specifications (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL,
    spec_name VARCHAR(100) NOT NULL,
    spec_value VARCHAR(255),
    numeric_value FLOAT,
    unit VARCHAR(30),
    FOREIGN KEY (product_id) REFERENCES products(id),
    UNIQUE(product_id, spec_name)
);

CREATE INDEX ix_specifications_product_id
ON specifications(product_id);


CREATE TABLE knowledges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL,
    purpose VARCHAR(80) NOT NULL,
    requirements JSON NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME,
    updated_at DATETIME,
    FOREIGN KEY (category_id) REFERENCES categories(id),
    UNIQUE(category_id, purpose)
);

CREATE INDEX ix_knowledges_category_id
ON knowledges(category_id);


CREATE TABLE roles (
    id INTEGER PRIMARY KEY,
    category_id INTEGER NOT NULL,
    rule_code VARCHAR(40) NOT NULL UNIQUE,
    rule_name VARCHAR(120) NOT NULL,
    purpose VARCHAR(80),
    condition_config JSON NOT NULL,
    conclusion VARCHAR(255) NOT NULL,
    weight INTEGER NOT NULL,
    priority INTEGER NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT 1,
    created_at DATETIME NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE INDEX ix_roles_category_id ON roles(category_id);
CREATE INDEX ix_roles_purpose ON roles(purpose);


CREATE TABLE cases (
    id INTEGER PRIMARY KEY,
    category_id INTEGER NOT NULL,
    budget_min FLOAT,
    budget_max FLOAT NOT NULL,
    purpose VARCHAR(80) NOT NULL,
    preferred_brand VARCHAR(80),
    result_data JSON NOT NULL,
    created_at DATETIME NOT NULL,
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE INDEX ix_cases_category_id ON cases(category_id);
CREATE INDEX ix_cases_created_at ON cases(created_at);


CREATE TABLE cases_recommendations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    product_name_snapshot VARCHAR(160) NOT NULL,
    brand_snapshot VARCHAR(80) NOT NULL,
    price_snapshot FLOAT NOT NULL,
    score FLOAT NOT NULL,
    status VARCHAR(40) NOT NULL,
    explanation JSON NOT NULL,
    recommendation_order INTEGER NOT NULL,
    FOREIGN KEY (case_id) REFERENCES cases(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id),
    UNIQUE(case_id, recommendation_order)
);

CREATE INDEX ix_cases_recommendations_case_id
ON cases_recommendations(case_id);

CREATE INDEX ix_cases_recommendations_product_id
ON cases_recommendations(product_id);


CREATE TABLE case_fired_rules (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    case_id INTEGER NOT NULL,
    recommendation_id INTEGER NOT NULL,
    role_id INTEGER,
    rule_code VARCHAR(40),
    rule_name VARCHAR(255),
    fired_order INTEGER NOT NULL,
    raw_rule_text TEXT NOT NULL,
    source VARCHAR(80) NOT NULL DEFAULT 'legacy_explanation',
    FOREIGN KEY (case_id) REFERENCES cases(id) ON DELETE CASCADE,
    FOREIGN KEY (recommendation_id)
        REFERENCES cases_recommendations(id) ON DELETE CASCADE,
    FOREIGN KEY (role_id) REFERENCES roles(id)
);

CREATE INDEX ix_case_fired_rules_case_id
ON case_fired_rules(case_id);

CREATE INDEX ix_case_fired_rules_recommendation_id
ON case_fired_rules(recommendation_id);

CREATE INDEX ix_case_fired_rules_role_id
ON case_fired_rules(role_id);


CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    email VARCHAR(120) NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL,
    created_at DATETIME NOT NULL
);

CREATE INDEX ix_users_username ON users(username);
"""


# ============================================================
# MIGRATION
# ============================================================

def migrate():
    print("=" * 65)
    print("SPS_ES DATABASE MIGRATION")
    print("=" * 65)

    # Never overwrite source or target.
    require(SOURCE_DB.is_file(), f"Source database not found: {SOURCE_DB}")
    require(not TARGET_DB.exists(), f"Target already exists: {TARGET_DB}")

    # Load and validate JSON before creating target.
    categories = load_json(JSON_FILES["categories"])
    products = load_json(JSON_FILES["products"])
    knowledge_data = load_json(JSON_FILES["knowledges"])
    roles = load_json(JSON_FILES["roles"])
    cases = load_json(JSON_FILES["cases"])

    require(len(categories) == 3, "Unexpected category count")
    require(len(products) == 11, "Unexpected product count")
    require(len(roles) == 21, "Unexpected role count")
    require(len(cases) == 13, "Unexpected case count")

    category_id_by_name = {
        item["name"]: item["id"] for item in categories
    }

    require(
        len(category_id_by_name) == len(categories),
        "Duplicate category names",
    )

    # Read source DB in read-only mode.
    source_uri = SOURCE_DB.resolve().as_uri() + "?mode=ro"
    source = sqlite3.connect(source_uri, uri=True)
    source.row_factory = sqlite3.Row

    target = None
    success = False

    try:
        source_integrity = source.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        require(source_integrity == "ok", "Source database integrity failed")

        source_fk_errors = source.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        require(not source_fk_errors, "Source database has FK errors")

        # Read supporting records from original database.
        specifications = source.execute(
            "SELECT * FROM specifications ORDER BY id"
        ).fetchall()

        users = source.execute(
            "SELECT * FROM users ORDER BY id"
        ).fetchall()

        require(len(specifications) == 66, "Unexpected specification count")
        require(len(users) == 2, "Unexpected user count")

        # Create new DB exclusively.
        target = sqlite3.connect(TARGET_DB)
        target.row_factory = sqlite3.Row
        target.execute("PRAGMA foreign_keys = ON")
        target.execute("BEGIN IMMEDIATE")

        target.executescript(SCHEMA)

        # Categories.
        for item in categories:
            target.execute(
                """
                INSERT INTO categories
                (id, name, description, is_active, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    item["id"],
                    item["name"],
                    item.get("description"),
                    item.get("is_active", 1),
                    parse_datetime(item.get("created_at")),
                ),
            )

        # Products.
        for item in products:
            target.execute(
                """
                INSERT INTO products
                (id, category_id, name, brand, price, image_url,
                 description, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["id"],
                    item["category_id"],
                    item["name"],
                    item["brand"],
                    item["price"],
                    item.get("image_url"),
                    item.get("description"),
                    item.get("is_active", 1),
                    parse_datetime(item.get("created_at")),
                    parse_datetime(item.get("updated_at")),
                ),
            )

        # Specifications.
        for item in specifications:
            target.execute(
                """
                INSERT INTO specifications
                (id, product_id, spec_name, spec_value, numeric_value, unit)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                tuple(item),
            )
                # Users.
        for item in users:
            target.execute(
                """
                INSERT INTO users
                (id, username, email, password_hash, role, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    item["id"],
                    item["username"],
                    item["email"],
                    item["password_hash"],
                    item["role"],
                    parse_datetime(item["created_at"]),
                ),
            )

        # Knowledge Base: category -> purpose -> requirements.
        knowledge_id = 1

        for category_name, purposes in knowledge_data.items():
            require(
                category_name in category_id_by_name,
                f"Unknown knowledge category: {category_name}",
            )

            category_id = category_id_by_name[category_name]

            for purpose, requirements in purposes.items():
                target.execute(
                    """
                    INSERT INTO knowledges
                    (id, category_id, purpose, requirements, is_active)
                    VALUES (?, ?, ?, ?, 1)
                    """,
                    (
                        knowledge_id,
                        category_id,
                        purpose,
                        json_text(requirements),
                    ),
                )
                knowledge_id += 1

        # Roles.
        for item in roles:
            target.execute(
                """
                INSERT INTO roles
                (id, category_id, rule_code, rule_name, purpose,
                 condition_config, conclusion, weight, priority,
                 is_active, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["id"],
                    item["category_id"],
                    item["rule_code"],
                    item["rule_name"],
                    item.get("purpose"),
                    json_text(item["condition_config"]),
                    item["conclusion"],
                    item["weight"],
                    item["priority"],
                    item.get("is_active", 1),
                    parse_datetime(item.get("created_at")),
                ),
            )

        # Cases preserve their complete original JSON snapshot.
        for item in cases:
            target.execute(
                """
                INSERT INTO cases
                (id, category_id, budget_min, budget_max, purpose,
                 preferred_brand, result_data, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    item["id"],
                    item["category_id"],
                    item.get("budget_min"),
                    item["budget_max"],
                    item["purpose"],
                    item.get("preferred_brand"),
                    json_text(item.get("result_data") or {}),
                    parse_datetime(item.get("created_at")),
                ),
            )

        # Lookup Role by exact rule code.
        role_by_code = {
            item["rule_code"]: item for item in roles
        }

        recommendation_id_by_case_order = {}
        recommendation_count = 0
        fired_count = 0

        # Only actual detailed recommendations are normalized.
        for case in cases:
            result_data = case.get("result_data") or {}
            results = result_data.get("results") or []

            for order, result in enumerate(results, start=1):
                product_id = result["product_id"]

                target.execute(
                    """
                    INSERT INTO cases_recommendations
                    (case_id, product_id, product_name_snapshot,
                     brand_snapshot, price_snapshot, score, status,
                     explanation, recommendation_order)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        case["id"],
                        product_id,
                        result["name"],
                        result["brand"],
                        result["price"],
                        result["score"],
                        result["status"],
                        json_text(result.get("explanation") or {}),
                        order,
                    ),
                )

                recommendation_id = target.execute(
                    "SELECT last_insert_rowid()"
                ).fetchone()[0]

                recommendation_id_by_case_order[
                    (case["id"], order)
                ] = recommendation_id

                recommendation_count += 1

                activated_rules = (
                    result.get("explanation") or {}
                ).get("activated_rules") or []

                for fired_order, raw_text in enumerate(
                    activated_rules, start=1
                ):
                    # Match only exact rule codes.
                    role = role_by_code.get(
                        raw_text.split(":", 1)[0].strip()
                    )

                    if role:
                        role_id = role["id"]
                        rule_code = role["rule_code"]
                        rule_name = role["rule_name"]
                    else:
                        role_id = None
                        rule_code = None
                        rule_name = None

                    target.execute(
                        """
                        INSERT INTO case_fired_rules
                        (case_id, recommendation_id, role_id,
                         rule_code, rule_name, fired_order,
                         raw_rule_text, source)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            case["id"],
                            recommendation_id,
                            role_id,
                            rule_code,
                            rule_name,
                            fired_order,
                            raw_text,
                            "legacy_explanation",
                        ),
                    )

                    fired_count += 1

        # Verify expected migration totals.
        for table, expected in EXPECTED_COUNTS.items():
            actual = table_count(target, table)
            print(f"{table}: {actual} / {expected}")
            require(
                actual == expected,
                f"Count mismatch for {table}: {actual} != {expected}",
            )

        require(
            recommendation_count == 21,
            "Recommendation migration count mismatch",
        )

        require(
            fired_count == 46,
            "Fired-rule migration count mismatch",
        )

        # Verify FK integrity.
        fk_errors = target.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        require(not fk_errors, f"Foreign key errors: {fk_errors}")

        # Verify SQLite integrity.
        integrity = target.execute(
            "PRAGMA integrity_check"
        ).fetchone()[0]

        require(integrity == "ok", f"Target integrity failed: {integrity}")

        # Verify 25 unmatched rules are preserved as raw text.
        unmatched = target.execute(
            """
            SELECT COUNT(*)
            FROM case_fired_rules
            WHERE role_id IS NULL
            """
        ).fetchone()[0]

        require(
            unmatched == 25,
            f"Expected 25 unmatched raw rules, got {unmatched}",
        )

        target.commit()
        success = True

        print("\n" + "=" * 65)
        print("MIGRATION SUCCESS")
        print("Target:", TARGET_DB)
        print("Integrity:", integrity)
        print("Foreign keys: OK")
        print("Recommendations:", recommendation_count)
        print("Fired rules:", fired_count)
        print("Unmatched raw rules:", unmatched)
        print("=" * 65)

    except Exception:
        if target:
            target.rollback()
        raise

    finally:
        source.close()
        if target:
            target.close()

        # Remove only newly created target after failed migration.
        if not success and TARGET_DB.exists():
            TARGET_DB.unlink()


if __name__ == "__main__":
    try:
        migrate()
    except Exception as exc:
        print("\nMIGRATION FAILED")
        print(type(exc).__name__ + ":", exc)
        sys.exit(1)
