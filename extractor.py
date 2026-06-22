import pandas as pd
from PyPDF2 import PdfReader


def extract_text(file):
    file_type = file.name.split(".")[-1].lower()

    if file_type == "pdf":
        pdf = PdfReader(file)
        text = ""

        for page in pdf.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"

        return text

    elif file_type == "txt":
        return file.read().decode("utf-8")

    elif file_type == "csv":
        df = pd.read_csv(file)
        return df.to_string()

    return ""
    
