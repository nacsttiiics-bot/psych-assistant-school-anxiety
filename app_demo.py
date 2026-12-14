"""Облачная демонстрация сохранённых результатов локальной модели."""
import json
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent


def load_examples(path):
    """Загружает только успешно обработанные вопросы из реального прогона."""
    data = json.loads(path.read_text(encoding="utf-8-sig"))
    examples = []
    for i, question in enumerate(data["questions"]):
        item = data["results"].get(str(i), {})
        if item.get("details") and not item.get("error"):
            examples.append((question["question"], item["details"]))
    return data["model"], examples


def main():
    st.set_page_config(page_title="Школьная тревожность — демонстрация", page_icon="📚", layout="wide")
    st.title("Школьная тревожность")
    st.subheader("Мультиагентный ИИ-ассистент психолога")
    st.info("Демонстрационная версия: ответы взяты из реального локального тестирования. Новые ответы здесь не генерируются. Полная версия работает с Ollama на компьютере пользователя.")
    st.caption("Учебный проект. Ассистент не ставит диагнозы и не заменяет консультацию специалиста.")
    try:
        model, examples = load_examples(ROOT / "evaluation_results.json")
    except (OSError, ValueError, KeyError, TypeError) as error:
        st.error(f"Не удалось загрузить сохранённые результаты: {error}")
        st.stop()
        return
    if not examples:
        st.warning("Нет сохранённых примеров.")
        return
    with st.sidebar:
        st.header("О демонстрации")
        st.write(f"Модель локального прогона: `{model}`")
        st.write(f"Сохранённых примеров: {len(examples)}")
        st.write("Ответчик → Критик → Корректор → Судья")
        st.caption("Автоматическая оценка новых вопросов доступна только в локальной версии.")
        show_steps = st.checkbox("Показывать вызовы инструментов", value=True)
    selected = st.selectbox("Выберите вопрос из тестирования", list(range(len(examples))), format_func=lambda i: examples[i][0])
    question, details = examples[selected]
    st.markdown("### Вопрос")
    st.write(question)
    a, b, c = st.columns(3)
    with a:
        st.subheader("1. Ответчик")
        st.write(details["answer"])
        if show_steps:
            with st.expander("Вызовы инструментов"):
                for step in details.get("answer_steps", []):
                    for call in step.get("tool_calls", []):
                        st.code(call["name"])
                        st.json(call["args"])
                        st.write(call["result"])
    with b:
        st.subheader("2. Критик")
        st.write(details["critique"])
    with c:
        st.subheader("3. Корректор")
        st.write(details["final"])
    st.divider()
    st.subheader("4. Судья")
    st.metric("Оценка сохранённого ответа", f"{details['judge']['score']}/10")
    st.write(details["judge"]["reason"])
    st.caption("Корректор изменил ответ." if details["changed"] else "Корректор сохранил исходный ответ.")
    st.caption("Оценка модели может быть непоследовательной и не является независимой проверкой точности.")


if __name__ == "__main__":
    main()
