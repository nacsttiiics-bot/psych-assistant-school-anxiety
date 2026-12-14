from tools import lookup_glossary, read_notes


# Пять обязательных проверок из технического задания.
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


if __name__ == "__main__":
    tests = [test_existing_term, test_unknown_term, test_empty_term,
             test_existing_note, test_unknown_note]
    for test in tests:
        test()
        print(f"OK: {test.__name__}")
    print("Все 5 тестов пройдены успешно!")
