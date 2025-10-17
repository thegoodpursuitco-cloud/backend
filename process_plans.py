import fitz  # PyMuPDF
import os
from PIL import Image
import pytesseract

def convert_pdf_to_images(pdf_path, output_dir):
    doc = fitz.open(pdf_path)
    os.makedirs(output_dir, exist_ok=True)
    for page_number in range(len(doc)):
        page = doc.load_page(page_number)
        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2× upscaling
        img_path = os.path.join(output_dir, f"page_{page_number}.png")
        pix.save(img_path)
    return [os.path.join(output_dir, f) for f in sorted(os.listdir(output_dir))]

def detect_match_lines(image_path):
    # Very simple OCR to find “MATCH” text on the edges.
    img = Image.open(image_path)
    text = pytesseract.image_to_string(img)
    # Return placeholder; implement a better parser later
    return {}

def stitch_images(image_paths, positions):
    # For MVP assume positions is a dict mapping page index to (x, y) offsets
    # so you can simply paste images next to each other.
    widths, heights = zip(*(Image.open(p).size for p in image_paths))
    total_width = sum(widths)
    max_height = max(heights)
    stitched = Image.new("RGB", (total_width, max_height))
    x_offset = 0
    for img_path in image_paths:
        img = Image.open(img_path)
        stitched.paste(img, (x_offset, 0))
        x_offset += img.width
    stitched.save("stitched.png")
    return stitched

if __name__ == "__main__":
    import sys
    pdf_file = sys.argv[1]
    out_dir = "pages"
    images = convert_pdf_to_images(pdf_file, out_dir)
    # For a true MVP, align pages left‑to‑right; advanced logic will go here
    positions = {i: (i * Image.open(images[i]).width, 0) for i in range(len(images))}
    stitched = stitch_images(images, positions)
    stitched.show()

