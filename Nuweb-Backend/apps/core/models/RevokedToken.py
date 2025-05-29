from django.db import models
from django.contrib.auth import get_user_model

CustomUser = get_user_model()

class RevokedToken(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    token = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Revoked token for {self.user.username}"
