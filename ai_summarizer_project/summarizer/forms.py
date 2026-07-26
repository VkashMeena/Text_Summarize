from django import forms


class SummarizeForm(forms.Form):
    """Validates user input before it ever reaches the API call —
    this is where 'clean messy input' from the JD shows up in practice."""

    text = forms.CharField(
        widget=forms.Textarea(attrs={
            "placeholder": "Paste an article, report, or any long text here...",
            "rows": 12,
        }),
        min_length=50,
        max_length=20000,
        error_messages={
            "min_length": "Please paste at least 50 characters — too short to summarize meaningfully.",
            "max_length": "Text is too long (max 20,000 characters). Try splitting it into sections.",
        },
    )

    LENGTH_CHOICES = [
        ("short", "Short (2-3 sentences)"),
        ("medium", "Medium (1 paragraph)"),
        ("detailed", "Detailed (multiple paragraphs)"),
    ]
    summary_length = forms.ChoiceField(
        choices=LENGTH_CHOICES,
        initial="medium",
        widget=forms.RadioSelect,
    )
