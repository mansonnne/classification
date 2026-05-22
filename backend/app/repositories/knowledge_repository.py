from sqlalchemy.orm import Session, joinedload

from app.models import ClassFeatureLink, ClassFeatureValue, Feature, FeaturePossibleValue, ProbabilityClass


class KnowledgeRepository:
    def __init__(self, db: Session):
        self.db = db

    def list_classes(self) -> list[ProbabilityClass]:
        return self.db.query(ProbabilityClass).order_by(ProbabilityClass.id).all()

    def get_class_by_name(self, name: str) -> ProbabilityClass | None:
        return self.db.query(ProbabilityClass).filter(ProbabilityClass.name == name).one_or_none()

    def get_class_by_id(self, class_id: int) -> ProbabilityClass | None:
        return self.db.get(ProbabilityClass, class_id)

    def create_class(self, name: str) -> ProbabilityClass:
        probability_class = ProbabilityClass(name=name)
        self.db.add(probability_class)
        self.db.commit()
        self.db.refresh(probability_class)
        return probability_class

    def delete_class(self, probability_class: ProbabilityClass) -> None:
        self.db.delete(probability_class)
        self.db.commit()

    def list_features(self) -> list[Feature]:
        return (
            self.db.query(Feature)
            .options(joinedload(Feature.possible_values))
            .order_by(Feature.id)
            .all()
        )

    def get_feature_by_name(self, name: str) -> Feature | None:
        return self.db.query(Feature).filter(Feature.name == name).one_or_none()

    def get_feature_by_id(self, feature_id: int) -> Feature | None:
        return self.db.get(Feature, feature_id)

    def create_feature(self, name: str, feature_type: str) -> Feature:
        feature = Feature(name=name, feature_type=feature_type)
        self.db.add(feature)
        self.db.commit()
        self.db.refresh(feature)
        return feature

    def delete_feature(self, feature: Feature) -> None:
        self.db.delete(feature)
        self.db.commit()

    def create_possible_value(
        self,
        feature: Feature,
        min_numeric: int | None,
        max_numeric: int | None,
        enum_value: str | None,
    ) -> FeaturePossibleValue:
        possible_value = FeaturePossibleValue(
            feature_id=feature.id,
            min_numeric=min_numeric,
            max_numeric=max_numeric,
            enum_value=enum_value,
        )
        self.db.add(possible_value)
        self.db.commit()
        self.db.refresh(possible_value)
        return possible_value

    def get_possible_value_by_id(self, possible_value_id: int) -> FeaturePossibleValue | None:
        return self.db.get(FeaturePossibleValue, possible_value_id)

    def delete_possible_value(self, possible_value: FeaturePossibleValue) -> None:
        self.db.delete(possible_value)
        self.db.commit()

    def list_class_feature_links(self) -> list[ClassFeatureLink]:
        return (
            self.db.query(ClassFeatureLink)
            .options(
                joinedload(ClassFeatureLink.probability_class),
                joinedload(ClassFeatureLink.feature),
                joinedload(ClassFeatureLink.values).joinedload(ClassFeatureValue.possible_value),
            )
            .order_by(ClassFeatureLink.id)
            .all()
        )

    def get_class_feature_link(self, probability_class: ProbabilityClass, feature: Feature) -> ClassFeatureLink | None:
        return (
            self.db.query(ClassFeatureLink)
            .filter(ClassFeatureLink.class_id == probability_class.id, ClassFeatureLink.feature_id == feature.id)
            .one_or_none()
        )

    def set_class_feature_description(self, probability_class: ProbabilityClass, features: list[Feature]) -> None:
        current_links = (
            self.db.query(ClassFeatureLink)
            .filter(ClassFeatureLink.class_id == probability_class.id)
            .all()
        )
        selected_feature_ids = {feature.id for feature in features}
        for link in current_links:
            if link.feature_id not in selected_feature_ids:
                self.db.delete(link)

        current_feature_ids = {link.feature_id for link in current_links}
        for feature in features:
            if feature.id not in current_feature_ids:
                self.db.add(ClassFeatureLink(class_id=probability_class.id, feature_id=feature.id))
        self.db.commit()

    def set_class_feature_values(
        self,
        probability_class: ProbabilityClass,
        feature: Feature,
        possible_values: list[FeaturePossibleValue],
    ) -> None:
        link = self.get_class_feature_link(probability_class, feature)
        if link is None:
            link = ClassFeatureLink(class_id=probability_class.id, feature_id=feature.id)
            self.db.add(link)
            self.db.flush()

        for value in list(link.values):
            self.db.delete(value)
        self.db.flush()

        for possible_value in possible_values:
            self.db.add(ClassFeatureValue(link_id=link.id, possible_value_id=possible_value.id))
        self.db.commit()

    def find_possible_value(
        self,
        feature: Feature,
        min_numeric: int | None,
        max_numeric: int | None,
        enum_value: str | None,
    ) -> FeaturePossibleValue | None:
        query = self.db.query(FeaturePossibleValue).filter(FeaturePossibleValue.feature_id == feature.id)
        if enum_value is not None:
            return query.filter(FeaturePossibleValue.enum_value == enum_value).one_or_none()
        return query.filter(
            FeaturePossibleValue.min_numeric == min_numeric,
            FeaturePossibleValue.max_numeric == max_numeric,
        ).one_or_none()
