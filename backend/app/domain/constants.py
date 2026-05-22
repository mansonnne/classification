INTEGER_FEATURE = "целочисленный"
ENUM_FEATURE = "перечислимый"

PROBABILITY_CLASSES = [
    "Очень низкая",
    "Низкая",
    "Средняя",
    "Высокая",
    "Очень высокая",
]

FEATURES = [
    {"name": "количество касаний", "feature_type": INTEGER_FEATURE},
    {"name": "скорость ответа", "feature_type": INTEGER_FEATURE},
    {"name": "уровень бюджета", "feature_type": ENUM_FEATURE},
    {"name": "статус ЛПР", "feature_type": ENUM_FEATURE},
    {"name": "количество возражений", "feature_type": INTEGER_FEATURE},
]

POSSIBLE_VALUES = {
    "количество касаний": [{"min_numeric": 1, "max_numeric": 20}],
    "скорость ответа": [{"min_numeric": 0, "max_numeric": 10080}],
    "уровень бюджета": [{"enum_value": "низкий"}, {"enum_value": "средний"}, {"enum_value": "высокий"}],
    "статус ЛПР": [{"enum_value": "да"}, {"enum_value": "нет"}],
    "количество возражений": [{"min_numeric": 0, "max_numeric": 10}],
}

CLASS_FEATURE_VALUES = {
    "Очень высокая": {
        "количество касаний": [{"min_numeric": 3, "max_numeric": 6}],
        "скорость ответа": [{"min_numeric": 0, "max_numeric": 60}],
        "уровень бюджета": [{"enum_value": "высокий"}],
        "статус ЛПР": [{"enum_value": "да"}],
        "количество возражений": [{"min_numeric": 0, "max_numeric": 2}],
    },
    "Высокая": {
        "количество касаний": [{"min_numeric": 6, "max_numeric": 12}],
        "скорость ответа": [{"min_numeric": 30, "max_numeric": 600}],
        "уровень бюджета": [{"enum_value": "средний"}, {"enum_value": "высокий"}],
        "статус ЛПР": [{"enum_value": "да"}],
        "количество возражений": [{"min_numeric": 1, "max_numeric": 4}],
    },
    "Средняя": {
        "количество касаний": [{"min_numeric": 5, "max_numeric": 12}],
        "скорость ответа": [{"min_numeric": 300, "max_numeric": 3000}],
        "уровень бюджета": [{"enum_value": "низкий"}, {"enum_value": "средний"}],
        "статус ЛПР": [{"enum_value": "да"}, {"enum_value": "нет"}],
        "количество возражений": [{"min_numeric": 2, "max_numeric": 7}],
    },
    "Низкая": {
        "количество касаний": [{"min_numeric": 2, "max_numeric": 6}],
        "скорость ответа": [{"min_numeric": 2000, "max_numeric": 8000}],
        "уровень бюджета": [{"enum_value": "низкий"}],
        "статус ЛПР": [{"enum_value": "нет"}],
        "количество возражений": [{"min_numeric": 5, "max_numeric": 9}],
    },
    "Очень низкая": {
        "количество касаний": [{"min_numeric": 1, "max_numeric": 2}],
        "скорость ответа": [{"min_numeric": 5000, "max_numeric": 10080}],
        "уровень бюджета": [{"enum_value": "низкий"}],
        "статус ЛПР": [{"enum_value": "нет"}],
        "количество возражений": [{"min_numeric": 8, "max_numeric": 10}],
    },
}
