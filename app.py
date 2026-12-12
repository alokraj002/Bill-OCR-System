import streamlit as st
import pandas as pd
from pathlib import Path
from tempfile import NamedTemporaryFile
from pdf_processor import pdf_to_images
from ocr_engine import run_ocr
from bill_extractor import extract_bill_data

st.set_page_config(page_title="BillVision AI", page_icon="🧾", layout="wide")
st.title("🧾 BillVision AI")
st.caption("GPU-powered bill OCR and structured data extraction")

st.info("This application requires a compatible NVIDIA GPU and CUDA-enabled PaddlePaddle installation. CPU mode is intentionally not supported.")

uploaded = st.file_uploader("Upload a bill", type=["png", "jpg", "jpeg", "webp", "pdf"])

if uploaded:
    suffix = Path(uploaded.name).suffix.lower()
    with NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded.getvalue())
        input_path = Path(tmp.name)

    try:
        with st.spinner("Processing bill on GPU..."):
            if suffix == ".pdf":
                images = pdf_to_images(input_path)
            else:
                images = [str(input_path)]

            all_text = []
            for image_path in images:
                all_text.extend(run_ocr(image_path))

            extracted = extract_bill_data(all_text)

        st.success("OCR processing completed.")
        left, right = st.columns(2)
        with left:
            st.subheader("Extracted bill details")
            st.json(extracted["summary"])
        with right:
            st.subheader("Detected text")
            st.text_area("OCR output", "\n".join(all_text), height=350)

        st.subheader("Detected line items")
        items_df = pd.DataFrame(extracted["items"], columns=["Description", "Amount"])
        st.dataframe(items_df, use_container_width=True)

        export_df = pd.DataFrame([extracted["summary"]])
        st.download_button(
            "Download extracted data (CSV)",
            data=export_df.to_csv(index=False).encode("utf-8"),
            file_name="bill_summary.csv",
            mime="text/csv",
        )
        st.download_button(
            "Download OCR text",
            data="\n".join(all_text).encode("utf-8"),
            file_name="bill_ocr.txt",
            mime="text/plain",
        )
    except Exception as exc:
        st.error(f"Processing failed: {exc}")
        st.caption("Check that CUDA, the NVIDIA driver, and the GPU-enabled PaddlePaddle package are correctly installed.")
    finally:
        try:
            input_path.unlink(missing_ok=True)
        except Exception:
            pass
