PURPOSE_REQUIREMENTS = {
    "Laptop": {
        "Gaming": {"RAM": {"gte": 16, "unit": "GB"}, "GPU": {"contains": "dedicated"}},
        "Programming": {"RAM": {"gte": 16, "unit": "GB"}, "Storage": {"gte": 512, "unit": "GB"}},
        "Study": {"RAM": {"gte": 8, "unit": "GB"}, "Battery Life": {"gte": 8, "unit": "hours"}},
        "Office": {"RAM": {"gte": 8, "unit": "GB"}, "Storage": {"gte": 256, "unit": "GB"}},
        "Business": {"RAM": {"gte": 16, "unit": "GB"}, "Battery Life": {"gte": 10, "unit": "hours"}},
        "Entertainment": {"RAM": {"gte": 8, "unit": "GB"}, "Screen Size": {"gte": 15.6, "unit": "inch"}},
        "General Use": {"RAM": {"gte": 8, "unit": "GB"}},
    },
    "Smartphone": {
        "Gaming": {"RAM": {"gte": 8, "unit": "GB"}, "Battery Capacity": {"gte": 4500, "unit": "mAh"}},
        "Programming": {"RAM": {"gte": 8, "unit": "GB"}, "Storage": {"gte": 128, "unit": "GB"}},
        "Study": {"RAM": {"gte": 6, "unit": "GB"}, "Battery Capacity": {"gte": 4000, "unit": "mAh"}},
        "Office": {"RAM": {"gte": 6, "unit": "GB"}, "Storage": {"gte": 128, "unit": "GB"}},
        "Business": {"RAM": {"gte": 8, "unit": "GB"}, "Storage": {"gte": 128, "unit": "GB"}},
        "Entertainment": {"Screen Size": {"gte": 6.1, "unit": "inch"}, "Storage": {"gte": 128, "unit": "GB"}},
        "General Use": {"RAM": {"gte": 4, "unit": "GB"}},
    },
    "Headphones": {
        "Gaming": {"Microphone": {"equals": "Yes"}, "Connection": {"contains": "Wireless"}},
        "Office": {"Microphone": {"equals": "Yes"}, "Noise Cancellation": {"equals": "Yes"}},
        "Study": {"Noise Cancellation": {"equals": "Yes"}},
        "Programming": {"Noise Cancellation": {"equals": "Yes"}},
        "Business": {"Microphone": {"equals": "Yes"}, "Noise Cancellation": {"equals": "Yes"}},
        "Entertainment": {"Sound Quality": {"contains": "Premium"}},
        "General Use": {"Microphone": {"equals": "Yes"}},
    },
}


def purpose_requirements(category_name, purpose):
    return PURPOSE_REQUIREMENTS.get(category_name, {}).get(purpose, {})
