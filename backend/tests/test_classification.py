import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client() -> TestClient:
    with TestClient(app) as test_client:
        yield test_client


FEATURE_DESCRIPTION = [
    "количество касаний",
    "скорость ответа",
    "уровень бюджета",
    "статус ЛПР",
    "количество возражений",
]


def classify(client: TestClient, values: dict[str, int | str]) -> dict:
    response = client.post(
        "/api/classification",
        json={
            "описание_признаков_экземпляра": FEATURE_DESCRIPTION,
            "значение_для_экземпляра": values,
        },
    )
    assert response.status_code == 200
    return response.json()


def test_integrity_check_is_successful(client: TestClient) -> None:
    response = client.get("/api/knowledge-base/integrity")

    assert response.status_code == 200
    assert response.json()["база_знаний_полна"] is True
    assert response.json()["ошибки"] == []


@pytest.mark.parametrize(
    ("values", "expected_class"),
    [
        (
            {
                "количество касаний": 1,
                "скорость ответа": 7000,
                "уровень бюджета": "низкий",
                "статус ЛПР": "нет",
                "количество возражений": 9,
            },
            "Очень низкая",
        ),
        (
            {
                "количество касаний": 5,
                "скорость ответа": 4000,
                "уровень бюджета": "низкий",
                "статус ЛПР": "нет",
                "количество возражений": 6,
            },
            "Низкая",
        ),
        (
            {
                "количество касаний": 9,
                "скорость ответа": 1200,
                "уровень бюджета": "средний",
                "статус ЛПР": "нет",
                "количество возражений": 5,
            },
            "Средняя",
        ),
        (
            {
                "количество касаний": 10,
                "скорость ответа": 200,
                "уровень бюджета": "средний",
                "статус ЛПР": "да",
                "количество возражений": 3,
            },
            "Высокая",
        ),
        (
            {
                "количество касаний": 3,
                "скорость ответа": 30,
                "уровень бюджета": "высокий",
                "статус ЛПР": "да",
                "количество возражений": 1,
            },
            "Очень высокая",
        ),
    ],
)
def test_unique_probability_class_examples(client: TestClient, values: dict[str, int | str], expected_class: str) -> None:
    payload = classify(client, values)

    assert payload["подходящие_классы_вероятности"] == [expected_class]
    assert payload["экземпляр_лида"] == expected_class


@pytest.mark.parametrize(
    ("values", "expected_candidates"),
    [
        (
            {
                "количество касаний": 2,
                "скорость ответа": 6000,
                "уровень бюджета": "низкий",
                "статус ЛПР": "нет",
                "количество возражений": 8,
            },
            {"Очень низкая", "Низкая"},
        ),
        (
            {
                "количество касаний": 5,
                "скорость ответа": 2500,
                "уровень бюджета": "низкий",
                "статус ЛПР": "нет",
                "количество возражений": 6,
            },
            {"Низкая", "Средняя"},
        ),
        (
            {
                "количество касаний": 7,
                "скорость ответа": 400,
                "уровень бюджета": "средний",
                "статус ЛПР": "да",
                "количество возражений": 3,
            },
            {"Средняя", "Высокая"},
        ),
        (
            {
                "количество касаний": 6,
                "скорость ответа": 45,
                "уровень бюджета": "высокий",
                "статус ЛПР": "да",
                "количество возражений": 1,
            },
            {"Высокая", "Очень высокая"},
        ),
    ],
)
def test_intersection_examples_return_candidate_classes(
    client: TestClient,
    values: dict[str, int | str],
    expected_candidates: set[str],
) -> None:
    payload = classify(client, values)

    assert expected_candidates.issubset(set(payload["подходящие_классы_вероятности"]))
    assert payload["экземпляр_лида"] in expected_candidates


def test_unknown_probability_class_when_all_hypotheses_rejected(client: TestClient) -> None:
    payload = classify(
        client,
        {
            "количество касаний": 3,
            "скорость ответа": 5,
            "уровень бюджета": "высокий",
            "статус ЛПР": "нет",
            "количество возражений": 8,
        },
    )

    assert payload["экземпляр_лида"] is None
    assert payload["подходящие_классы_вероятности"] == []
    assert payload["опровергнутые_классы"]


def test_class_rejected_when_instance_description_differs_from_class_description(client: TestClient) -> None:
    response = client.post(
        "/api/classification",
        json={
            "описание_признаков_экземпляра": [
                "количество касаний",
                "скорость ответа",
                "уровень бюджета",
                "статус ЛПР",
            ],
            "значение_для_экземпляра": {
                "количество касаний": 5,
                "скорость ответа": 45,
                "уровень бюджета": "высокий",
                "статус ЛПР": "да",
            },
        },
    )

    assert response.status_code == 200
    payload = response.json()
    assert payload["экземпляр_лида"] is None
    assert payload["подходящие_классы_вероятности"] == []
    assert all(
        item["признак"] == "описание признаков экземпляра"
        for item in payload["опровергнутые_классы"]
    )


def test_instance_input_rejects_duplicate_features(client: TestClient) -> None:
    response = client.post(
        "/api/classification",
        json={
            "описание_признаков_экземпляра": ["количество касаний", "количество касаний"],
            "значение_для_экземпляра": {"количество касаний": 5},
        },
    )

    assert response.status_code == 422


def test_instance_input_rejects_blank_enum_value(client: TestClient) -> None:
    response = client.post(
        "/api/classification",
        json={
            "описание_признаков_экземпляра": [
                "количество касаний",
                "скорость ответа",
                "уровень бюджета",
                "статус ЛПР",
                "количество возражений",
            ],
            "значение_для_экземпляра": {
                "количество касаний": 5,
                "скорость ответа": 45,
                "уровень бюджета": "   ",
                "статус ЛПР": "да",
                "количество возражений": 1,
            },
        },
    )

    assert response.status_code == 422
