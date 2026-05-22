from fastapi import FastAPI

from app.model import ProbabilityClassModel
from app.schemas import MLRequest, MLResponse, RankedCandidate

app = FastAPI(title="Сервис машинного обучения")
model = ProbabilityClassModel()


@app.on_event("startup")
def on_startup() -> None:
    model.train()


@app.post("/ml/choose-probability-class", response_model=MLResponse)
def choose_probability_class(request: MLRequest) -> MLResponse:
    selected_class, probability, ranking = model.choose(
        request.значение_для_экземпляра,
        request.классы_кандидаты,
    )
    return MLResponse(
        наиболее_вероятный_класс_вероятности_покупки=selected_class,
        вероятность=probability,
        ранжированный_список_классов_кандидатов=[RankedCandidate(**item) for item in ranking],
    )


@app.get("/health")
def health() -> dict[str, str | float | None]:
    return {"status": "ok", "accuracy": model.accuracy}

