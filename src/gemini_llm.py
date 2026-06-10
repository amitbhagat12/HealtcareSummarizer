# import os
# from dotenv import load_dotenv
# import google.generativeai as genai


# class GeminiLLM:
#     """
#     Gemini LLM wrapper using google-generativeai SDK.
#     """

#     def __init__(self, model_name: str = "gemini-2.5-flash"):
#         load_dotenv()

#         api_key = os.getenv("GEMINI_API_KEY")

#         if not api_key:
#             raise ValueError("GEMINI_API_KEY not found in .env file.")

#         # ✅ Correct initialization
#         genai.configure(api_key=api_key)

#         self.model = genai.GenerativeModel(model_name)

#     def generate_summary(self, context: str, target_words: int) -> str:

#         prompt = f"""
# You are a healthcare document summarization assistant.

# Important rules:
# 1. The document contains masked PII placeholders like [NAME_1], [PHONE_2], [PATIENT_ID_3].
# 2. Do NOT remove these placeholders.
# 3. Keep placeholders exactly as they appear.
# 4. Summarize the healthcare document clearly.
# 5. The summary should be approximately {target_words} words.
# 6. Include important medical information such as:
#    - Patient details placeholders
#    - Diagnosis
#    - Symptoms
#    - Medications
#    - Lab results
#    - Treatment plan
#    - Follow-up instructions
# 7. Do not invent information.
# 8. Do not add any PII that is not present in the context.

# Masked healthcare document context:

# {context}

# Now write the summary:
# """

#         # ✅ Correct API call
#         response = self.model.generate_content(prompt)

#         return response.text


import os
from dotenv import load_dotenv
import google.generativeai as genai


class GeminiLLM:
    """
    Gemini LLM wrapper for healthcare summarization.
    Ensures safe handling of masked PII.
    """

    def __init__(self, model_name: str = "gemini-2.5-flash", temperature: float = 0.3):
        load_dotenv()

        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("❌ GEMINI_API_KEY not found in .env file.")

        # ✅ Configure Gemini
        genai.configure(api_key=api_key)

        self.model = genai.GenerativeModel(model_name)
        self.temperature = temperature

    def generate_summary(self, context: str, target_words: int) -> str:
        """
        Generate summary while preserving masked PII placeholders.
        """

        if not context.strip():
            raise ValueError("⚠️ Empty context passed to LLM.")

        prompt = f"""
You are a healthcare document summarization assistant.

STRICT RULES:
- The document contains masked PII placeholders like [NAME_1], [PHONE_2], [PATIENT_ID_3].
- DO NOT remove, modify, or hallucinate placeholders.
- Keep placeholders exactly as they appear.
- Do NOT invent any information.

TASK:
Generate a concise healthcare summary (~{target_words} words) including:
- Patient details (placeholders only)
- Symptoms
- Diagnosis
- Medications
- Lab results
- Treatment plan
- Follow-up instructions

CONTEXT:
{context}

FINAL ANSWER:
"""

        try:
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": self.temperature,
                    "max_output_tokens": 1024
                }
            )

            # ✅ Safe extraction
            if hasattr(response, "text") and response.text:
                return response.text.strip()

            return "⚠️ No summary generated."

        except Exception as e:
            return f"❌ LLM Error: {str(e)}"