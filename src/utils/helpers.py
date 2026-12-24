import os
from datetime import datetime
import pandas as pd
import streamlit as st
from src.generator.question_generator import QuestionGenerator


def _field(q, key, default=None):
    if isinstance(q, dict):
        return q.get(key, default)
    return getattr(q, key, default)


def rerun():
    st.session_state["rerun_trigger"] = not st.session_state.get("rerun_trigger", False)
    st.rerun()


class QuizManager:
    def __init__(self):
        self.questions = []
        self.user_answers = []
        self.results = []

    def generate_questions(self, generator: QuestionGenerator, topic: str, question_type: str, difficulty: str, num_questions: int):
        self.questions = []
        self.user_answers = []
        self.results = []

        try:
            for _ in range(num_questions):
                if question_type in ("Multiple Choice", "MCQ"):
                    question = generator.generate_mcq(topic, difficulty.lower())
                    self.questions.append({
                        "type": "MCQ",
                        "question": _field(question, "question", ""),
                        "options": _field(question, "options", []),
                        "correct_answer": _field(question, "correct_answer", ""),
                    })
                else:
                    question = generator.generate_fill_blank(topic, difficulty.lower())
                    answer = _field(question, "answer", _field(question, "correct_answer", ""))
                    self.questions.append({
                        "type": "Fill in the blank",
                        "question": _field(question, "question", ""),
                        "answer": answer,
                    })
            return True
        except Exception as e:
            st.error(f"Error generating question: {e}")
            return False

    def attempt_quiz(self):
        self.user_answers = []
        for i, q in enumerate(self.questions):
            q_type = _field(q, "type", "MCQ" if _field(q, "options") else "Fill in the blank")
            q_text = _field(q, "question", "")
            st.markdown(f"**Question {i + 1} : {q_text}**")

            if q_type == "MCQ":
                options = _field(q, "options", [])
                user_answer = st.radio(
                    f"Select an answer for Question {i + 1}",
                    options,
                    key=f"mcq_{i}",
                )
            else:
                user_answer = st.text_input(
                    f"Fill in the blank for Question {i + 1}",
                    key=f"fill_blank_{i}",
                )
            self.user_answers.append(user_answer)

    def evaluate_quiz(self):
        self.results = []
        for i, (q, user_ans) in enumerate(zip(self.questions, self.user_answers)):
            q_type = _field(q, "type", "MCQ" if _field(q, "options") else "Fill in the blank")
            q_text = _field(q, "question", "")
            user_str = "" if user_ans is None else str(user_ans)

            result_dict = {
                "question_number": i + 1,
                "question": q_text,
                "question_type": q_type,
                "user_answer": user_str,
                "correct_answer": "",
                "is_correct": False,
            }

            if q_type == "MCQ":
                options = _field(q, "options", [])
                correct = str(_field(q, "correct_answer", ""))
                result_dict["options"] = options
                result_dict["correct_answer"] = correct
                result_dict["is_correct"] = user_str.strip().lower() == correct.strip().lower()
            else:
                answer = str(_field(q, "answer", _field(q, "correct_answer", "")))
                result_dict["options"] = []
                result_dict["correct_answer"] = answer
                result_dict["is_correct"] = user_str.strip().lower() == answer.strip().lower()

            self.results.append(result_dict)

    def generate_result_dataframe(self):
        if not self.results:
            return pd.DataFrame()
        return pd.DataFrame(self.results)

    def save_to_csv(self, filename_prefix="quiz_results"):
        if not self.results:
            st.warning("No results to save !!")
            return None

        df = self.generate_result_dataframe()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_filename = f"{filename_prefix}_{timestamp}.csv"

        os.makedirs("results", exist_ok=True)
        full_path = os.path.join("results", unique_filename)

        try:
            df.to_csv(full_path, index=False)
            st.success("Results saved successfully....")
            return full_path
        except Exception as e:
            st.error(f"Failed to save results {e}")
            return None
