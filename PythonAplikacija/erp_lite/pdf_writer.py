class SimplePdfWriter:
    @staticmethod
    def escape(text):
        return str(text).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    @staticmethod
    def create_pdf(file_path, title, lines):
        y = 800
        content = ["BT", "/F1 16 Tf", f"50 {y} Td", f"({SimplePdfWriter.escape(title)}) Tj"]
        y -= 28
        content.append("/F1 10 Tf")
        for line in lines:
            safe_line = SimplePdfWriter.escape(line)
            content.append(f"50 {y} Td")
            content.append(f"({safe_line}) Tj")
            content.append(f"-50 {-y} Td")
            y -= 15
            if y < 50:
                break
        content.append("ET")
        stream = "\n".join(content)

        objects = []
        objects.append("1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj")
        objects.append("2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj")
        objects.append("3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >> endobj")
        objects.append("4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj")
        objects.append(f"5 0 obj << /Length {len(stream.encode('latin-1', errors='replace'))} >> stream\n{stream}\nendstream endobj")

        pdf = "%PDF-1.4\n"
        offsets = [0]
        for obj in objects:
            offsets.append(len(pdf.encode("latin-1", errors="replace")))
            pdf += obj + "\n"
        xref_position = len(pdf.encode("latin-1", errors="replace"))
        pdf += f"xref\n0 {len(objects) + 1}\n"
        pdf += "0000000000 65535 f \n"
        for offset in offsets[1:]:
            pdf += f"{offset:010d} 00000 n \n"
        pdf += f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_position}\n%%EOF"

        with open(file_path, "wb") as file:
            file.write(pdf.encode("latin-1", errors="replace"))
