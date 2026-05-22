from app.model import ProbabilityClassModel


def test_random_forest_accuracy_is_one() -> None:
    model = ProbabilityClassModel()

    model.train()

    assert model.accuracy == 1.0


def test_random_forest_ranks_documentation_example_candidates() -> None:
    model = ProbabilityClassModel()
    model.train()

    selected_class, probability, ranking = model.choose(
        {
            "количество касаний": 6,
            "скорость ответа": 45,
            "уровень бюджета": "высокий",
            "статус ЛПР": "да",
            "количество возражений": 1,
        },
        ["Высокая", "Очень высокая"],
    )

    assert selected_class == "Очень высокая"
    assert probability > 0.9
    assert ranking[0]["класс_вероятности"] == "Очень высокая"
