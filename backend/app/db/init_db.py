from sqlalchemy.orm import Session

from app.domain.constants import CLASS_FEATURE_VALUES, FEATURES, POSSIBLE_VALUES, PROBABILITY_CLASSES
from app.models import ClassFeatureLink, ClassFeatureValue, Feature, FeaturePossibleValue, ProbabilityClass


def init_db(db: Session) -> None:
    if db.query(ProbabilityClass).count() > 0:
        return

    classes = {name: ProbabilityClass(name=name) for name in PROBABILITY_CLASSES}
    features = {item["name"]: Feature(name=item["name"], feature_type=item["feature_type"]) for item in FEATURES}
    db.add_all([*classes.values(), *features.values()])
    db.flush()

    possible_values: dict[tuple[str, tuple[int | str, ...]], FeaturePossibleValue] = {}
    for feature_name, values in POSSIBLE_VALUES.items():
        for value in values:
            possible_value = FeaturePossibleValue(feature_id=features[feature_name].id, **value)
            db.add(possible_value)
            db.flush()
            possible_values[(feature_name, _value_key(value))] = possible_value

    for class_name, feature_values in CLASS_FEATURE_VALUES.items():
        for feature_name, values in feature_values.items():
            link = ClassFeatureLink(
                class_id=classes[class_name].id,
                feature_id=features[feature_name].id,
            )
            db.add(link)
            db.flush()
            for value in values:
                value_for_class = possible_values.get((feature_name, _value_key(value)))
                if value_for_class is None:
                    value_for_class = FeaturePossibleValue(feature_id=features[feature_name].id, **value)
                    db.add(value_for_class)
                    db.flush()
                    possible_values[(feature_name, _value_key(value))] = value_for_class
                db.add(ClassFeatureValue(link_id=link.id, possible_value_id=value_for_class.id))

    db.commit()


def _value_key(value: dict[str, int | str]) -> tuple[int | str, ...]:
    if "enum_value" in value:
        return (str(value["enum_value"]),)
    return (int(value["min_numeric"]), int(value["max_numeric"]))
