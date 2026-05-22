from fastapi import HTTPException

from app.domain.constants import ENUM_FEATURE, FEATURES, INTEGER_FEATURE, PROBABILITY_CLASSES
from app.models import ClassFeatureLink, Feature, FeaturePossibleValue
from app.repositories.knowledge_repository import KnowledgeRepository
from app.schemas.knowledge import (
    ClassFeatureDescriptionUpdateSchema,
    ClassFeatureDescriptionSchema,
    ClassFeatureValueUpdateSchema,
    ClassFeatureValueSchema,
    FeatureCreateSchema,
    FeatureSchema,
    IntegrityCheckResultSchema,
    KnowledgeBaseSchema,
    PossibleValueSchema,
    PossibleValueCreateSchema,
    ProbabilityClassCreateSchema,
    ProbabilityClassSchema,
)


class KnowledgeService:
    def __init__(self, repository: KnowledgeRepository):
        self.repository = repository

    def get_knowledge_base(self) -> KnowledgeBaseSchema:
        classes = self.repository.list_classes()
        features = self.repository.list_features()
        links = self.repository.list_class_feature_links()

        return KnowledgeBaseSchema(
            классы_вероятности=[
                ProbabilityClassSchema(идентификатор=item.id, название=item.name) for item in classes
            ],
            признаки=[self._feature_schema(item) for item in features],
            описание_признаков_класса=self._class_descriptions(links),
            значение_для_класса=self._class_values(links),
        )

    def check_integrity(self) -> IntegrityCheckResultSchema:
        errors: list[str] = []
        classes = self.repository.list_classes()
        features = self.repository.list_features()
        links = self.repository.list_class_feature_links()

        if not classes:
            errors.append("Не заданы классы вероятности покупки.")
        if not features:
            errors.append("Не определены признаки.")

        for feature in features:
            if not feature.possible_values:
                errors.append(f"Для признака «{feature.name}» не заданы возможные значения.")

        links_by_class = {probability_class.name: [] for probability_class in classes}
        for link in links:
            links_by_class.setdefault(link.probability_class.name, []).append(link)

        for probability_class in classes:
            class_links = links_by_class.get(probability_class.name, [])
            if not class_links:
                errors.append(f"Для класса вероятности «{probability_class.name}» не сформировано описание признаков класса.")
            for link in class_links:
                if not link.values:
                    errors.append(
                        f"Для класса вероятности «{probability_class.name}» и признака «{link.feature.name}» "
                        "не указано значение для класса."
                    )

        return IntegrityCheckResultSchema(база_знаний_полна=not errors, ошибки=errors)

    def get_links(self) -> list[ClassFeatureLink]:
        return self.repository.list_class_feature_links()

    def create_class(self, payload: ProbabilityClassCreateSchema) -> ProbabilityClassSchema:
        name = payload.название
        if self.repository.get_class_by_name(name):
            raise HTTPException(status_code=409, detail="Класс вероятности с таким названием уже задан.")
        item = self.repository.create_class(name)
        return ProbabilityClassSchema(идентификатор=item.id, название=item.name)

    def delete_class(self, class_id: int) -> None:
        item = self.repository.get_class_by_id(class_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Класс вероятности не найден.")
        self.repository.delete_class(item)

    def create_feature(self, payload: FeatureCreateSchema) -> FeatureSchema:
        name = payload.название
        if payload.тип_признака not in {INTEGER_FEATURE, ENUM_FEATURE}:
            raise HTTPException(status_code=422, detail="Тип признака должен быть целочисленный или перечислимый.")
        if self.repository.get_feature_by_name(name):
            raise HTTPException(status_code=409, detail="Признак с таким названием уже задан.")
        item = self.repository.create_feature(name, payload.тип_признака)
        return self._feature_schema(item)

    def delete_feature(self, feature_id: int) -> None:
        item = self.repository.get_feature_by_id(feature_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Признак не найден.")
        self.repository.delete_feature(item)

    def create_possible_value(self, payload: PossibleValueCreateSchema) -> PossibleValueSchema:
        feature = self.repository.get_feature_by_name(payload.признак)
        if feature is None:
            raise HTTPException(status_code=404, detail="Признак не найден.")
        self._validate_possible_value_for_feature(
            feature,
            payload.минимум_числовой,
            payload.максимум_числовой,
            payload.перечислимое_значение,
        )
        existing = self.repository.find_possible_value(
            feature,
            payload.минимум_числовой,
            payload.максимум_числовой,
            payload.перечислимое_значение,
        )
        if existing:
            raise HTTPException(status_code=409, detail="Такое возможное значение для признака уже задано.")
        item = self.repository.create_possible_value(
            feature,
            payload.минимум_числовой,
            payload.максимум_числовой,
            payload.перечислимое_значение,
        )
        return self._possible_value_schema(item)

    def delete_possible_value(self, possible_value_id: int) -> None:
        item = self.repository.get_possible_value_by_id(possible_value_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Возможное значение не найдено.")
        self.repository.delete_possible_value(item)

    def set_class_feature_description(self, payload: ClassFeatureDescriptionUpdateSchema) -> None:
        probability_class = self.repository.get_class_by_name(payload.класс_вероятности)
        if probability_class is None:
            raise HTTPException(status_code=404, detail="Класс вероятности не найден.")
        features: list[Feature] = []
        for feature_name in payload.признаки:
            feature = self.repository.get_feature_by_name(feature_name)
            if feature is None:
                raise HTTPException(status_code=404, detail=f"Признак «{feature_name}» не найден.")
            features.append(feature)
        self.repository.set_class_feature_description(probability_class, features)

    def set_class_feature_values(self, payload: ClassFeatureValueUpdateSchema) -> None:
        probability_class = self.repository.get_class_by_name(payload.класс_вероятности)
        if probability_class is None:
            raise HTTPException(status_code=404, detail="Класс вероятности не найден.")
        feature = self.repository.get_feature_by_name(payload.признак)
        if feature is None:
            raise HTTPException(status_code=404, detail="Признак не найден.")
        link = self.repository.get_class_feature_link(probability_class, feature)
        if link is None:
            raise HTTPException(
                status_code=422,
                detail="Признак должен входить в описание признаков класса перед заданием значения для класса.",
            )

        possible_values: list[FeaturePossibleValue] = []
        for value in payload.значения:
            self._validate_possible_value_for_feature(
                feature,
                value.минимум_числовой,
                value.максимум_числовой,
                value.перечислимое_значение,
            )
            if not self._value_is_inside_feature_possible_values(feature, value):
                raise HTTPException(
                    status_code=422,
                    detail="Значение для класса должно быть подмножеством множества возможных значений признака.",
                )
            possible_value = self.repository.find_possible_value(
                feature,
                value.минимум_числовой,
                value.максимум_числовой,
                value.перечислимое_значение,
            )
            if possible_value is None:
                raise HTTPException(
                    status_code=422,
                    detail="Значение для класса должно быть выбрано из множества возможных значений признака.",
            )
            possible_values.append(possible_value)

        if feature.feature_type == INTEGER_FEATURE and len(possible_values) > 1:
            raise HTTPException(
                status_code=422,
                detail="Для целочисленного признака класса может быть задан только один допустимый интервал значений.",
            )

        self.repository.set_class_feature_values(probability_class, feature, possible_values)

    @staticmethod
    def _feature_schema(feature: Feature) -> FeatureSchema:
        return FeatureSchema(
            идентификатор=feature.id,
            название=feature.name,
            тип_признака=feature.feature_type,
            возможные_значения=[
                KnowledgeService._possible_value_schema(item)
                for item in sorted(feature.possible_values, key=KnowledgeService._possible_value_sort_key)
            ],
        )

    @staticmethod
    def _possible_value_schema(value: FeaturePossibleValue) -> PossibleValueSchema:
        return PossibleValueSchema(
            идентификатор=value.id,
            минимум_числовой=value.min_numeric,
            максимум_числовой=value.max_numeric,
            перечислимое_значение=value.enum_value,
        )

    @staticmethod
    def _class_descriptions(links: list[ClassFeatureLink]) -> list[ClassFeatureDescriptionSchema]:
        grouped: dict[str, list[str]] = {}
        for link in links:
            grouped.setdefault(link.probability_class.name, []).append(link.feature.name)
        return [
            ClassFeatureDescriptionSchema(
                класс_вероятности=class_name,
                признаки=sorted(features, key=KnowledgeService._feature_sort_key),
            )
            for class_name, features in sorted(grouped.items(), key=lambda item: KnowledgeService._class_sort_key(item[0]))
        ]

    @staticmethod
    def _class_values(links: list[ClassFeatureLink]) -> list[ClassFeatureValueSchema]:
        result: list[ClassFeatureValueSchema] = []
        for link in sorted(
            links,
            key=lambda item: (
                KnowledgeService._class_sort_key(item.probability_class.name),
                KnowledgeService._feature_sort_key(item.feature.name),
            ),
        ):
            result.append(
                ClassFeatureValueSchema(
                    класс_вероятности=link.probability_class.name,
                    признак=link.feature.name,
                    значения=[
                        KnowledgeService._possible_value_schema(item)
                        for item in sorted(
                            [item.possible_value for item in link.values],
                            key=KnowledgeService._possible_value_sort_key,
                        )
                    ],
                )
            )
        return result

    @staticmethod
    def _validate_possible_value_for_feature(
        feature: Feature,
        min_numeric: int | None,
        max_numeric: int | None,
        enum_value: str | None,
    ) -> None:
        if feature.feature_type == INTEGER_FEATURE and enum_value is not None:
            raise HTTPException(status_code=422, detail="Для целочисленного признака задаётся целочисленный интервал.")
        if feature.feature_type == INTEGER_FEATURE and (min_numeric is None or max_numeric is None):
            raise HTTPException(status_code=422, detail="Для целочисленного признака необходимо задать минимум и максимум.")
        if feature.feature_type == ENUM_FEATURE and (min_numeric is not None or max_numeric is not None):
            raise HTTPException(status_code=422, detail="Для перечислимого признака задаётся перечислимое значение.")
        if feature.feature_type == ENUM_FEATURE and enum_value is None:
            raise HTTPException(status_code=422, detail="Для перечислимого признака необходимо задать перечислимое значение.")

    @staticmethod
    def _value_is_inside_feature_possible_values(feature: Feature, value: PossibleValueSchema) -> bool:
        if feature.feature_type == ENUM_FEATURE:
            return any(item.enum_value == value.перечислимое_значение for item in feature.possible_values)

        return any(
            item.min_numeric is not None
            and item.max_numeric is not None
            and value.минимум_числовой is not None
            and value.максимум_числовой is not None
            and item.min_numeric <= value.минимум_числовой <= value.максимум_числовой <= item.max_numeric
            for item in feature.possible_values
        )

    @staticmethod
    def _class_sort_key(class_name: str) -> tuple[int, str]:
        if class_name in PROBABILITY_CLASSES:
            return PROBABILITY_CLASSES.index(class_name), class_name
        return len(PROBABILITY_CLASSES), class_name

    @staticmethod
    def _feature_sort_key(feature_name: str) -> tuple[int, str]:
        feature_names = [item["name"] for item in FEATURES]
        if feature_name in feature_names:
            return feature_names.index(feature_name), feature_name
        return len(feature_names), feature_name

    @staticmethod
    def _possible_value_sort_key(value: FeaturePossibleValue) -> tuple[int, int | str, int]:
        if value.min_numeric is not None and value.max_numeric is not None:
            return 0, value.min_numeric, value.max_numeric
        return 1, value.enum_value or "", 0
