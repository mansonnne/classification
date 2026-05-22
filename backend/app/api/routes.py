from fastapi import APIRouter, Depends

from app.api.dependencies import get_knowledge_repository
from app.repositories.knowledge_repository import KnowledgeRepository
from app.schemas.knowledge import (
    ClassFeatureDescriptionUpdateSchema,
    ClassFeatureValueUpdateSchema,
    ClassificationResultSchema,
    FeatureCreateSchema,
    FeatureSchema,
    InstanceValueInput,
    IntegrityCheckResultSchema,
    KnowledgeBaseSchema,
    PossibleValueCreateSchema,
    PossibleValueSchema,
    ProbabilityClassCreateSchema,
    ProbabilityClassSchema,
)
from app.services.classification_service import ClassificationService
from app.services.knowledge_service import KnowledgeService

router = APIRouter()


@router.get("/knowledge-base", response_model=KnowledgeBaseSchema)
def get_knowledge_base(repository: KnowledgeRepository = Depends(get_knowledge_repository)) -> KnowledgeBaseSchema:
    return KnowledgeService(repository).get_knowledge_base()


@router.get("/knowledge-base/integrity", response_model=IntegrityCheckResultSchema)
def check_knowledge_integrity(
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> IntegrityCheckResultSchema:
    return KnowledgeService(repository).check_integrity()


@router.post("/knowledge-base/classes", response_model=ProbabilityClassSchema)
def create_probability_class(
    payload: ProbabilityClassCreateSchema,
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> ProbabilityClassSchema:
    return KnowledgeService(repository).create_class(payload)


@router.delete("/knowledge-base/classes/{class_id}", status_code=204)
def delete_probability_class(
    class_id: int,
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> None:
    KnowledgeService(repository).delete_class(class_id)


@router.post("/knowledge-base/features", response_model=FeatureSchema)
def create_feature(
    payload: FeatureCreateSchema,
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> FeatureSchema:
    return KnowledgeService(repository).create_feature(payload)


@router.delete("/knowledge-base/features/{feature_id}", status_code=204)
def delete_feature(
    feature_id: int,
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> None:
    KnowledgeService(repository).delete_feature(feature_id)


@router.post("/knowledge-base/possible-values", response_model=PossibleValueSchema)
def create_possible_value(
    payload: PossibleValueCreateSchema,
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> PossibleValueSchema:
    return KnowledgeService(repository).create_possible_value(payload)


@router.delete("/knowledge-base/possible-values/{possible_value_id}", status_code=204)
def delete_possible_value(
    possible_value_id: int,
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> None:
    KnowledgeService(repository).delete_possible_value(possible_value_id)


@router.put("/knowledge-base/class-feature-description", status_code=204)
def set_class_feature_description(
    payload: ClassFeatureDescriptionUpdateSchema,
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> None:
    KnowledgeService(repository).set_class_feature_description(payload)


@router.put("/knowledge-base/class-feature-values", status_code=204)
def set_class_feature_values(
    payload: ClassFeatureValueUpdateSchema,
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> None:
    KnowledgeService(repository).set_class_feature_values(payload)


@router.post("/classification", response_model=ClassificationResultSchema)
async def classify_instance(
    input_data: InstanceValueInput,
    repository: KnowledgeRepository = Depends(get_knowledge_repository),
) -> ClassificationResultSchema:
    return await ClassificationService(repository).classify(input_data)
