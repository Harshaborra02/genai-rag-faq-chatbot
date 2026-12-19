import os
import io
import base64
import pandas as pd
import matplotlib.pyplot as plt
from django.shortcuts import render
from django.core.files.storage import FileSystemStorage
from PyPDF2 import PdfReader
import camelot

def pdf_upload_view(request):
    context = {}

    if request.method == "POST" and request.FILES.get("pdf_file"):
        pdf_file = request.FILES["pdf_file"]

        fs = FileSystemStorage()
        filename = fs.save(pdf_file.name, pdf_file)
        uploaded_file_path = fs.path(filename)

        # ✅ Extract text
        pdf_text = ""
        with open(uploaded_file_path, "rb") as f:
            reader = PdfReader(f)
            for page in reader.pages:
                pdf_text += page.extract_text() or ""

        request.session["pdf_text"] = pdf_text
        context["uploaded"] = True
        context["pdf_preview"] = pdf_text[:1000] + "..." if len(pdf_text) > 1000 else pdf_text

        # ✅ Extract tables using Camelot
        tables = camelot.read_pdf(uploaded_file_path, pages="all")
        if tables:
            df = tables[0].df  # take first table
            df.columns = df.iloc[0]  # set first row as header
            df = df.drop(0).reset_index(drop=True)

            # Try to convert numeric columns
            for col in df.columns:
                try:
                    df[col] = pd.to_numeric(df[col].str.replace(",", ""), errors="ignore")
                except:
                    pass

            # ✅ Create a graph
            img = io.BytesIO()
            df.plot(kind="bar", x=df.columns[0], figsize=(6,4))
            plt.title("Financial Report Chart")
            plt.tight_layout()
            plt.savefig(img, format="png")
            plt.close()
            img.seek(0)

            graph_url = base64.b64encode(img.getvalue()).decode("utf-8")
            context["graph"] = graph_url

    return render(request, "pdf_qa.html", context)
