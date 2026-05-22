import httpx

from app.core.config import settings
from app.schemas.knowledge import CandidateRankingSchema


class MLClient:
    def __init__(self, base_url: str = settings.ml_service_url):
        self.base_url = base_url.rstrip("/")

    async def choose_probability_class(
        self,
        значение_для_экземпляра: dict[str, int | str],
        классы_кандидаты: list[str],
    ) -> tuple[str | None, float | None, list[CandidateRankingSchema]]:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                response = await client.post(
                    f"{self.base_url}/ml/choose-probability-class",
                    json={
                        "значение_для_экземпляра": значение_для_экземпляра,
                        "классы_кандидаты": классы_кандидаты,
                    },
                )
                response.raise_for_status()
        except httpx.HTTPError:
            return None, None, []

        payload = response.json()
        ranking = [
            CandidateRankingSchema(
                класс_вероятности=item["класс_вероятности"],
                вероятность=item["вероятность"],
            )
            for item in payload.get("ранжированный_список_классов_кандидатов", [])
        ]
        return payload.get("наиболее_вероятный_класс_вероятности_покупки"), payload.get("вероятность"), ranking

