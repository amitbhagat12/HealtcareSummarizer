from src.pdf_loader import load_pdf_text
from src.pii_masker import PIIMasker
from src.text_splitter import split_text
from src.gemini_llm import GeminiLLM


class HealthcareSummarizationPipeline:
    """
    Optimized full-document summarization with controlled API usage.
    """

    def __init__(self):
        self.masker = PIIMasker()
        self.llm = GeminiLLM()

    def summarize_pdf(self, pdf_path: str):

        # ✅ Step 1: Load PDF
        original_text = load_pdf_text(pdf_path)

        if not original_text.strip():
            raise ValueError("No text found in PDF. Scanned PDFs need OCR.")

        # ✅ Step 2: Compute summary size
        original_word_count = len(original_text.split())
        target_summary_words = max(50, int(original_word_count * 0.10))

        # ✅ Step 3: Mask PII
        masked_text, entity_map = self.masker.mask_text(original_text)

        # ✅ Step 4: Split into chunks
        chunks = split_text(masked_text)

        # ✅ ✅ FIX: Create batches (NOT per chunk)
        BATCH_SIZE = 3
        batch_summaries = []

        for i in range(0, len(chunks), BATCH_SIZE):
            batch = chunks[i:i + BATCH_SIZE]

            combined_batch = "\n\n".join(batch)

            summary = self.llm.generate_summary(
                context=combined_batch,
                target_words=120
            )

            batch_summaries.append(summary)

        # ✅ Step 5: Final summary from batch summaries
        combined_summary = "\n\n".join(batch_summaries)

        masked_summary = self.llm.generate_summary(
            context=combined_summary,
            target_words=target_summary_words
        )

        # ✅ Step 6: Unmask
        final_summary = self.masker.unmask_text(masked_summary, entity_map)

        return {
            "original_word_count": original_word_count,
            "target_summary_words": target_summary_words,
            "final_summary": final_summary
        }
