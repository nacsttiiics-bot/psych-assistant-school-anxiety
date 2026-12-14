from tools import lookup_glossary, read_notes, add_numbers


# Пять обязательных проверок и одна проверка сложения.
def test_existing_term():
    result = lookup_glossary("Школьная тревожность")
    assert "беспокойством" in result and "article_1.pdf" in result


def test_unknown_term():
    assert "не найден" in lookup_glossary("несуществующий термин")


def test_empty_term():
    assert "не найден" in lookup_glossary("")


def test_existing_note():
    result = read_notes("definition")
    assert "Школьная тревожность" in result and "article_1.pdf" in result


def test_unknown_note():
    assert "не найдено" in read_notes("unknown")


def test_add_numbers():
    assert add_numbers(2, 3) == 5


if __name__ == "__main__":
    tests = [test_existing_term, test_unknown_term, test_empty_term,
             test_existing_note, test_unknown_note, test_add_numbers]
    for test in tests:
        test()
        print(f"OK: {test.__name__}")
    print("Все 6 тестов пройдены успешно!")
