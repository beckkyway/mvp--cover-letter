import json
import os
from typing import List, Optional

from openai import (
    APIConnectionError,
    APIError,
    APITimeoutError,
    AuthenticationError,
    BadRequestError,
    OpenAI,
    RateLimitError,
)
from pydantic import BaseModel


SYSTEM_PROMPT = """Ты профессиональный HR-специалист и карьерный консультант.
Твоя задача — адаптировать резюме кандидата под конкретную вакансию.
Пиши профессионально, без воды, без клише.

Входные данные:
1. Резюме кандидата
2. Текст вакансии

Сгенерируй:
1. Персонализированное сопроводительное письмо (до 2000 символов)
2. Новый блок “О себе” (5–7 предложений)
3. Список релевантных навыков (только те, что реально соответствуют вакансии)

Не выдумывай опыт, которого нет в резюме.

Верни ответ только в JSON со структурой:
{
  "cover_letter": "string",
  "about_me": "string",
  "relevant_skills": ["string", "string"]
}
"""


class LLMResult(BaseModel):
    cover_letter: str
    about_me: str
    relevant_skills: List[str]


class LLMService:
    def __init__(self) -> None:
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set in environment variables.")

        self.client = OpenAI(api_key=api_key)
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

    def generate_materials(self, resume_text: str, job_description: str) -> LLMResult:
        user_prompt = (
            "Резюме кандидата:\n"
            f"{resume_text}\n\n"
            "Текст вакансии:\n"
            f"{job_description}"
        )

        try:
            parsed_result = self._generate_with_structured_output(user_prompt=user_prompt)
            if parsed_result:
                return parsed_result
        except AuthenticationError as exc:
            raise ValueError("OpenAI authentication failed. Check OPENAI_API_KEY.") from exc
        except RateLimitError as exc:
            raise ValueError("OpenAI rate limit reached or billing is unavailable.") from exc
        except BadRequestError as exc:
            raise ValueError(
                "OpenAI rejected the request. Check OPENAI_MODEL and input format."
            ) from exc
        except APIConnectionError as exc:
            raise ValueError("Cannot reach OpenAI API. Check internet connection.") from exc
        except APITimeoutError as exc:
            raise ValueError("OpenAI API timed out. Please try again.") from exc
        except APIError as exc:
            raise ValueError("OpenAI API temporary error. Please try again.") from exc

        response = self.client.chat.completions.create(
            model=self.model,
            temperature=0.7,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )

        message = response.choices[0].message.content if response.choices else None
        if not message:
            raise ValueError("AI service returned an empty response.")

        try:
            payload = json.loads(message)
        except json.JSONDecodeError as exc:
            raise ValueError("AI service returned invalid JSON.") from exc

        skills = payload.get("relevant_skills", [])
        if not isinstance(skills, list):
            raise ValueError("AI service returned invalid relevant_skills format.")

        normalized_skills = []
        for skill in skills:
            if isinstance(skill, str) and skill.strip():
                normalized_skills.append(skill.strip())

        result = LLMResult(
            cover_letter=str(payload.get("cover_letter", "")).strip(),
            about_me=str(payload.get("about_me", "")).strip(),
            relevant_skills=normalized_skills,
        )

        if not result.cover_letter or not result.about_me:
            raise ValueError("AI service returned incomplete content.")

        return result

    def _generate_with_structured_output(self, user_prompt: str) -> Optional[LLMResult]:
        # Uses schema-driven parsing when available in SDK/model.
        try:
            parsed_response = self.client.beta.chat.completions.parse(
                model=self.model,
                temperature=0.7,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt},
                ],
                response_format=LLMResult,
            )
        except (AttributeError, TypeError, BadRequestError):
            return None
        parsed = parsed_response.choices[0].message.parsed if parsed_response.choices else None
        if isinstance(parsed, LLMResult):
            if not parsed.cover_letter.strip() or not parsed.about_me.strip():
                raise ValueError("AI service returned incomplete content.")
            parsed.relevant_skills = [
                skill.strip()
                for skill in parsed.relevant_skills
                if isinstance(skill, str) and skill.strip()
            ]
            return parsed
        return None
