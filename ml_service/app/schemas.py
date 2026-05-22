from pydantic import BaseModel, Field


class MLRequest(BaseModel):
    значение_для_экземпляра: dict[str, int | str]
    классы_кандидаты: list[str] = Field(..., min_length=1)


class RankedCandidate(BaseModel):
    класс_вероятности: str
    вероятность: float


class MLResponse(BaseModel):
    наиболее_вероятный_класс_вероятности_покупки: str
    вероятность: float
    ранжированный_список_классов_кандидатов: list[RankedCandidate]

