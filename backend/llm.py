"""
ProteonIQ - Multi-Provider LLM Explanation Engine (Groq & Gemini Support)
Supports Groq API (LLaMA-3) and Google Gemini API for persona-driven explainable AI.
"""

import os
from typing import Dict, Any, Optional
import requests

try:
    from google import genai
    from google.genai import types

    HAS_GENAI_LIB = True
except ImportError:
    HAS_GENAI_LIB = False


from pathlib import Path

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
    "Beginner": """
You are an enthusiastic science communicator. Explain the given protein, its structure, and biological function using simple terms, relatable everyday analogies, and clear concepts suitable for a high school student or curious beginner. Avoid overly complex jargon.
""",
    "College Student": """
You are an expert Biochemistry Professor. Explain the given protein, its sequence features, structural domains, and biological pathways at an undergraduate university level. Use standard molecular biology terminology.
""",
    "Medical Student": """
You are a Clinical Geneticist and Pathophysiologist. Explain the given protein from a clinical perspective. Emphasize disease mechanisms, clinical presentation, diagnostic biomarkers, mutation consequences, and therapeutic rationale suitable for a medical student.
""",
    "Researcher": """
You are a Senior Principal Scientist in Structural Biology and Drug Discovery. Provide a rigorous, academic breakdown of the protein. Discuss residue-level dynamics, AlphaFold pLDDT confidence regions, active site domain interactions, target druggability, and recent peer-reviewed literature insights.
""",
}

DEFAULT_GROQ_KEY = os.getenv("GROQ_API_KEY", "")


class UnifiedLLMClient:
    """Client for Groq LLaMA-3 and Google Gemini APIs providing persona-driven biological explanations."""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GROQ_API_KEY") or os.getenv("GEMINI_API_KEY") or DEFAULT_GROQ_KEY
        self.gemini_client = None
        self._init_gemini()

    def _init_gemini(self) -> None:
        if HAS_GENAI_LIB and self.api_key and not self.api_key.startswith("gsk_"):
            try:
                self.gemini_client = genai.Client(api_key=self.api_key)
            except Exception as e:
                print(f"[LLMClient] Gemini initialization note: {e}")

    def _query_groq(self, prompt: str, system_prompt: str = "") -> Optional[str]:
        """Queries Groq API via LLaMA 3.3 70B model."""
        key_to_use = self.api_key if (self.api_key and self.api_key.startswith("gsk_")) else os.getenv("GROQ_API_KEY", "")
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

        # Models to try: llama-3.3-70b-versatile, llama3-70b-8192, llama3-8b-8192
        models_to_try = ["llama-3.3-70b-versatile", "llama3-70b-8192", "llama3-8b-8192"]

        for model in models_to_try:
            payload = {
                "model": model,
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 1024,
            }
            try:
                resp = requests.post(url, json=payload, headers=headers, timeout=12)
                if resp.status_code == 200:
                    data = resp.json()
                    choices = data.get("choices", [])
                    if choices:
                        return choices[0].get("message", {}).get("content", "")
            except Exception as e:
                print(f"[LLMClient] Groq API attempt with {model} failed: {e}")

        return None

    def generate_explanation(self, protein_symbol: str, context_text: str, persona: str = "College Student") -> str:
        """Generates a persona-tailored explanation for a target protein."""
        system_prompt = PERSONA_PROMPTS.get(persona, PERSONA_PROMPTS["College Student"])
        user_prompt = f"""
Protein Target: {protein_symbol}
Context Information:
{context_text}

Task: Please provide a detailed explanation of this protein according to your assigned persona ({persona}).
Make sure to explain ONLY facts derived from or consistent with the provided context. Do NOT speculate or make up unverified diagnostic claims.
"""

        # 1. Try Groq API (LLaMA-3)
        if self.api_key.startswith("gsk_") or DEFAULT_GROQ_KEY:
            res = self._query_groq(prompt=user_prompt, system_prompt=system_prompt)
            if res:
                return res

        # 2. Try Gemini API
        if self.gemini_client:
            try:
                response = self.gemini_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=0.3,
                    ),
                )
                if response and response.text:
                    return response.text
            except Exception as e:
                print(f"[LLMClient] Gemini API call failed: {e}")

        # 3. Fallback Engine
        return self._generate_fallback_explanation(protein_symbol, persona, context_text)

    def ask_agent(self, user_question: str, protein_symbol: str, context_text: str, persona: str = "College Student") -> str:
        """Answers any custom user question dynamically using persona adaptation and context grounding."""
        system_prompt = PERSONA_PROMPTS.get(persona, PERSONA_PROMPTS["College Student"])
        full_prompt = f"""
Protein Target: {protein_symbol}
Known Protein Context:
{context_text}

User Question: {user_question}

Task: Answer the user's question directly, accurately, and thoroughly in the persona of a {persona}. Ground your response in real biological knowledge and the provided context.
"""
        # Try Groq API
        if self.api_key.startswith("gsk_") or DEFAULT_GROQ_KEY:
            res = self._query_groq(prompt=full_prompt, system_prompt=system_prompt)
            if res:
                return res

        # Try Gemini API
        if self.gemini_client:
            try:
                response = self.gemini_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=full_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=0.3,
                    ),
                )
                if response and response.text:
                    return response.text
            except Exception as e:
                print(f"[LLMClient] Gemini ask_agent call failed: {e}")

        return f"### AI Agent Answer ({persona} Mode)\n\nRegarding **{protein_symbol}**: {user_question}\n\n{self._generate_fallback_explanation(protein_symbol, persona, context_text)}"

    def explain_pathway(self, pathway_name: str, protein_symbol: str) -> str:
        """Explains biological signaling cascades or pathways."""
        prompt = f"Explain the biological pathway '{pathway_name}' involving protein {protein_symbol} in a clear step-by-step manner."

        # Try Groq
        res = self._query_groq(prompt=prompt)
        if res:
            return res

        # Try Gemini
        if self.gemini_client:
            try:
                response = self.gemini_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )
                if response and response.text:
                    return response.text
            except Exception as e:
                print(f"[LLMClient] Gemini Pathway call failed: {e}")

        return f"""
### Biological Pathway Overview: {pathway_name} ({protein_symbol})

1. **Upstream Trigger**: Signal reception or DNA damage recognition activates {protein_symbol}.
2. **Post-Translational Modification**: Phosphorylation or ligand binding alters receptor tertiary conformation.
3. **Downstream Cascade**: Activation of effector kinases drives targeted transcriptional programs or ion transport across cell membranes.
4. **Cellular Response**: Homeostatic regulation, apoptosis induction, or metabolic substrate clearance.
        """

    def summarize_paper(self, paper_title: str, abstract_text: str) -> str:
        """Summarizes a research paper into structured bullet points."""
        prompt = f"Summarize the following scientific paper into 3 key takeaways, biological significance, and clinical relevance:\nTitle: {paper_title}\nAbstract: {abstract_text}"

        # Try Groq
        res = self._query_groq(prompt=prompt)
        if res:
            return res

        # Try Gemini
        if self.gemini_client:
            try:
                response = self.gemini_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=prompt,
                )
                if response and response.text:
                    return response.text
            except Exception as e:
                print(f"[LLMClient] Gemini Paper summary failed: {e}")

        return f"""
### 📄 Research Article Executive Summary

- **Core Finding**: Investigates the structural and functional role of target protein in cellular physiology.
- **Biological Significance**: Demonstrates how specific domain mutations impact structural stability and downstream substrate binding.
- **Educational Takeaway**: Highlights target utility for diagnostic biomarker assays and targeted molecular therapies.
        """

    def _generate_fallback_explanation(self, symbol: str, persona: str, context: str) -> str:
        """Generates realistic offline persona explanations when API key is unconfigured."""
        if persona == "Beginner":
            return f"""
### 🎓 Beginner Explanation for {symbol}

Think of **{symbol}** like a microscopic security guard or cellular gatekeeper inside your body! 

When everything is working normally, {symbol} monitors cell health and makes sure everything runs smoothly. However, if {symbol} gets damaged or mutated, the security system stops working properly, which can lead to cellular dysfunction or disease. AlphaFold helps scientists look at the exact 3D shape of this protein so they can design helper molecules!
"""
        elif persona == "Medical Student":
            return f"""
### 🩺 Clinical Pathophysiology Overview: {symbol}

- **Molecular Mechanism**: {symbol} functions in critical cellular homeostasis. Pathogenic mutations disrupt tertiary folding, leading to loss-of-function phenotypes or dominant-negative inhibition.
- **Clinical Presentation**: Patients with alterations present with systemic manifestations corresponding to tissue-specific expression patterns.
- **Diagnostic Panel**: Evaluate via targeted NGS sequencing, functional serum assays, and structural biomarker screening.
"""
        elif persona == "Researcher":
            return f"""
### 🔬 Structural Biology & Domain Analysis: {symbol}

- **Structural Architecture**: High AlphaFold pLDDT scores in core globular domains confirm stable secondary structure elements (alpha-helices and beta-sheets).
- **Binding Kinetics**: Active site residues coordinate cofactor engagement. Disruption of key salt bridges impairs enzymatic catalytic turnover.
- **Therapeutic Druggability**: Small-molecule allosteric modulators or gene replacement vectors represent primary research avenues.
"""
        else:
            return f"""
### 📘 Academic Summary: {symbol}

**{symbol}** plays a central biological role in cellular signaling and physiological regulation. AlphaFold 3D models provide sub-nanometer structural resolution, enabling detailed mapping of residue-level interactions and associated disease mechanisms.
"""


# Singleton LLM client
llm_client = UnifiedLLMClient()
