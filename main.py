import nbformat
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer,
    Preformatted, Image
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
import base64
import io
import sys


class NB2PDFAgent:
    def __init__(self, notebook_path, output_pdf):
        self.notebook_path = notebook_path
        self.output_pdf = output_pdf
        self.styles = getSampleStyleSheet()

    def load_notebook(self):
        # Load notebook in text mode with utf-8 encoding
        with open(self.notebook_path, "r", encoding="utf-8") as f:
            return nbformat.read(f, as_version=4)

    def parse(self, nb):
        elements = []

        # Title
        elements.append(Paragraph("Notebook Report", self.styles["Title"]))
        elements.append(Spacer(1, 12))

        for cell in nb.cells:

            # Markdown
            if cell.cell_type == "markdown":
                elements.extend(self.handle_markdown(cell.source))

            # Code
            elif cell.cell_type == "code":
                elements.extend(self.handle_code(cell))

        return elements

    def handle_markdown(self, text):
        elements = []

        for line in text.split("\n"):
            if line.startswith("# "):
                elements.append(Paragraph(line[2:], self.styles["Heading1"]))
            elif line.startswith("## "):
                elements.append(Paragraph(line[3:], self.styles["Heading2"]))
            elif line.startswith("### "):
                elements.append(Paragraph(line[4:], self.styles["Heading3"]))
            else:
                elements.append(Paragraph(line, self.styles["Normal"]))

            elements.append(Spacer(1, 8))

        return elements

    def handle_code(self, cell):
        elements = []

        # Code block
        elements.append(Preformatted(cell.source, self.styles["Code"]))
        elements.append(Spacer(1, 8))

        # Outputs
        for output in cell.get("outputs", []):
            elements.extend(self.handle_output(output))

        return elements

    def handle_output(self, output):
        elements = []

        if output.output_type == "stream":
            elements.append(Preformatted(output.text, self.styles["Normal"]))

        elif output.output_type in ["execute_result", "display_data"]:
            data = getattr(output, "data", {})
            if "text/plain" in data:
                elements.append(Preformatted(data["text/plain"], self.styles["Normal"]))

            if "image/png" in data:
                try:
                    image_data = base64.b64decode(data["image/png"])
                    image_stream = io.BytesIO(image_data)
                    elements.append(Image(image_stream, width=400, height=300))
                except Exception as e:
                    elements.append(Preformatted(f"[Image decoding error]: {e}", self.styles["Normal"]))

        elif output.output_type == "error":
            error_text = "\n".join(output.get("traceback", []))
            elements.append(Preformatted(error_text, self.styles["Normal"]))

        elements.append(Spacer(1, 10))
        return elements

    def generate_pdf(self):
        nb = self.load_notebook()
        elements = self.parse(nb)
        # Generate PDF in proper binary mode
        doc = SimpleDocTemplate(self.output_pdf, pagesize=A4)
        doc.build(elements)
        print(f"PDF generated successfully: {self.output_pdf}")


# CLI
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python nb2pdf_agent.py input.ipynb output.pdf")
        sys.exit(1)

    agent = NB2PDFAgent(sys.argv[1], sys.argv[2])
    agent.generate_pdf()