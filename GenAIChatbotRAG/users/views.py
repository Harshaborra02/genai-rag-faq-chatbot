from django.shortcuts import render
from django.contrib import messages
from .forms import UserRegistrationForm
from .models import UserRegistrationModel
from django.conf import settings
import os

# =========================================================
# User Registration
# =========================================================
def UserRegistrations(request):

    if request.method == 'POST':

        form = UserRegistrationForm(request.POST)

        if form.is_valid():

            print('Data is Valid')

            form.save()

            messages.success(
                request,
                'You have been successfully registered'
            )

            return render(
                request,
                'UserRegistrations.html',
                {'form': form}
            )

        else:

            messages.success(
                request,
                'Email or Mobile Already Existed'
            )

            print("Invalid form")

    else:

        form = UserRegistrationForm()

    return render(
        request,
        'UserRegistrations.html',
        {'form': form}
    )


# =========================================================
# User Login
# =========================================================
def UserLoginCheck(request):

    if request.method == "POST":

        loginid = request.POST.get('loginid')

        pswd = request.POST.get('pswd')

        print("Login ID = ", loginid, ' Password = ', pswd)

        try:

            check = UserRegistrationModel.objects.get(
                loginid=loginid,
                password=pswd
            )

            status = check.status

            print('Status is = ', status)

            if status == "activated":

                request.session['id'] = check.id
                request.session['loggeduser'] = check.name
                request.session['loginid'] = loginid
                request.session['email'] = check.email

                print("User id At", check.id, status)

                return render(
                    request,
                    'users/UserHomePage.html',
                    {}
                )

            else:

                messages.success(
                    request,
                    'Your Account Not at activated'
                )

                return render(request, 'UserLogin.html')

        except Exception as e:

            print('Exception is ', str(e))

            pass

        messages.success(
            request,
            'Invalid Login id and password'
        )

    return render(request, 'UserLogin.html', {})


# =========================================================
# User Home
# =========================================================
def UserHome(request):

    return render(
        request,
        'users/UserHomePage.html',
        {}
    )


# =========================================================
# PDF Question Answering
# =========================================================
from django.core.files.storage import FileSystemStorage
from PyPDF2 import PdfReader
from transformers import pipeline

# Load Q&A model once
qa_pipeline = pipeline(
    "question-answering",
    model="distilbert-base-cased-distilled-squad"
)


def pdf_upload_view(request):

    context = {}

    # Handle PDF Upload
    if request.method == "POST" and request.FILES.get("pdf_file"):

        pdf_file = request.FILES["pdf_file"]

        # Save uploaded PDF
        fs = FileSystemStorage()

        filename = fs.save(
            pdf_file.name,
            pdf_file
        )

        uploaded_file_path = fs.path(filename)

        # Extract PDF Text
        pdf_text = ""

        with open(uploaded_file_path, "rb") as f:

            reader = PdfReader(f)

            for page in reader.pages:

                pdf_text += page.extract_text() or ""

        # Save in session
        request.session["pdf_text"] = pdf_text

        context["uploaded"] = True

        context["pdf_preview"] = (
            pdf_text[:1000] + "..."
            if len(pdf_text) > 1000
            else pdf_text
        )

    # Handle Question Answering
    elif request.method == "POST" and "question" in request.POST:

        pdf_text = request.session.get("pdf_text", "")

        if not pdf_text:

            context["error"] = "Please upload a PDF first."

        else:

            question = request.POST.get("question")

            result = qa_pipeline(
                question=question,
                context=pdf_text
            )

            context["uploaded"] = True

            context["question"] = question

            context["answer"] = result["answer"]

            context["pdf_preview"] = (
                pdf_text[:500] + "..."
                if len(pdf_text) > 500
                else pdf_text
            )

    return render(
        request,
        "users/pdf_qa.html",
        context
    )


# =========================================================
# Text Similarity
# =========================================================
from sentence_transformers import SentenceTransformer, util

# Load embedding model once
similarity_model = SentenceTransformer(
    'all-MiniLM-L6-v2'
)


def text_similarity(request):

    score = None

    text1 = text2 = ""

    embedding1_list = []

    embedding2_list = []

    if request.method == "POST":

        text1 = request.POST.get("text1", "")

        text2 = request.POST.get("text2", "")

        if text1 and text2:

            # Convert to embeddings
            embedding1 = similarity_model.encode(
                text1,
                convert_to_tensor=False
            )

            embedding2 = similarity_model.encode(
                text2,
                convert_to_tensor=False
            )

            # Save embeddings for UI display
            embedding1_list = embedding1.tolist()

            embedding2_list = embedding2.tolist()

            # Cosine similarity
            cosine_score = util.cos_sim(
                embedding1,
                embedding2
            )

            score = float(cosine_score.item())

    return render(
        request,
        "users/text_similarity.html",
        {
            "score": score,
            "text1": text1,
            "text2": text2,
            "embedding1": embedding1_list,
            "embedding2": embedding2_list,
        }
    )


# =========================================================
# Gemini AI Chat
# =========================================================
from django.views.decorators.csrf import csrf_exempt
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv(settings.BASE_DIR / ".env")
API_KEY = os.getenv("GOOGLE_API_KEY")

if API_KEY:
    genai.configure(api_key=API_KEY)
    gemini_model = genai.GenerativeModel("models/gemini-2.5-flash")
else:
    gemini_model = None


@csrf_exempt
def adv_rag_system(request):

    user_input = ""

    bot_text = ""

    bot_images = []

    if request.method == "POST":

        user_input = request.POST.get(
            "user_input",
            ""
        ).strip()

        if user_input:

            # Generate response
            response = gemini_model.generate_content(
                user_input
            )

            # Text response
            if hasattr(response, "text") and response.text:

                bot_text = response.text

            # Handle images if available
            if hasattr(response, "candidates") and response.candidates:

                parts = response.candidates[0].content.parts

                for part in parts:

                    if (
                        hasattr(part, "inline_data")
                        and part.inline_data.mime_type.startswith("image/")
                    ):

                        img_base64 = part.inline_data.data

                        bot_images.append(
                            f"data:{part.inline_data.mime_type};base64,{img_base64}"
                        )

                    if (
                        hasattr(part, "file_data")
                        and part.file_data.mime_type.startswith("image/")
                    ):

                        bot_images.append(
                            part.file_data.file_uri
                        )

    return render(
        request,
        "users/adv_rag_chat.html",
        {
            "user_input": user_input,
            "bot_text": bot_text,
            "bot_images": bot_images,
        }
    )