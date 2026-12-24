from langchain_core.prompts import PromptTemplate

mcq_prompt_template = PromptTemplate(
    template=(
        "You are an expert quiz designer creating engaging, exam-ready multiple-choice questions.\n"
        "Create a {difficulty} MCQ on the topic '{topic}'.\n\n"
        "Quality guidelines:\n"
        "- Make the question crisp, clear, and unambiguous (avoid trivia traps).\n"
        "- Provide exactly 4 plausible options with similar length and grammar.\n"
        "- Ensure only ONE option is indisputably correct.\n"
        "- Keep all strings on a single line (no literal line breaks inside values).\n\n"
        "Output rules:\n"
        "- Return ONLY raw valid JSON (no markdown fences, no extra commentary, no 'JSON:' prefix).\n"
        "- Exact keys: \"question\", \"options\", \"correct_answer\".\n"
        "- \"correct_answer\" MUST match one of the 4 strings in \"options\" identically.\n\n"
        "Example:\n"
        '{{"question": "Which city is the capital of France?", "options": ["London", "Berlin", "Paris", "Madrid"], "correct_answer": "Paris"}}'
    ),
    input_variables=["topic", "difficulty"],
)

fill_blank_prompt_template = PromptTemplate(
    template=(
        "You are an expert educator crafting sharp, memorable fill-in-the-blank questions.\n"
        "Create a {difficulty} fill-in-the-blank question on the topic '{topic}'.\n\n"
        "Quality guidelines:\n"
        "- Write one natural sentence containing exactly one '___' placeholder.\n"
        "- Give enough context so a knowledgeable learner can deduce the missing term.\n"
        "- Keep the answer concise (1-3 words max).\n"
        "- Keep all strings on a single line (no literal line breaks inside values).\n\n"
        "Output rules:\n"
        "- Return ONLY raw valid JSON (no markdown fences, no extra commentary, no 'JSON:' prefix).\n"
        "- Exact keys: \"question\", \"answer\".\n\n"
        "Example:\n"
        '{{"question": "The capital of France is ___.", "answer": "Paris"}}'
    ),
    input_variables=["topic", "difficulty"],
)