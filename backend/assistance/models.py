from django.conf import settings
from django.db import models


class AssistanceRequest(models.Model):

    class Category(models.TextChoices):
        EDUCATION = "education", "Education"
        CAREER = "career", "Career & Skills"
        COMMUNITY = "community", "Community Support"
        KNOWLEDGE = "knowledge", "Knowledge"
        OTHER = "other", "Other"

    class Status(models.TextChoices):
        OPEN = "open", "Open"
        IN_PROGRESS = "in_progress", "In Progress"
        COMPLETED = "completed", "Completed"
        CANCELLED = "cancelled", "Cancelled"

    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assistance_requests",
    )

    title = models.CharField(max_length=150)
    description = models.TextField(max_length=3000)

    category = models.CharField(
        max_length=20,
        choices=Category.choices,
        default=Category.COMMUNITY,
    )

    location = models.CharField(max_length=150, blank=True)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.OPEN,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.title


class HelpOffer(models.Model):

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        DECLINED = "declined", "Declined"
        WITHDRAWN = "withdrawn", "Withdrawn"

    assistance_request = models.ForeignKey(
        AssistanceRequest,
        on_delete=models.CASCADE,
        related_name="offers",
    )

    volunteer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assistance_offers",
    )

    message = models.TextField(max_length=1000)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["assistance_request", "volunteer"],
                name="unique_assistance_offer",
            ),
        ]

    def __str__(self):
        return (
            f"{self.volunteer.username} - "
            f"{self.assistance_request.title}"
        )
