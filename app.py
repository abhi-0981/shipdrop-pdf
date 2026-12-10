
from flask import Flask, render_template, request, send_file
import fitz
import os
import tempfile
from datetime import datetime

app = Flask(__name__)

# =========================================================
# CONFIGURATION
# =========================================================

RIGHT_LOGO_FILE = os.path.join(
    app.root_path,
    "logo.png"
)

RIGHT_COVER_RECT = fitz.Rect(235, 10, 300, 45)
RIGHT_LOGO_RECT = fitz.Rect(150, 13, 300, 43)

LEFT_COVER_RECT = fitz.Rect(5, 5, 150, 48)
LEFT_LOGO_RECT = fitz.Rect(5, 5, 150, 48)

OLD_PHONE = "8766066070, 0141-4797120"
NEW_PHONE = "+91-9116012366"

NEW_COURIER_NAME = "Courier: ParcelDrop Services"


# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def home():
    return render_template("index.html")


# =========================================================
# OPTION 1 - MULTIPLE PDF PROCESSING
# =========================================================

@app.route("/upload", methods=["POST"])
def upload():

    pdf_files = request.files.getlist("pdf")
    left_logo = request.files.get("left_logo")

    # Validate PDF selection
    pdf_files = [
        pdf_file
        for pdf_file in pdf_files
        if pdf_file and pdf_file.filename
    ]

    if not pdf_files:
        return "Please select at least one PDF.", 400

    if not os.path.isfile(RIGHT_LOGO_FILE):
        return "Right logo file logo.png not found.", 500

    # Read optional left logo
    left_logo_data = None

    if left_logo and left_logo.filename:
        left_logo_data = left_logo.read()

        if not left_logo_data:
            return "Invalid left logo file.", 400

    final_pdf = fitz.open()

    try:

        # Process every uploaded PDF
        for pdf_file in pdf_files:

            pdf_data = pdf_file.read()

            if not pdf_data:
                continue

            source_pdf = fitz.open(
                stream=pdf_data,
                filetype="pdf"
            )

            try:

                # Process every page
                for page in source_pdf:

                    # -------------------------------------
                    # RIGHT LOGO REPLACEMENT
                    # -------------------------------------

                    page.draw_rect(
                        RIGHT_COVER_RECT,
                        fill=(1, 1, 1),
                        width=0
                    )

                    page.insert_image(
                        RIGHT_LOGO_RECT,
                        filename=RIGHT_LOGO_FILE,
                        keep_proportion=True,
                        overlay=True
                    )

                    # -------------------------------------
                    # OPTIONAL LEFT LOGO
                    # -------------------------------------

                    if left_logo_data:

                        page.draw_rect(
                            LEFT_COVER_RECT,
                            fill=(1, 1, 1),
                            width=0
                        )

                        page.insert_image(
                            LEFT_LOGO_RECT,
                            stream=left_logo_data,
                            keep_proportion=True,
                            overlay=True
                        )

                    # -------------------------------------
                    # PHONE NUMBER REPLACEMENT
                    # -------------------------------------

                    matches = page.search_for(OLD_PHONE)

                    for rect in matches:

                        redact_rect = fitz.Rect(
                            rect.x0,
                            rect.y0,
                            rect.x1,
                            rect.y1 - 2
                        )

                        page.add_redact_annot(
                            redact_rect,
                            fill=(1, 1, 1)
                        )

                    if matches:

                        page.apply_redactions()

                        for rect in matches:

                            page.insert_text(
                                fitz.Point(
                                    rect.x0,
                                    rect.y1 - 2
                                ),
                                NEW_PHONE,
                                fontsize=6.5,
                                fontname="Times-Roman"
                            )

                # Add pages to final merged PDF
                final_pdf.insert_pdf(source_pdf)

            finally:
                source_pdf.close()

        # ---------------------------------------------
        # CHECK OUTPUT
        # ---------------------------------------------

        if final_pdf.page_count == 0:
            return "No valid PDF pages found.", 400

        # ---------------------------------------------
        # OUTPUT FILENAME
        # ---------------------------------------------

        current_date = datetime.now().strftime("%d-%m-%Y")

        download_filename = (
            f"ParcelDrop-Label-{current_date}.pdf"
        )

        # ---------------------------------------------
        # SAVE OUTPUT
        # ---------------------------------------------

        temp_output = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        )

        output_path = temp_output.name
        temp_output.close()

        final_pdf.save(
            output_path,
            garbage=4,
            deflate=True,
            clean=True
        )

        response = send_file(
            output_path,
            as_attachment=True,
            download_name=download_filename,
            mimetype="application/pdf"
        )

        @response.call_on_close
        def cleanup():

            if os.path.exists(output_path):
                try:
                    os.remove(output_path)
                except Exception:
                    pass

        return response

    except Exception as e:

        app.logger.exception("PDF processing failed")

        return f"Error processing PDF: {str(e)}", 500

    finally:
        final_pdf.close()


# =========================================================
# OPTION 3 - COURIER NAME CONVERTER
# SEPARATE PDF DOWNLOAD
# =========================================================

@app.route("/courier-upload", methods=["POST"])
def courier_upload():

    courier_file = request.files.get("courier_pdf")

    # ---------------------------------------------
    # VALIDATION
    # ---------------------------------------------

    if not courier_file or not courier_file.filename:
        return "Please select a Courier PDF.", 400

    if not courier_file.filename.lower().endswith(".pdf"):
        return "Please upload a valid PDF file.", 400

    pdf_data = courier_file.read()

    if not pdf_data:
        return "Uploaded PDF is empty.", 400

    courier_pdf = None
    output_path = None

    try:

        courier_pdf = fitz.open(
            stream=pdf_data,
            filetype="pdf"
        )

        changed_count = 0

        # ---------------------------------------------
        # PROCESS EVERY PAGE
        # ---------------------------------------------

        for page in courier_pdf:

            replacements = []

            blocks = page.get_text("dict")["blocks"]

            for block in blocks:

                if "lines" not in block:
                    continue

                for line in block["lines"]:

                    spans = line.get("spans", [])

                    line_text = "".join(
                        span["text"] for span in spans
                    )

                    # Find Courier line only
                    if not line_text.strip().lower().startswith(
                        "courier:"
                    ):
                        continue

                    if not spans:
                        continue

                    # Get complete Courier line rectangle
                    rect = fitz.Rect(spans[0]["bbox"])

                    for span in spans[1:]:
                        rect |= fitz.Rect(span["bbox"])

                    first_span = spans[0]

                    replacements.append({
                        "rect": rect,
                        "origin": first_span["origin"],
                        "fontsize": first_span["size"]
                    })

            # -----------------------------------------
            # REDACT OLD COURIER TEXT
            # -----------------------------------------

            for item in replacements:

                rect = item["rect"]

                page.add_redact_annot(
                    rect,
                    fill=(1, 1, 1)
                )

            if replacements:

                page.apply_redactions()

                # -------------------------------------
                # INSERT NEW COURIER NAME
                # -------------------------------------

                for item in replacements:

                    rect = item["rect"]

                    # Find nearest text on the right
                    # to avoid overlapping other fields

                    max_x = page.rect.width - 10

                    for block in page.get_text("dict")["blocks"]:

                        if "lines" not in block:
                            continue

                        for line in block["lines"]:

                            for span in line.get("spans", []):

                                other_rect = fitz.Rect(
                                    span["bbox"]
                                )

                                same_row = (
                                    other_rect.y1 > rect.y0 - 2
                                    and other_rect.y0 < rect.y1 + 2
                                )

                                is_right_side = (
                                    other_rect.x0 > rect.x1 + 1
                                )

                                if same_row and is_right_side:

                                    max_x = min(
                                        max_x,
                                        other_rect.x0 - 3
                                    )

                    available_width = max_x - rect.x0

                    font_size = item["fontsize"]

                    # Reduce font size if required
                    while font_size > 4.5:

                        text_width = fitz.get_text_length(
                            NEW_COURIER_NAME,
                            fontname="hebo",
                            fontsize=font_size
                        )

                        if text_width <= available_width:
                            break

                        font_size -= 0.2

                    text_width = fitz.get_text_length(
                        NEW_COURIER_NAME,
                        fontname="hebo",
                        fontsize=font_size
                    )

                    if text_width > available_width:

                        raise ValueError(
                            "Not enough space for the new courier name."
                        )

                    page.insert_text(
                        fitz.Point(*item["origin"]),
                        NEW_COURIER_NAME,
                        fontsize=font_size,
                        fontname="hebo",
                        color=(0, 0, 0),
                        overlay=True
                    )

                    changed_count += 1

        # ---------------------------------------------
        # CHECK COURIER FIELD
        # ---------------------------------------------

        if changed_count == 0:

            return (
                "Courier name field not found in this PDF.",
                400
            )

        # ---------------------------------------------
        # SEPARATE OUTPUT FILENAME
        # ---------------------------------------------

        current_date = datetime.now().strftime("%d-%m-%Y")

        download_filename = (
            f"ParcelDrop-Services-{current_date}.pdf"
        )

        # ---------------------------------------------
        # SAVE SEPARATE PDF
        # ---------------------------------------------

        temp_output = tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".pdf"
        )

        output_path = temp_output.name
        temp_output.close()

        courier_pdf.save(
            output_path,
            garbage=4,
            deflate=True,
            clean=True
        )

        # ---------------------------------------------
        # SEND DOWNLOAD
        # ---------------------------------------------

        response = send_file(
            output_path,
            as_attachment=True,
            download_name=download_filename,
            mimetype="application/pdf"
        )

        @response.call_on_close
        def cleanup():

            if output_path and os.path.exists(output_path):

                try:
                    os.remove(output_path)
                except Exception:
                    pass

        return response

    except Exception as e:

        app.logger.exception("Courier PDF processing failed")

        return f"Courier PDF Error: {str(e)}", 500

    finally:

        if courier_pdf is not None:
            courier_pdf.close()


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=True
    )
