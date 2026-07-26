from django.contrib import admin
from .models import Summary


@admin.register(Summary)
class SummaryAdmin(admin.ModelAdmin):
    list_display = ("id", "created_at", "original_word_count", "summary_word_count", "compression_percent")
    readonly_fields = ("created_at",)
