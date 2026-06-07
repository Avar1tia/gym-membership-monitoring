from datetime import timedelta

from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone


class MembershipType(models.Model):
    name = models.CharField("Название", max_length=120)
    duration_days = models.PositiveIntegerField(
        "Срок действия, дней",
        validators=[MinValueValidator(1)],
    )
    visit_limit = models.PositiveIntegerField(
        "Лимит посещений",
        validators=[MinValueValidator(1)],
    )
    price = models.DecimalField(
        "Стоимость",
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    description = models.TextField("Описание", blank=True)
    is_active = models.BooleanField("Доступен", default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Тип абонемента"
        verbose_name_plural = "Типы абонементов"

    def __str__(self):
        return self.name


class Membership(models.Model):
    class Status(models.TextChoices):
        ACTIVE = "active", "Активен"
        EXPIRED = "expired", "Истек"
        FROZEN = "frozen", "Заморожен"

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="memberships",
        verbose_name="Клиент",
    )
    membership_type = models.ForeignKey(
        MembershipType,
        on_delete=models.PROTECT,
        related_name="memberships",
        verbose_name="Тип абонемента",
    )
    start_date = models.DateField("Дата начала")
    end_date = models.DateField("Дата окончания", blank=True)
    visits_left = models.PositiveIntegerField("Осталось посещений", blank=True)
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=Status.choices,
        default=Status.ACTIVE,
    )
    created_at = models.DateTimeField("Дата создания", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Абонемент"
        verbose_name_plural = "Абонементы"

    def save(self, *args, **kwargs):
        if not self.end_date:
            self.end_date = self.start_date + timedelta(
                days=self.membership_type.duration_days
            )
        if self.visits_left is None:
            self.visits_left = self.membership_type.visit_limit
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.user.username}: {self.membership_type.name}"

    @property
    def is_valid(self):
        return (
            self.status == self.Status.ACTIVE
            and self.start_date <= timezone.localdate() <= self.end_date
            and self.visits_left > 0
        )

    @property
    def display_status(self):
        today = timezone.localdate()
        if self.end_date < today or self.visits_left <= 0:
            return self.Status.EXPIRED
        if self.status == self.Status.FROZEN:
            return self.Status.FROZEN
        return self.Status.ACTIVE if self.is_valid else self.Status.EXPIRED

    @property
    def display_status_label(self):
        return dict(self.Status.choices)[self.display_status]
