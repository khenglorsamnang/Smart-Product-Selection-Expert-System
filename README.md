# 🛍️ Smart Product Selection Expert System

### Intelligent Product Recommendation Using Python Flask

---

## 📌 Project Overview

**Smart Product Selection Expert System** is a web-based Expert System developed using Python and Flask.

The system helps users choose the most suitable products based on their budget, requirements, preferences, and product specifications.

It uses a Knowledge Base, Rule-Based Reasoning, and an Inference Engine to analyze user needs and generate intelligent product recommendations.

## 🎯 Project Objectives

- Analyze the user's available budget.
- Understand user requirements and preferences.
- Compare product specifications.
- Evaluate products using an expert scoring system.
- Recommend the most suitable products.
- Explain why a product is recommended.

## ✨ Main Features

| Feature | Description |
|---|---|
| Budget Analysis | Analyze available user budget |
| Requirement Analysis | Identify user needs |
| Product Comparison | Compare product specifications |
| Knowledge Base | Store product information and expert rules |
| Rule-Based Reasoning | Apply predefined expert rules |
| Inference Engine | Process facts and rules |
| Scoring System | Calculate product suitability scores |
| Recommendation Engine | Rank and recommend suitable products |

## 🧠 System Architecture

The system consists of the following modules:

1. User Interface
2. Requirement Analyzer
3. Budget Analyzer
4. Knowledge Base
5. Rule Engine
6. Inference Engine
7. Product Scoring Engine
8. Recommendation Engine

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main Programming Language |
| Flask | Backend Framework |
| HTML5 | Web Structure |
| CSS3 | UI Design |
| JavaScript | Frontend Interaction |
| Bootstrap | Responsive Design |
| JSON | Knowledge Base Storage |
| Pytest | Testing |
| Git & GitHub | Version Control |

## 📂 Project Structure

```text
Smart-Product-Selection-Expert-System/
│
├── app/
│   ├── __init__.py
│   ├── routes.py
│   ├── config.py
│   │
│   ├── core/
│   │   ├── inference_engine.py
│   │   ├── rule_engine.py
│   │   ├── recommendation_engine.py
│   │   └── scoring_engine.py
│   │
│   ├── knowledge_base/
│   │   ├── products.json
│   │   ├── rules.json
│   │   └── categories.json
│   │
│   ├── models/
│   │   └── product.py
│   │
│   ├── services/
│   │   ├── product_service.py
│   │   └── recommendation_service.py
│   │
│   ├── templates/
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── questionnaire.html
│   │   ├── recommendations.html
│   │   └── product_detail.html
│   │
│   └── static/
│       ├── css/
│       ├── js/
│       └── images/
│
├── data/
│   └── sample_products.json
│
├── tests/
│   ├── test_rules.py
│   ├── test_scoring.py
│   └── test_recommendation.py
│
├── docs/
│   ├── system_design.md
│   └── business_rules.md
│
├── .env.example
├── .gitignore
├── requirements.txt
├── run.py
└── README.md
```

## ⚙️ How the System Works

1. User enters their budget.
2. User selects a product category.
3. User provides their requirements.
4. System analyzes the budget and preferences.
5. Inference Engine applies expert rules.
6. Scoring Engine evaluates matching products.
7. Recommendation Engine ranks products.
8. System displays recommendations and explanations.

## 📊 Example: Laptop Recommendation

**User Requirements**

| Requirement | Value |
|---|---|
| Product | Laptop |
| Budget | $500 |
| Purpose | Programming |
| RAM | 16GB |
| Storage | 512GB SSD |
| CPU | Intel Core i5 / AMD Ryzen 5 |

**Expected Recommendation**

- CPU: Intel Core i5 or AMD Ryzen 5 or better
- RAM: 16GB
- Storage: 512GB SSD
- Price: Within $500 budget

The system evaluates available products and recommends the most suitable options.

*Note: This is an illustrative example, not a verified product listing.*

## 🧮 Product Scoring System

The system uses a weighted scoring model.

| Criteria | Weight |
|---|---:|
| Budget Match | 30% |
| CPU Performance | 25% |
| RAM | 20% |
| Storage | 15% |
| User Requirements | 10% |
| **Total** | **100%** |

Products exceeding the user's maximum budget are excluded from recommendations unless the user explicitly allows alternatives.

## 🚀 Installation Guide

### Prerequisites

- Python 3.10 or newer
- Git
- Visual Studio Code (recommended)

### Step 1: Clone Repository

```bash
git clone https://github.com/khenglorsamnang/Smart-Product-Selection-Expert-System.git
```

### Step 2: Open Project Folder

```bash
cd Smart-Product-Selection-Expert-System
```

### Step 3: Create Virtual Environment

```bash
python -m venv venv
```

### Step 4: Activate Virtual Environment

**Windows:**

```bash
venv\\Scripts\\activate
```

**Mac / Linux:**

```bash
source venv/bin/activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 6: Run Application

```bash
python run.py
```

Open your browser:

http://127.0.0.1:5000

## 🧩 Expert System Example

For a **$500 programming laptop**, submit:

- Category: Laptop
- Purpose: Programming
- Minimum RAM: 16GB
- Minimum Storage: 512GB SSD

The system excludes products above the budget, compares CPU, RAM, and storage, adds a weighted suitability score, and returns ranked recommendations with reasons.

## 📁 Main Source Modules

| Module | Responsibility |
|---|---|
| `app/routes.py` | Flask form and recommendation routes |
| `app/core/inference_engine.py` | Converts user facts into expert requirements |
| `app/core/rule_engine.py` | Loads purpose-based rules from JSON |
| `app/core/scoring_engine.py` | Scores RAM, storage, CPU, and budget |
| `app/core/recommendation_engine.py` | Filters and ranks products |
| `app/knowledge_base/` | Product data and expert rules |

## 🧪 Run Tests

```bash
pytest
```

## 🌿 GitHub Collaboration Workflow

### 1. Create a Feature Branch

```bash
git checkout -b feature/your-feature
```

### 2. Add Changes

```bash
git add .
```

### 3. Commit Changes

```bash
git commit -m "Add new feature"
```

### 4. Push to GitHub

```bash
git push origin feature/your-feature
```

### 5. Create Pull Request

Open GitHub and create a Pull Request to merge your changes into the main branch.

### Update Local Project

```bash
git checkout main
git pull origin main
```

## 👥 Team Responsibilities

| Member | Responsibilities |
|---|---|
| Member 1 | Backend Development |
| Member 2 | Knowledge Base & Expert Rules |
| Member 3 | Inference & Scoring Engine |
| Member 4 | Frontend Development |
| Member 5 | Testing & Documentation |

## 🔮 Future Improvements

- Support more product categories.
- Add real-time product prices.
- Add product image galleries.
- Improve recommendation accuracy.
- Add user accounts and recommendation history.
- Support AI-assisted product recommendations.

## 🎓 Project Information

| Item | Details |
|---|---|
| Project Name | Smart Product Selection Expert System |
| Project Type | Major Project |
| System Type | Rule-Based Expert System |
| Backend | Python Flask |
| Knowledge Base | JSON |
| Version | 1.0.0 |

## 📄 License

This project is developed for academic and educational purposes.

---

**Smart Product Selection Expert System**

*Helping users make smarter product decisions.*
