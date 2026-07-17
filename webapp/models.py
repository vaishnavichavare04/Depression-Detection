from django.db import models

class Feedback(models.Model):
    name = models.CharField(max_length=255)  # User's name
    email = models.EmailField()  # User's email
    message = models.TextField()  # Feedback message
    submitted_at = models.DateTimeField(auto_now_add=True)  # Auto timestamp

    def __str__(self):
        return f"Feedback from {self.name}"


