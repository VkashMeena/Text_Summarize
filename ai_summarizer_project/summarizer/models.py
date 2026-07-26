from django.db import models


class Summary(models.Model):
    """Stores each summarization request/response — lets us show recent history
    and demonstrates a real Django model + ORM usage in the project."""

    original_text = models.TextField()
    summary_text = models.TextField()
    original_word_count = models.PositiveIntegerField(default=0)
    summary_word_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"Summary #{self.id} ({self.created_at:%d %b %Y %H:%M})"

    @property
    def compression_percent(self):
        """How much shorter the summary is vs the original — used in the UI."""
        if self.original_word_count == 0:
            return 0
        reduction = 1 - (self.summary_word_count / self.original_word_count)
        return round(reduction * 100)
