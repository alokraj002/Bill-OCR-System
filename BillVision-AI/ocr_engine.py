from paddleocr import PaddleOCR
import paddle

# GPU-only configuration: fail fast rather than silently switching to CPU.
if not paddle.is_compiled_with_cuda():
    raise RuntimeError(
        "GPU-enabled PaddlePaddle is not installed. Install the CUDA-compatible "
        "paddlepaddle-gpu package as described in README.md."
    )

if not paddle.device.is_compiled_with_cuda():
    raise RuntimeError("This PaddlePaddle build does not include CUDA support.")

try:
    paddle.set_device("gpu:0")
except Exception as exc:
    raise RuntimeError(
        "Could not initialize NVIDIA GPU. Verify the NVIDIA driver and CUDA compatibility."
    ) from exc

# PaddleOCR 3.x GPU inference.
ocr = PaddleOCR(
    use_doc_orientation_classify=False,
    use_doc_unwarping=False,
    use_textline_orientation=False,
    device="gpu:0",
)

def run_ocr(image_path: str) -> list[str]:
    """Run PaddleOCR on one image and return recognized text lines."""
    results = ocr.predict(image_path)
    recognized = []

    for result in results:
        payload = getattr(result, "json", None)
        if callable(payload):
            payload = payload()
        if payload is None and isinstance(result, dict):
            payload = result

        if not isinstance(payload, dict):
            continue

        data = payload.get("res", payload)
        texts = data.get("rec_texts", []) if isinstance(data, dict) else []
        recognized.extend(str(text).strip() for text in texts if str(text).strip())

    return recognized
