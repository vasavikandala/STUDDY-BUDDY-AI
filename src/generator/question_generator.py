import ast
import json
import re
from langchain_core.output_parsers import PydanticOutputParser

from src.common.custom_exception import CustomException
from src.common.logger import get_logger
from src.config.settings import settings
from src.llm.groq_client import get_groq_llm
from src.models.question_schemas import FillBlankQuestion, MCQQuestion
from src.prompts.templates import fill_blank_prompt_template, mcq_prompt_template


class QuestionGenerator:
    def __init__(self):
        self.llm = get_groq_llm()
        self.logger = get_logger(self.__class__.__name__)

    def _to_model(self, schema_cls, data: dict):
        if hasattr(schema_cls, "model_validate"):
            return schema_cls.model_validate(data)
        return schema_cls.parse_obj(data)

    def _parse_llm_output(self, raw_text: str, parser):
        schema_cls = parser.pydantic_object

        # 1. Strip markdown fences and isolate JSON object
        cleaned = re.sub(r"```(?:json)?|```", "", raw_text, flags=re.IGNORECASE).strip()
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        candidate = match.group(0) if match else cleaned

        # 2. Try standard PydanticOutputParser first
        try:
            return parser.parse(candidate)
        except Exception:
            pass

        # 3. Escape raw control newlines/tabs inside JSON and fix trailing commas
        fixed = re.sub(r"(?<!\\)\r?\n", "\\n", candidate)
        fixed = re.sub(r"(?<!\\)\t", "\\t", fixed)
        fixed = re.sub(r",\s*([}\]])", r"\1", fixed)

        for loader in (json.loads, ast.literal_eval):
            try:
                data = loader(fixed)
                if isinstance(data, dict):
                    return self._to_model(schema_cls, data)
            except Exception:
                continue

        # 4. Last-resort field extraction for MCQ / FillBlank
        q_match = re.search(r'"question"\s*:\s*"(.*?)"\s*,\s*"options"', fixed, flags=re.DOTALL)
        if not q_match:
            q_match = re.search(r'"question"\s*:\s*"(.*?)"\s*(?:,|})', fixed, flags=re.DOTALL)

        ans_match = re.search(r'"correct_answer"\s*:\s*"(.*?)"\s*(?:,|})', fixed, flags=re.DOTALL)
        opts_match = re.search(r'"options"\s*:\s*\[(.*?)\]', fixed, flags=re.DOTALL)

        if schema_cls is MCQQuestion and q_match and opts_match and ans_match:
            options = [
                m.strip()
                for m in re.findall(r'"(.*?)"', opts_match.group(1), flags=re.DOTALL)
            ]
            data = {
                "question": q_match.group(1).replace("\\n", " ").strip(),
                "options": options,
                "correct_answer": ans_match.group(1).replace("\\n", " ").strip(),
            }
            return self._to_model(schema_cls, data)

        if schema_cls is FillBlankQuestion and q_match and ans_match:
            data = {
                "question": q_match.group(1).replace("\\n", " ").strip(),
                "correct_answer": ans_match.group(1).replace("\\n", " ").strip(),
            }
            return self._to_model(schema_cls, data)

        raise ValueError(f"Could not parse LLM output: {raw_text[:300]}")

    def _retry_and_parse(self, prompt, parser, topic, difficulty):
        last_error = None

        for attempt in range(settings.MAX_RETRIES):
            try:
                self.logger.info(
                    f"Generating question for topic {topic} with difficulty {difficulty} (attempt {attempt + 1})"
                )
                formatted_prompt = prompt.format(topic=topic, difficulty=difficulty)
                response = self.llm.invoke(formatted_prompt)
                raw_text = response.content if hasattr(response, "content") else str(response)
                self.logger.info(f"Raw LLM output (attempt {attempt + 1}): {raw_text[:400]}")

                parsed = self._parse_llm_output(raw_text, parser)
                self.logger.info("Successfully parsed the question")
                return parsed
            except Exception as e:
                last_error = e
                self.logger.error(f"Error coming : {str(e)}")

        raise CustomException(
            f"Generation failed after {settings.MAX_RETRIES} attempts",
            last_error,
        )

    def generate_mcq(self, topic: str, difficulty: str = "medium") -> MCQQuestion:
        try:
            parser = PydanticOutputParser(pydantic_object=MCQQuestion)
            last_error = None

            for attempt in range(settings.MAX_RETRIES):
                question = self._retry_and_parse(mcq_prompt_template, parser, topic, difficulty)
                options_clean = [opt.strip() for opt in question.options]
                answer_clean = question.correct_answer.strip()

                if len(options_clean) == 4 and answer_clean in options_clean:
                    self.logger.info("Generated a valid MCQ Question")
                    return question

                last_error = ValueError("Invalid MCQ Structure")
                self.logger.warning(
                    f"Invalid MCQ structure on attempt {attempt + 1}, retrying..."
                )

            raise last_error
        except Exception as e:
            self.logger.error(f"Failed to generate MCQ : {str(e)}")
            raise CustomException("MCQ generation failed", e)

    def generate_fill_blank(self, topic: str, difficulty: str = "medium") -> FillBlankQuestion:
        try:
            parser = PydanticOutputParser(pydantic_object=FillBlankQuestion)
            last_error = None

            for attempt in range(settings.MAX_RETRIES):
                question = self._retry_and_parse(
                    fill_blank_prompt_template, parser, topic, difficulty
                )

                if "___" in question.question:
                    self.logger.info("Generated a valid fill in the blanks question")
                    return question

                last_error = ValueError("Fill in the blanks should contain '___'")
                self.logger.warning(
                    f"Invalid fill-in-the-blank structure on attempt {attempt + 1}, retrying..."
                )

            raise last_error
        except Exception as e:
            self.logger.error(f"Failed to generate fillups : {str(e)}")
            raise CustomException("Fill in blanks generation failed", e)
        
