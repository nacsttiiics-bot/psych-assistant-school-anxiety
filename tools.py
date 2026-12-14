import json
from pathlib import Path

# Папка с данными находится рядом с этим файлом.
DATA = Path(__file__).resolve().parent / "data"


def lookup_glossary(term: str) -> str:
    # Поиск определения без учёта регистра букв.
    term = term.strip().lower()
    not_found = f"Термин {term} не найден в глоссарии."
    if not term:
        return not_found
    try:
        glossary = json.loads((DATA / "glossary.json").read_text(encoding="utf-8-sig"))
        if not isinstance(glossary, dict):
            return "Ошибка: неверная структура глоссария."
        return glossary.get(term, not_found)
    except (OSError, UnicodeError, json.JSONDecodeError):
        return "Ошибка: не удалось прочитать глоссарий."


def read_notes(topic: str) -> str:
    # Читаем только текстовые файлы внутри папки notes.
    topic = topic.strip().lower()
    not_found = f"Заметок по теме {topic} не найдено."
    if not topic or not topic.isascii() or not all(c.isalnum() or c in "_-" for c in topic):
        return not_found
    try:
        return (DATA / "notes" / f"{topic}.txt").read_text(encoding="utf-8-sig")
    except FileNotFoundError:
        return not_found
    except (OSError, UnicodeError):
        return "Ошибка: не удалось прочитать заметку."


def add_numbers(a: float, b: float) -> float:
    # Простое сложение двух чисел для проверки вызова инструмента.
    return a + b


# Описания инструментов для вызова языковой моделью.
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "lookup_glossary",
            "description": "Ищет определение психологического термина в глоссарии.",
            "parameters": {
                "type": "object",
                "required": ["term"],
                "properties": {
                    "term": {"type": "string", "description": "Точное название термина, например школьная тревожность"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "read_notes",
            "description": "Читает тематическую заметку о школьной тревожности.",
            "parameters": {
                "type": "object",
                "required": ["topic"],
                "properties": {
                    "topic": {"type": "string", "enum": ["definition", "factors", "research"], "description": "definition — определение и проявления, factors — факторы, research — исследование и коррекция"}
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "add_numbers",
            "description": "Складывает два числа.",
            "parameters": {
                "type": "object",
                "required": ["a", "b"],
                "properties": {
                    "a": {"type": "number", "description": "Первое число"},
                    "b": {"type": "number", "description": "Второе число"}
                }
            }
        }
    }
]
