from django.contrib.auth.models import User
from django.db import models

from memberships.models import Membership


class Visit(models.Model):
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="visits",
        verbose_name="Клиент",
    )
    membership = models.ForeignKey(
        Membership,
        on_delete=models.PROTECT,
        related_name="visits",
        verbose_name="Абонемент",
    )
    visit_time = models.DateTimeField("Время посещения")
    comment = models.TextField("Комментарий", blank=True)

    class Meta:
        ordering = ["-visit_time"]
        verbose_name = "Посещение"
        verbose_name_plural = "Посещения"

    def __str__(self):
        return f"{self.user.username} — {self.visit_time:%d.%m.%Y %H:%M}"
