import os
import streamlit as st
from src.generator.question_generator import QuestionGenerator
from src.models.question_schemas import MCQQuestion, FillBlankQuestion
from src.utils.helpers import QuizManager


def rerun():
    st.rerun()


def main():
    st.set_page_config(page_title="STUDDY BUDDY AI", layout="wide")
    st.title("STUDDY BUDDY AI NEW NEW NEW")

    if "quiz_manager" not in st.session_state:
        st.session_state.quiz_manager = QuizManager()
    if "quiz_generated" not in st.session_state:
        st.session_state.quiz_generated = False
    if "quiz_submitted" not in st.session_state:
        st.session_state.quiz_submitted = False

    with st.sidebar:
        st.header("Quiz Settings")
        question_type = st.selectbox("Question Type", ["MCQ", "Fill in the Blank"])
        topic = st.text_input("Topic", placeholder="e.g. Python, Indian History")
        difficulty = st.selectbox("Difficulty", ["easy", "medium", "hard"])
        num_questions = st.number_input("Number of Questions", min_value=1, max_value=10, value=5)

        if st.button("Generate Quiz"):
            if not topic.strip():
                st.warning("Please enter a topic.")
            else:
                try:
                    generator = QuestionGenerator()
                    questions = []
                    for _ in range(int(num_questions)):
                        if question_type == "MCQ":
                            q = generator.generate_mcq(topic.strip(), difficulty)
                        else:
                            q = generator.generate_fill_blank(topic.strip(), difficulty)
                        questions.append(q)

                    st.session_state.quiz_manager.questions = questions
                    st.session_state.quiz_manager.user_answers = {}
                    st.session_state.quiz_manager.results = []
                    st.session_state.quiz_generated = True
                    st.session_state.quiz_submitted = False
                    rerun()
                except Exception as e:
                    st.error(f"Error generating question: {e}")

    if st.session_state.quiz_generated and st.session_state.quiz_manager.questions:
        st.header("Quiz")
        st.session_state.quiz_manager.attempt_quiz()

        if st.button("Submit Quiz"):
            st.session_state.quiz_manager.evaluate_quiz()
            st.session_state.quiz_submitted = True
            rerun()

    if st.session_state.quiz_submitted:
        st.header("Quiz Results")
        results_df = st.session_state.quiz_manager.generate_result_dataframe()

        if results_df is not None and not results_df.empty:
            correct_count = results_df["is_correct"].sum()
            total_questions = len(results_df)
            score_percentage = (correct_count / total_questions) * 100 if total_questions else 0
            st.write(f"Score : {score_percentage:.1f}")

            for _, result in results_df.iterrows():
                question_num = result["question_number"]
                correct_val = (
                    result["correct"]
                    if "correct" in result
                    else (result["correct_answer"] if "correct_answer" in result else "")
                )
                if result["is_correct"]:
                    st.success(f"Question {question_num} : {result['question']}")
                else:
                    st.error(f"Question {question_num} : {result['question']}")
                    st.write(f"Your answer : {result['user_answer']}")
                    st.write(f"Correct answer : {correct_val}")
                st.markdown("---------")

            if st.button("Save Results"):
                saved_file = st.session_state.quiz_manager.save_to_csv()
                if saved_file:
                    with open(saved_file, "rb") as f:
                        st.download_button(
                            label="Download Results",
                            data=f.read(),
                            file_name=os.path.basename(saved_file),
                            mime="text/csv",
                        )
        else:
            st.warning("No results available")


if __name__ == "__main__":
    main()

