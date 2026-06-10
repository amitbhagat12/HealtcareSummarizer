
# import re
# from typing import Dict, Tuple


# class PIIMasker:
#     """
#     Beginner-friendly PII masker.

#     This masks common PII locally before sending text to Gemini:
#     - Email
#     - Phone number
#     - Aadhaar-like number
#     - Date of birth
#     - Patient ID / MRN
#     - Patient name
#     - Address

#     Note:
#     This is regex-based and for beginner/demo use only.
#     """

#     def __init__(self):
#         self.entity_map = {}
#         self.counter = 1

#     def _create_placeholder(self, entity_type: str, value: str) -> str:
#         placeholder = f"[{entity_type}_{self.counter}]"
#         self.entity_map[placeholder] = value
#         self.counter += 1
#         return placeholder

#     def _mask_pattern(self, text: str, pattern: str, entity_type: str) -> str:
#         def replacer(match):
#             value = match.group(0)
#             return self._create_placeholder(entity_type, value)

#         return re.sub(pattern, replacer, text, flags=re.IGNORECASE)

#     def mask_text(self, text: str) -> Tuple[str, Dict[str, str]]:
#         """
#         Mask PII from original text.

#         Returns:
#             masked_text, entity_map
#         """

#         self.entity_map = {}
#         self.counter = 1

#         masked_text = text

#         # Email
#         masked_text = self._mask_pattern(
#             masked_text,
#             r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
#             "EMAIL"
#         )

#         # Indian phone numbers
#         masked_text = self._mask_pattern(
#             masked_text,
#             r"\b(?:\+91[\-\s]?)?[6-9]\d{9}\b",
#             "PHONE"
#         )

#         # Aadhaar-like number
#         masked_text = self._mask_pattern(
#             masked_text,
#             r"\b\d{4}\s?\d{4}\s?\d{4}\b",
#             "AADHAAR"
#         )

#         # DOB / Date of Birth
#         masked_text = self._mask_pattern(
#             masked_text,
#             r"\b(?:DOB|Date of Birth)\s*[:\-]?\s*\d{1,2}[\/\-]\d{1,2}[\/\-]\d{2,4}\b",
#             "DOB"
#         )

#         # Patient ID / Patient No / MRN
#         masked_text = self._mask_pattern(
#             masked_text,
#             r"\b(?:Patient ID|Patient No|MRN)\s*[:\-]?\s*[A-Za-z0-9\-\/]+\b",
#             "PATIENT_ID"
#         )

#         # Patient Name / Name
#         masked_text = self._mask_pattern(
#             masked_text,
#             r"\b(?:Patient Name|Name)\s*[:\-]?\s*[A-Z][a-z]+(?:\s[A-Z][a-z]+)+\b",
#             "NAME"
#         )

#         # Address line
#         masked_text = self._mask_pattern(
#             masked_text,
#             r"\bAddress\s*[:\-]?\s*.+",
#             "ADDRESS"
#         )

#         return masked_text, self.entity_map

#     def unmask_text(self, text: str, entity_map: Dict[str, str]) -> str:
#         """
#         Replace placeholders with original PII locally.
#         """

#         unmasked_text = text

#         for placeholder, original_value in entity_map.items():
#             unmasked_text = unmasked_text.replace(placeholder, original_value)

#         return unmasked_text


from typing import Dict, Tuple
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine
from presidio_anonymizer.entities import OperatorConfig


class PIIMasker:
    """
    Production-grade PII masker using Microsoft Presidio.
    """

    def __init__(self):
        # Initialize Presidio engines
        self.analyzer = AnalyzerEngine()
        self.anonymizer = AnonymizerEngine()

    def mask_text(self, text: str) -> Tuple[str, Dict[str, str]]:
        """
        Detect and mask PII using Presidio.

        Returns:
            masked_text, entity_map
        """

        # Step 1: Detect PII
        results = self.analyzer.analyze(text=text, language="en")

        entity_map = {}
        operators = {}

        # Step 2: Create placeholder mapping
        for i, result in enumerate(results):
            entity_type = result.entity_type
            start = result.start
            end = result.end

            original_value = text[start:end]
            placeholder = f"[{entity_type}_{i+1}]"

            entity_map[placeholder] = original_value

            # Define replacement rule
            operators[entity_type] = OperatorConfig(
                "replace",
                {"new_value": placeholder}
            )

        # Step 3: Apply anonymization
        anonymized_result = self.anonymizer.anonymize(
            text=text,
            analyzer_results=results,
            operators=operators
        )

        masked_text = anonymized_result.text

        return masked_text, entity_map

    def unmask_text(self, text: str, entity_map: Dict[str, str]) -> str:
        """
        Restore original PII using mapping.
        """

        unmasked_text = text

        for placeholder, original_value in entity_map.items():
            unmasked_text = unmasked_text.replace(placeholder, original_value)

        return unmasked_text