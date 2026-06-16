from django.db import models

class Message(models.Model):
    role = models.CharField(max_length=10)  # 'user' ya 'alfred'
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.role}: {self.content[:50]}"