from django.shortcuts import render
from .forms import SummarizeForm
from .models import Summary
from .ai_service import summarize_text, SummarizerError


def index(request):
    summary_result = None
    error_message = None

    if request.method == "POST":
        form = SummarizeForm(request.POST)

        if form.is_valid():
            original_text = form.cleaned_data["text"]
            length = form.cleaned_data["summary_length"]

            try:
                summary_result = summarize_text(original_text, length)

                # Save to DB -- powers the "recent summaries" section
                Summary.objects.create(
                    original_text=original_text,
                    summary_text=summary_result,
                    original_word_count=len(original_text.split()),
                    summary_word_count=len(summary_result.split()),
                )

            except SummarizerError as e:
                error_message = str(e)
        # if form is invalid, Django auto-attaches field errors -- shown in template
    else:
        form = SummarizeForm()

    recent_summaries = Summary.objects.all()[:5]

    context = {
        "form": form,
        "summary_result": summary_result,
        "error_message": error_message,
        "recent_summaries": recent_summaries,
    }
    return render(request, "summarizer/index.html", context)
