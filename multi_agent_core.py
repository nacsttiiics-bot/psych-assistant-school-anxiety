from agents import answer_agent, critic_agent, corrector_agent, judge_agent


def run_pipeline(question: str, model: str, use_judge: bool = True) -> dict:
    # Последовательно запускаем четыре роли. Ошибки обрабатывает интерфейс.
    if not question.strip():
        raise ValueError("Введите вопрос.")
    result = answer_agent(question, model)
    answer = result["answer"]
    if answer.startswith("Ответчик не смог"):
        return {"question": question, "answer": answer, "answer_steps": result["steps"],
                "critique": "Не запускался", "final": answer,
                "judge": {"score": 0, "reason": "Ответчик не справился."}, "changed": False}
    critique = critic_agent(question, answer, model)
    final = corrector_agent(question, answer, critique, model)
    judge = (judge_agent(question, answer, final, model) if use_judge else
             {"score": 0, "reason": "Судья отключён."})
    return {"question": question, "answer": answer, "answer_steps": result["steps"],
            "critique": critique, "final": final, "judge": judge, "changed": final != answer}
