import json
from pathlib import Path

import pandas as pd
import requests
import streamlit as st

from multi_agent_core import run_pipeline

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Школьная тревожность", layout="wide")


@st.cache_data
def load_glossary():
    return json.loads((ROOT / "data/glossary.json").read_text(encoding="utf-8-sig"))


def get_models():
    # Проверяем доступность локальной Ollama.
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=3)
        response.raise_for_status()
        models = [m["name"] for m in response.json()["models"] if "embed" not in m["name"].lower()]
        return True, models or ["qwen2.5:3b", "qwen2.5:7b"]
    except (requests.RequestException, ValueError, KeyError, TypeError):
        return False, ["qwen2.5:3b", "qwen2.5:7b"]


def show_error(error):
    if isinstance(error, requests.ConnectionError):
        st.error("Ollama не запущена. Запустите приложение Ollama.")
    elif isinstance(error, requests.HTTPError) and error.response is not None and error.response.status_code == 404:
        st.error("Модель не найдена. Выполните ollama pull qwen2.5:3b.")
    elif isinstance(error, requests.Timeout):
        st.error("Модель не успела ответить. Попробуйте ещё раз.")
    else:
        st.error(f"Не удалось выполнить запрос: {error}")


def show_result(result):
    # Три колонки и история вызовов инструментов.
    a, b, c = st.columns(3)
    with a:
        st.subheader("1. Ответчик")
        st.write(result["answer"])
        if show_steps:
            with st.expander("🔧 Шаги"):
                for step in result["answer_steps"]:
                    st.write(f"Шаг {step['step']}")
                    for call in step["tool_calls"]:
                        st.write(call["name"])
                        st.json(call["args"])
                        st.write(call["result"])
    with b:
        st.subheader("2. Критик")
        st.write(result["critique"])
    with c:
        st.subheader("3. Корректор")
        st.write(result["final"])
    if result["changed"]:
        st.success("Корректор изменил ответ")
    elif result["critique"].strip().rstrip(".").lower() == "проблем не найдено":
        st.info("Критик не нашёл проблем")
    else:
        st.info("Ответ остался без изменений")
    if result.get("judge_enabled", True):
        st.metric("Оценка судьи", f"{result['judge']['score']}/10")
        st.caption(result["judge"]["reason"])


available, models = get_models()
with st.sidebar:
    st.header("⚙️ Настройки")
    model = st.selectbox("Модель", models)
    show_steps = st.checkbox("Показывать шаги Ответчика", value=True)
    use_judge = st.checkbox("Вызывать судью", value=True)
    if st.button("Очистить историю"):
        st.session_state.messages = [{"role": "system", "content": "Учебный ассистент по школьной тревожности"}]

st.title("🧠 Мультиагентный ассистент психолога")
st.subheader("Школьная тревожность")
st.caption("⚠️ Ассистент не заменяет консультацию специалиста. Ответы носят информационный характер.")
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": "Учебный ассистент по школьной тревожности"}]
try:
    load_glossary()
except FileNotFoundError:
    st.warning("glossary.json не найден в data/")
except (OSError, UnicodeError, ValueError):
    st.warning("Не удалось прочитать glossary.json")
if not (ROOT / "data/notes").is_dir():
    st.warning("Папка data/notes/ не найдена")
if not available:
    st.info("Это демо-версия. Полноценный ассистент работает локально, см. README. Для локального запуска откройте Ollama.")

chat_tab, eval_tab = st.tabs(["💬 Чат", "📊 Оценка"])
with chat_tab:
    example = None
    if len(st.session_state.messages) == 1:
        st.write("Здравствуйте! Задайте вопрос о школьной тревожности.")
        for q in ["Что такое школьная тревожность?", "Что такое страх самовыражения?", "Какие факторы связаны со школьной тревожностью?", "Как исследуют школьную тревожность?"]:
            if st.button(q):
                example = q
    for item in st.session_state.messages:
        if item["role"] == "system":
            continue
        with st.chat_message(item["role"]):
            if "result" in item:
                show_result(item["result"])
            else:
                st.write(item["content"])
    question = st.chat_input("Ваш вопрос:") or example
    if question and question.strip():
        st.session_state.messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)
        with st.chat_message("assistant"):
            if not available:
                message = "Это демо-версия. Для ответа четырёх агентов запустите приложение локально с Ollama. См. README."
                st.write(message)
                st.session_state.messages.append({"role": "assistant", "content": message})
            else:
                try:
                    with st.spinner("Агенты готовят и проверяют ответ…"):
                        result = run_pipeline(question, model, use_judge)
                    result["judge_enabled"] = use_judge
                    st.session_state.messages.append({"role": "assistant", "result": result})
                    show_result(result)
                except (requests.RequestException, ValueError, KeyError, TypeError, OSError) as error:
                    show_error(error)

# Результаты сохраняются после каждого вопроса, даже если браузер закроется.
RESULTS_FILE = ROOT / "evaluation_results.json"


def load_evaluation(model, questions):
    try:
        saved = json.loads(RESULTS_FILE.read_text(encoding="utf-8"))
        if saved.get("model") == model and saved.get("questions") == questions:
            return saved.get("results", {})
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return {}


def save_evaluation(model, questions, results):
    payload = {"model": model, "questions": questions, "results": results}
    temporary = RESULTS_FILE.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(RESULTS_FILE)


def evaluate_question(item, model):
    r = run_pipeline(item["question"], model, True)
    failed = r["answer"].startswith("Ответчик не смог")
    final = r["final"].lower()
    found = all(k.lower() in final for k in item["expected_keywords"])
    row = {"Вопрос": item["question"], "Найден": "Да" if found and not failed else "Нет",
           "Критик нашёл": "Не запускался" if failed else ("Нет" if r["critique"].strip().rstrip(".").lower() == "проблем не найдено" else "Да"),
           "Корректор изменил": "Да" if r["changed"] else "Нет", "Оценка судьи": r["judge"]["score"]}
    return {"row": row, "details": r, "error": None}


def render_evaluation(results):
    rows = [v["row"] for _, v in sorted(results.items(), key=lambda pair: int(pair[0]))]
    if not rows:
        st.caption("Результаты появятся после первого вопроса.")
        return
    df = pd.DataFrame(rows)
    try:
        st.dataframe(df, hide_index=True)
    except Exception:
        # Если компонент таблицы не работает, выводим те же данные простым текстом.
        for row in rows:
            st.write(row)
    scores = pd.to_numeric(df["Оценка судьи"], errors="coerce").dropna()
    scores = scores[scores > 0]
    checked = df["Критик нашёл"].isin(["Да", "Нет"])
    pct = (df.loc[checked, "Критик нашёл"] == "Да").mean() * 100 if checked.any() else None
    a, b = st.columns(2)
    a.metric("Средняя оценка", f"{scores.mean():.1f}/10" if len(scores) else "Нет данных")
    b.metric("Доля случаев, где Критик нашёл проблемы", f"{pct:.0f}%" if pct is not None else "Нет данных")


with eval_tab:
    if not available:
        st.info("Оценка доступна только при локальном запуске. См. README.")
    else:
        try:
            questions = json.loads((ROOT / "test_questions.json").read_text(encoding="utf-8-sig"))
        except (OSError, UnicodeError, ValueError):
            questions = []
            st.warning("Не удалось загрузить test_questions.json")
        results = load_evaluation(model, questions)
        pending = [i for i in range(len(questions)) if str(i) not in results or results[str(i)].get("error")]
        st.caption("Результаты сохраняются после каждого вопроса в evaluation_results.json. При повторном запуске готовые вопросы пропускаются, ошибки проверяются повторно.")
        start = st.button("Прогнать все", disabled=not pending)
        single = st.button("Проверить следующий вопрос", disabled=not pending)
        status = st.empty()
        progress = st.progress((len(questions) - len(pending)) / len(questions) if questions else 0.0)
        table = st.empty()
        with table.container():
            render_evaluation(results)
        if start or single:
            batch = pending if start else pending[:1]
            for i in batch:
                item = questions[i]
                status.info(f"Обрабатывается вопрос {i + 1} из {len(questions)}: {item['question']}")
                print(f"Оценка: вопрос {i + 1}/{len(questions)} — начало", flush=True)
                try:
                    results[str(i)] = evaluate_question(item, model)
                except Exception as error:
                    results[str(i)] = {"row": {"Вопрос": item["question"], "Найден": "Ошибка", "Критик нашёл": "Ошибка", "Корректор изменил": "Ошибка", "Оценка судьи": None}, "details": None, "error": str(error)}
                    show_error(error)
                try:
                    save_evaluation(model, questions, results)
                except OSError as error:
                    st.error(f"Не удалось сохранить результаты на диск: {error}")
                print(f"Оценка: вопрос {i + 1}/{len(questions)} — завершён; ошибка: {results[str(i)]['error'] or 'нет'}", flush=True)
                done = sum(not v.get("error") for v in results.values())
                progress.progress(done / len(questions))
                with table.container():
                    render_evaluation(results)
            if all(str(i) in results and not results[str(i)].get("error") for i in range(len(questions))):
                status.success("Все вопросы обработаны. Результаты сохранены.")
            else:
                status.info("Этот запуск завершён. Оставшиеся вопросы или ошибки можно проверить повторно.")
        if results:
            data = json.dumps({"model": model, "questions": questions, "results": results}, ensure_ascii=False, indent=2)
            st.download_button("Скачать результаты", data, file_name="evaluation_results.json", mime="application/json")
            for i, item in sorted(results.items(), key=lambda pair: int(pair[0])):
                if item.get("error"):
                    st.warning(f"Вопрос {int(i) + 1}: {item['error']}")
