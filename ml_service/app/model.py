import itertools

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from app.constants import CLASS_FEATURE_VALUES, CLASS_ORDER, ENUM_FEATURES, FEATURES, INTEGER_FEATURES


class ProbabilityClassModel:
    def __init__(self) -> None:
        self.pipeline: Pipeline | None = None
        self.accuracy: float | None = None

    def train(self) -> None:
        dataset = self._build_dataset()
        x = dataset[FEATURES]
        y = dataset["класс вероятности покупки"]

        x_train, x_test, y_train, y_test = train_test_split(
            x,
            y,
            test_size=0.2,
            random_state=42,
            stratify=y,
        )

        preprocessor = ColumnTransformer(
            transformers=[
                (
                    "целочисленные признаки",
                    Pipeline(
                        steps=[
                            ("imputer", SimpleImputer(strategy="median")),
                            ("scaler", StandardScaler()),
                        ]
                    ),
                    INTEGER_FEATURES,
                ),
                (
                    "перечислимые признаки",
                    Pipeline(
                        steps=[
                            ("imputer", SimpleImputer(strategy="most_frequent")),
                            ("encoder", OneHotEncoder(handle_unknown="ignore")),
                        ]
                    ),
                    ENUM_FEATURES,
                ),
            ]
        )
        classifier = RandomForestClassifier(
            n_estimators=300,
            max_depth=14,
            min_samples_split=4,
            min_samples_leaf=2,
            random_state=42,
        )
        self.pipeline = Pipeline(steps=[("preprocessor", preprocessor), ("classifier", classifier)])
        self.pipeline.fit(x_train, y_train)
        predictions = self.pipeline.predict(x_test)
        self.accuracy = float(accuracy_score(y_test, predictions))

    def choose(self, value_for_instance: dict[str, int | str], candidates: list[str]) -> tuple[str, float, list[dict]]:
        if self.pipeline is None:
            self.train()

        frame = pd.DataFrame([value_for_instance], columns=FEATURES)
        classifier = self.pipeline.named_steps["classifier"]
        classes = list(classifier.classes_)
        probabilities = self.pipeline.predict_proba(frame)[0]
        probability_by_class = {class_name: float(probabilities[classes.index(class_name)]) for class_name in classes}

        ranked = [
            {"класс_вероятности": class_name, "вероятность": probability_by_class.get(class_name, 0.0)}
            for class_name in candidates
        ]
        ranked.sort(key=lambda item: (item["вероятность"], CLASS_ORDER.index(item["класс_вероятности"])), reverse=True)
        best = ranked[0]
        return best["класс_вероятности"], best["вероятность"], ranked

    @staticmethod
    def _build_dataset() -> pd.DataFrame:
        rows: list[dict[str, int | str]] = []
        for class_name, rules in CLASS_FEATURE_VALUES.items():
            touches = _sample_range(rules["количество касаний"], max_points=8)
            response = _sample_range(rules["скорость ответа"], max_points=8)
            objections = _sample_range(rules["количество возражений"], max_points=8)
            budgets = rules["уровень бюджета"]
            decision_makers = rules["статус ЛПР"]

            for values in itertools.product(touches, response, budgets, decision_makers, objections):
                row = {
                    "количество касаний": values[0],
                    "скорость ответа": values[1],
                    "уровень бюджета": values[2],
                    "статус ЛПР": values[3],
                    "количество возражений": values[4],
                    "класс вероятности покупки": class_name,
                }
                if _highest_matching_class(row) == class_name:
                    rows.append(row)
        return pd.DataFrame(rows)


def _sample_range(interval: tuple[int, int], max_points: int) -> list[int]:
    start, end = interval
    if end - start + 1 <= max_points:
        return list(range(start, end + 1))
    step = (end - start) / (max_points - 1)
    return sorted({round(start + step * index) for index in range(max_points)})


def _highest_matching_class(row: dict[str, int | str]) -> str | None:
    candidates = [
        class_name
        for class_name, rules in CLASS_FEATURE_VALUES.items()
        if _row_matches_rules(row, rules)
    ]
    if not candidates:
        return None
    return max(candidates, key=CLASS_ORDER.index)


def _row_matches_rules(row: dict[str, int | str], rules: dict) -> bool:
    for feature in INTEGER_FEATURES:
        start, end = rules[feature]
        if not start <= row[feature] <= end:
            return False
    for feature in ENUM_FEATURES:
        if row[feature] not in rules[feature]:
            return False
    return True
