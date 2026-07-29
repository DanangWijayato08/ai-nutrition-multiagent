"""Token-aware nutrition chat agent."""

from __future__ import annotations

import json
from typing import Any, Dict, Iterable, List

from rag.retriever import FoodRetriever
from services.gemini_service import GeminiService
from services.prompt_loader import PromptLoader


class CustomerServiceAgent:
    MAX_HISTORY_MESSAGES = 6

    def __init__(self, gemini_service: GeminiService | None = None) -> None:
        self.retriever = FoodRetriever()
        self.gemini = gemini_service or GeminiService()
        self.system_prompt = PromptLoader().load("customer_service_prompt.md")

    def retrieve_context(self, question: str, k: int = 5) -> List[Dict[str, Any]]:
        return self.retriever.retrieve(question, k=k)

    @staticmethod
    def _recommendation_summary(recommendation: Dict[str, Any] | None) -> Dict[str, Any]:
        if not recommendation:
            return {}
        nutrition = recommendation.get("nutrition_summary", {})
        meals = recommendation.get("meal_plan", {}).get("daily_meal_plan", {})
        return {
            "goal": nutrition.get("user", {}).get("goal"),
            "target_calories": nutrition.get("target_calories"),
            "target_protein": nutrition.get("protein_target"),
            "daily_budget_idr": recommendation.get("budget", {}).get("daily_budget_idr"),
            "meal_foods": {
                meal_name: [item.get("food_name") for item in meal.get("food_list", [])]
                for meal_name, meal in meals.items()
            },
        }

    @staticmethod
    def _fallback_answer(question: str, context: List[Dict[str, Any]]) -> str:
        if not context:
            return (
                "Layanan AI sedang tidak tersedia. Pertanyaan Anda belum dapat dijawab secara generatif. "
                "Silakan coba kembali setelah kuota Gemini tersedia."
            )
        foods = ", ".join(food["name"] for food in context[:3])
        return (
            f"Layanan AI sedang menggunakan mode cadangan. Berdasarkan basis data makanan, "
            f"contoh makanan yang relevan adalah {foods}. Untuk rekomendasi personal, gunakan "
            f"halaman Recommendation agar perhitungan dilakukan dari profil Anda."
        )

    def answer(
        self,
        question: str,
        history: Iterable[Dict[str, str]] = (),
        active_recommendation: Dict[str, Any] | None = None,
    ) -> Dict[str, Any]:
        question = str(question).strip()
        if not question:
            raise ValueError("Question cannot be empty.")
        context = self.retrieve_context(question, k=5)
        recent_history = list(history)[-self.MAX_HISTORY_MESSAGES :]
        payload = {
            "active_recommendation": self._recommendation_summary(active_recommendation),
            "relevant_foods": [
                {
                    "name": food["name"],
                    "calories": food["calories"],
                    "protein": food["proteins"],
                    "fat": food["fat"],
                    "carbohydrate": food["carbohydrate"],
                }
                for food in context
            ],
            "recent_messages": recent_history,
            "question": question,
        }
        fallback = self._fallback_answer(question, context)
        answer = self.gemini.generate_response(
            system_prompt=self.system_prompt,
            user_prompt=json.dumps(payload, ensure_ascii=False, separators=(",", ":")),
            temperature=0.2,
            max_output_tokens=700,
            fallback_text=fallback,
        )
        return {
            "question": question,
            "answer": answer,
            "context": context,
            "usage": self.gemini.last_usage.__dict__,
        }

    def get_response(self, question: str, history: Iterable[Dict[str, str]] = (), active_recommendation: Dict[str, Any] | None = None):
        return self.answer(question, history, active_recommendation)
