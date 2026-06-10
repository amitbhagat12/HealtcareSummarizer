# import os

# # ✅ MUST be first — before ANY other import
# os.environ["TRANSFORMERS_OFFLINE"] = "1" # Forces HuggingFace to run offline (no internet download)
# os.environ["HF_HUB_OFFLINE"] = "1"       # Prevents model download from HF Hub
# os.environ["TRANSFORMERS_NO_TORCHVISION"] = "1"   # Avoids torchvision dependency errors
# os.environ["TRANSFORMERS_VERBOSITY"] = "error"    # Suppresses warnings/logs

# # ✅ Optional but good
# os.environ["CURL_CA_BUNDLE"] = ""
# os.environ["REQUESTS_CA_BUNDLE"] = ""

# import logging
# logging.getLogger("transformers").setLevel(logging.ERROR)
# import streamlit as st

# PDF_PATH = "data/HealthCare_Reports.pdf"

# st.set_page_config(
#     page_title="Healthcare PII-safe RAG Summarizer",
#     page_icon="🏥",
#     layout="wide"
# )

# st.title("🏥 Healthcare PII-safe RAG Summarizer")
# st.write("Processing predefined healthcare PDF (no upload required)")

# if st.button("Generate Summary"):
#     with st.spinner("Processing PDF, masking PII, and summarizing..."):
#         try:
#             # ✅ MOVE IMPORT HERE
#             from src.summarization_pipeline import HealthcareSummarizationPipeline

#             st.write("✅ Creating pipeline...")

#             pipeline = HealthcareSummarizationPipeline()

#             st.write("✅ Running summarization...")

#             result = pipeline.summarize_pdf(PDF_PATH)

#             st.success("✅ Done!")

#             st.subheader("Document Statistics")

#             col1, col2 = st.columns(2)

#             with col1:
#                 st.metric("Original Word Count", result["original_word_count"])

#             with col2:
#                 st.metric("Target Summary Words", result["target_summary_words"])

#             st.subheader("Final Summary With PII Restored")
#             st.write(result["final_summary"])

#         except Exception as e:
#             st.error(f"Error: {e}")


import os

# ✅ MUST be first
os.environ["TRANSFORMERS_OFFLINE"] = "1"
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["TRANSFORMERS_NO_TORCHVISION"] = "1"
os.environ["TRANSFORMERS_VERBOSITY"] = "error"

os.environ["CURL_CA_BUNDLE"] = ""
os.environ["REQUESTS_CA_BUNDLE"] = ""

import logging
logging.getLogger("transformers").setLevel(logging.ERROR)

import streamlit as st

PDF_PATH = "data/HealthCare_Reports.pdf"

# ✅ Page Config
st.set_page_config(
    page_title="PII-Safe Healthcare Summarizer",
    page_icon="🏥",
    layout="wide"
)

# ✅ Sidebar
with st.sidebar:
    st.header("⚙️ Settings")
    st.info("This app summarizes healthcare PDFs with **PII protection**.")
    
    show_debug = st.checkbox("Show Debug Info (Masked Data)", value=False)

    st.markdown("---")
    st.markdown("**Pipeline Steps:**")
    st.markdown("""
    1. Load PDF  
    2. Mask PII  
    3. Split Text  
    4. Summarize  
    5. Unmask Output
    """)

# ✅ Main Title
st.title("🏥 PII-Safe Healthcare Summarizer")
st.write("Generate a **10% concise summary** of a healthcare report while preserving privacy.")

# ✅ Action Button
if st.button("🚀 Generate Summary"):

    progress = st.progress(0)

    with st.spinner("Processing... Please wait"):

        try:
            from src.summarization_pipeline import HealthcareSummarizationPipeline

            # Step 1
            st.write("✅ Initializing pipeline...")
            pipeline = HealthcareSummarizationPipeline()
            progress.progress(20)

            # Step 2
            st.write("✅ Running summarization...")
            result = pipeline.summarize_pdf(PDF_PATH)
            progress.progress(80)

            # ✅ Finish
            progress.progress(100)
            st.success("✅ Summary Generated Successfully!")

            # ✅ Stats Section
            st.subheader("📊 Document Statistics")
            col1, col2 = st.columns(2)

            col1.metric("Original Words", result["original_word_count"])
            col2.metric("Target Summary Words", result["target_summary_words"])

            # ✅ Output Section
            st.subheader("📝 Final Summary (PII Restored)")
            st.write(result["final_summary"])

            # ✅ Download Button
            st.download_button(
                label="📥 Download Summary",
                data=result["final_summary"],
                file_name="summary.txt",
                mime="text/plain"
            )

            # ✅ Debug Section
            if show_debug:
                st.subheader("⚙️ Debug Information")

                with st.expander("🔒 Masked Text"):
                    st.write(result.get("masked_text", "Not available"))

                with st.expander("🧠 Entity Mapping"):
                    st.write(result.get("entity_map", {}))

        except Exception as e:
            st.error(f"❌ Error: {e}")
