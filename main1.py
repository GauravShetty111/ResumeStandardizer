from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter
import os

# ---------------- WATERMARK CREATOR ----------------

def create_image_watermark(image_path, opacity=0.025, scale=3.0):
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    img = ImageReader(image_path)
    img_w, img_h = img.getSize()

    new_w = img_w * scale
    new_h = img_h * scale

    x = (width - new_w) / 2
    y = (height - new_h) / 2

    c.saveState()
    c.setFillAlpha(opacity)
    c.drawImage(img, x, y, width=new_w, height=new_h, mask="auto")
    c.restoreState()

    c.save()
    buffer.seek(0)
    return buffer

# ---------------- APPLY WATERMARK TO SINGLE PDF ----------------

def add_image_watermark_to_pdf_inplace(pdf_path, image_path, opacity=0.25, scale=3.0):
    print(f"[INFO] Watermarking: {pdf_path}")

    reader = PdfReader(pdf_path)
    writer = PdfWriter()

    watermark_buffer = create_image_watermark(image_path, opacity, scale)
    watermark_pdf = PdfReader(watermark_buffer)
    watermark_page = watermark_pdf.pages[0]

    for page in reader.pages:
        page.merge_page(watermark_page)
        writer.add_page(page)

    # overwrite same file
    with open(pdf_path, "wb") as f:
        writer.write(f)

    print(f"[SUCCESS] Updated: {pdf_path}")

# ---------------- PROCESS FOLDER ----------------

def watermark_folder(folder_path, image_path, opacity=0.25, scale=3.0):
    print(f"[INFO] Scanning folder: {folder_path}")

    for file in os.listdir(folder_path):
        if file.lower().endswith(".pdf"):
            pdf_path = os.path.join(folder_path, file)
            add_image_watermark_to_pdf_inplace(
                pdf_path,
                image_path,
                opacity,
                scale
            )

    print("[DONE] All PDFs watermarked")

# ---------------- RUN ----------------

watermark_folder(
    folder_path="OutputFolder",                 # folder containing PDFs
    image_path="refernce/logoBlack.png", # watermark image
    opacity=0.25,
    scale=0.3
)
