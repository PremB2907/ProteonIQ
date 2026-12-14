"""
ProteonIQ - Groq LLaMA-3 Explanation Engine
Dedicated Groq API integration for persona-driven explainable AI.
Never fabricates protein-specific biological claims when the LLM provider is unavailable.
"""

import os
from pathlib import Path
from typing import Dict, Any, Optional
import requests

ENV_PATH = Path(__file__).parent.parent / ".env"
if ENV_PATH.exists():
    try:
        with open(ENV_PATH, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip().strip("'\""))
    except Exception as e:
        print(f"[LLMClient] Note: Could not load .env file: {e}")

PERSONA_PROMPTS = {
    "Beginner": "You are a science communicator. Explain the given protein using simple, accurate terms based only on the provided context.",
    "College Student": "You are a Biochemistry Professor. Explain the given protein at an undergraduate level based only on the provided context.",
    "Medical Student": "You are a Clinical Geneticist. Explain the given protein from a clinical perspective based only on the provided context.",
    "Researcher": "You are a Principal Scientist in Structural Biology. Provide a rigorous breakdown based only on the provided context.",
}


class UnifiedLLMClient:
    """Dedicated Groq API client providing persona-driven biological explanations."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY", "")

    def _query_groq(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        """Queries Groq API via LLaMA 3.3 70B model."""
        key_to_use = self.api_key or os.getenv("GROQ_API_KEY", "")
        if not key_to_use:
            return None

        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {key_to_use}",
            "Content-Type": "application/json",
        }
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        for model in ("llama-3.3-70b-versatile", "llama3-70b-8192", "llama3-8b-8192"):
            payload = {
                "model": model,
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 1024,
            }
            try:
                resp = requests.post(url, json=payload, headers=headers, timeout=12)
                if resp.status_code == 200:
                    choices = resp.json().get("choices", [])
                    if choices:
                        return choices[0].get("message", {}).get("content", "")
            except Exception as e:
                print(f"[LLMClient] Groq API attempt with {model} failed: {e}")
        return None

    def generate_explanation_with_status(
        self, protein_symbol: str, context_text: str, persona: str = "College Student"
    ) -> Dict[str, Any]:
        """Returns structured response distinguishing LLM_GENERATED, DETERMINISTIC_SUMMARY, and UNAVAILABLE."""
        system_prompt = PERSONA_PROMPTS.get(persona, PERSONA_PROMPTS["College Student"])
        user_prompt = (
            f"Protein Target: {protein_symbol}\n"
            f"Context Information:\n{context_text}\n\n"
            f"Task: Explain this protein in {persona} mode using ONLY facts from the provided context."
        )
        res = self._query_groq(prompt=user_prompt, system_prompt=system_prompt)
        if res:
            return {"status": "LLM_GENERATED", "content": res, "is_llm": True}

        if context_text and context_text.strip():
            return {
                "status": "DETERMINISTIC_SUMMARY",
                "content": f"**Deterministic Evidence Summary (LLM Provider Unavailable)**\n\nTarget: `{protein_symbol}`\n\n{context_text.strip()}",
                "is_llm": False,
            }

        return {
            "status": "UNAVAILABLE",
            "content": f"LLM provider is unavailable and no verified context was provided for {protein_symbol}.",
            "is_llm": False,
        }

    def generate_explanation(self, protein_symbol: str, context_text: str, persona: str = "College Student") -> str:
        return self.generate_explanation_with_status(protein_symbol, context_text, persona)["content"]

    def ask_agent(self, user_question: str, protein_symbol: str, context_text: str, persona: str = "College Student") -> str:
        system_prompt = PERSONA_PROMPTS.get(persona, PERSONA_PROMPTS["College Student"])
        full_prompt = (
            f"Protein Target: {protein_symbol}\nKnown Protein Context:\n{context_text}\n\n"
            f"User Question: {user_question}\n"
            f"Answer accurately in {persona} mode grounded in the provided context."
        )
        res = self._query_groq(prompt=full_prompt, system_prompt=system_prompt)
        if res:
            return res
        return f"LLM provider is unavailable. Cannot answer '{user_question}' for {protein_symbol} without an active LLM connection."

    def explain_pathway(self, pathway_name: str, protein_symbol: str) -> str:
        res = self._query_groq(
            prompt=f"Explain the biological pathway '{pathway_name}' involving protein {protein_symbol} clearly."
        )
        if res:
            return res
        return f"LLM provider is unavailable. Pathway explanation for {pathway_name} ({protein_symbol}) cannot be generated."

    def summarize_paper(self, paper_title: str, abstract_text: str) -> str:
        res = self._query_groq(
            prompt=f"Summarize this paper into 3 takeaways:\nTitle: {paper_title}\nAbstract: {abstract_text}"
        )
        if res:
            return res
        return "LLM provider is unavailable. Research paper summary cannot be generated."


llm_client = UnifiedLLMClient()
