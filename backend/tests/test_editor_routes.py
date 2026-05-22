from fastapi.testclient import TestClient

from app.main import app


def test_editor_routes_create_and_delete_probability_class() -> None:
    with TestClient(app) as client:
        create_response = client.post("/api/knowledge-base/classes", json={"название": "Проверочная"})
        assert create_response.status_code == 200
        class_id = create_response.json()["идентификатор"]

        delete_response = client.delete(f"/api/knowledge-base/classes/{class_id}")
        assert delete_response.status_code == 204


def test_editor_routes_create_feature_and_possible_value() -> None:
    with TestClient(app) as client:
        create_feature_response = client.post(
            "/api/knowledge-base/features",
            json={"название": "проверочный признак", "тип_признака": "целочисленный"},
        )
        assert create_feature_response.status_code == 200
        feature_id = create_feature_response.json()["идентификатор"]

        create_value_response = client.post(
            "/api/knowledge-base/possible-values",
            json={
                "признак": "проверочный признак",
                "минимум_числовой": 0,
                "максимум_числовой": 1,
                "перечислимое_значение": None,
            },
        )
        assert create_value_response.status_code == 200

        delete_response = client.delete(f"/api/knowledge-base/features/{feature_id}")
        assert delete_response.status_code == 204


def test_editor_routes_set_class_feature_description_and_value() -> None:
    with TestClient(app) as client:
        description_response = client.put(
            "/api/knowledge-base/class-feature-description",
            json={
                "класс_вероятности": "Высокая",
                "признаки": [
                    "количество касаний",
                    "скорость ответа",
                    "уровень бюджета",
                    "статус ЛПР",
                    "количество возражений",
                ],
            },
        )
        assert description_response.status_code == 204

        value_response = client.put(
            "/api/knowledge-base/class-feature-values",
            json={
                "класс_вероятности": "Высокая",
                "признак": "уровень бюджета",
                "значения": [
                    {
                        "идентификатор": None,
                        "минимум_числовой": None,
                        "максимум_числовой": None,
                        "перечислимое_значение": "средний",
                    },
                    {
                        "идентификатор": None,
                        "минимум_числовой": None,
                        "максимум_числовой": None,
                        "перечислимое_значение": "высокий",
                    },
                ],
            },
        )
        assert value_response.status_code == 204


def test_editor_allows_clearing_class_feature_value_for_incomplete_knowledge_base() -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/knowledge-base/class-feature-values",
            json={
                "класс_вероятности": "Средняя",
                "признак": "статус ЛПР",
                "значения": [],
            },
        )

        assert response.status_code == 204

        integrity_response = client.get("/api/knowledge-base/integrity")
        assert integrity_response.status_code == 200
        payload = integrity_response.json()
        assert payload["база_знаний_полна"] is False
        assert (
            "Для класса вероятности «Средняя» и признака «статус ЛПР» не указано значение для класса."
            in payload["ошибки"]
        )


def test_editor_rejects_empty_class_feature_description() -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/knowledge-base/class-feature-description",
            json={"класс_вероятности": "Высокая", "признаки": []},
        )

        assert response.status_code == 422


def test_editor_allows_multiple_integer_possible_value_intervals() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/knowledge-base/possible-values",
            json={
                "признак": "количество касаний",
                "минимум_числовой": 30,
                "максимум_числовой": 40,
                "перечислимое_значение": None,
            },
        )

        assert response.status_code == 200


def test_editor_rejects_multiple_integer_intervals_for_class_value() -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/knowledge-base/class-feature-values",
            json={
                "класс_вероятности": "Высокая",
                "признак": "количество касаний",
                "значения": [
                    {
                        "идентификатор": None,
                        "минимум_числовой": 1,
                        "максимум_числовой": 20,
                        "перечислимое_значение": None,
                    },
                    {
                        "идентификатор": None,
                        "минимум_числовой": 30,
                        "максимум_числовой": 40,
                        "перечислимое_значение": None,
                    },
                ],
            },
        )

        assert response.status_code == 422


def test_editor_rejects_class_value_outside_possible_values() -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/knowledge-base/class-feature-values",
            json={
                "класс_вероятности": "Высокая",
                "признак": "количество касаний",
                "значения": [
                    {
                        "идентификатор": None,
                        "минимум_числовой": 100,
                        "максимум_числовой": 200,
                        "перечислимое_значение": None,
                    }
                ],
            },
        )

        assert response.status_code == 422


def test_editor_rejects_enum_class_value_outside_possible_values() -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/knowledge-base/class-feature-values",
            json={
                "класс_вероятности": "Высокая",
                "признак": "уровень бюджета",
                "значения": [
                    {
                        "идентификатор": None,
                        "минимум_числовой": None,
                        "максимум_числовой": None,
                        "перечислимое_значение": "премиум",
                    }
                ],
            },
        )

        assert response.status_code == 422


def test_editor_rejects_blank_probability_class_name() -> None:
    with TestClient(app) as client:
        response = client.post("/api/knowledge-base/classes", json={"название": "   "})

        assert response.status_code == 422


def test_editor_rejects_blank_feature_name() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/knowledge-base/features",
            json={"название": "   ", "тип_признака": "целочисленный"},
        )

        assert response.status_code == 422


def test_editor_rejects_blank_enum_possible_value() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/knowledge-base/possible-values",
            json={
                "признак": "уровень бюджета",
                "минимум_числовой": None,
                "максимум_числовой": None,
                "перечислимое_значение": "   ",
            },
        )

        assert response.status_code == 422


def test_editor_rejects_duplicate_features_in_class_description() -> None:
    with TestClient(app) as client:
        response = client.put(
            "/api/knowledge-base/class-feature-description",
            json={
                "класс_вероятности": "Высокая",
                "признаки": ["количество касаний", "количество касаний"],
            },
        )

        assert response.status_code == 422
