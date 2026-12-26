from backend.app.expert_system.inference_engine import InferenceEngine


def recommend(products, rules, requirements):
    return InferenceEngine(products, rules).infer(requirements)
