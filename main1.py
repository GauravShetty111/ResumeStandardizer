from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from pypdf import PdfReader, PdfWriter
import os

def create_image_watermark(image_path, opacity=0.3, scale=0.3):
    """
    Creates a one-page PDF with a centered, semi-transparent image watermark.
    Returns: BytesIO buffer of the watermark PDF.
    """
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Load image
    img = ImageReader(image_path)
    img_width, img_height = img.getSize()

    # Scale image
    new_width = img_width * scale
    new_height = img_height * scale

    # Position: center of page
    x = (width - new_width) / 2
    y = (height - new_height) / 2

    # Set opacity (ReportLab uses alpha via `setFillColor` trick or direct graphics state)
    c.saveState()
    c.setFillColorRGB(1, 1, 1, alpha=0)  # dummy
    c.setFillAlpha(opacity)  # This controls transparency
    c.drawImage(img, x, y, width=new_width, height=new_height, mask='auto')
    c.restoreState()

    c.save()
    buffer.seek(0)
    return buffer

def add_image_watermark_to_pdf(input_path, image_path, output_path=None, opacity=0.3, scale=0.3):
    """
    Adds an image watermark to all pages of a PDF.
    If output_path is None or empty, auto-generates one.
    """
    if not output_path or output_path.strip() == "":
        name, ext = os.path.splitext(input_path)
        output_path = f"{name}_watermarked{ext}"

    reader = PdfReader(input_path)
    writer = PdfWriter()

    # Generate watermark PDF with image
    watermark_buffer = create_image_watermark(image_path, opacity=opacity, scale=scale)
    watermark_pdf = PdfReader(watermark_buffer)

    # Merge onto every page
    for page in reader.pages:
        page.merge_page(watermark_pdf.pages[0])
        writer.add_page(page)

    with open(output_path, "wb") as f:
        writer.write(f)

    print(f"Watermarked PDF saved to: {output_path}")


add_image_watermark_to_pdf(
    input_path="Resume/OutputResume.pdf",
    image_path="Resume/logo.jpg",                 
    output_path="",                        
    opacity=0.25,                          
    scale=3.0                             
)

