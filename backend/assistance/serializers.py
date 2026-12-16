from rest_framework import serializers

from .models import AssistanceRequest, HelpOffer


class AssistanceRequestSerializer(serializers.ModelSerializer):
    requester_username = serializers.CharField(
        source="requester.username",
        read_only=True,
    )

    class Meta:
        model = AssistanceRequest
        fields = [
            "id",
            "requester_username",
            "title",
            "description",
            "category",
            "location",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "requester_username",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        request = self.context.get("request")

        if (
            request
            and request.method == "POST"
            and attrs.get("status", AssistanceRequest.Status.OPEN)
            != AssistanceRequest.Status.OPEN
        ):
            raise serializers.ValidationError({
                "status": "New requests must start with Open status."
            })

        return attrs


class HelpOfferSerializer(serializers.ModelSerializer):
    volunteer_username = serializers.CharField(
        source="volunteer.username",
        read_only=True,
    )

    class Meta:
        model = HelpOffer
        fields = [
            "id",
            "volunteer_username",
            "message",
            "status",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "volunteer_username",
            "status",
            "created_at",
            "updated_at",
        ]

    def validate(self, attrs):
        request = self.context["request"]
        assistance_request = self.context["assistance_request"]

        if assistance_request.requester_id == request.user.id:
            raise serializers.ValidationError(
                "You cannot offer help on your own request."
            )

        if assistance_request.status != AssistanceRequest.Status.OPEN:
            raise serializers.ValidationError(
                "This assistance request is no longer open."
            )

        if HelpOffer.objects.filter(
            assistance_request=assistance_request,
            volunteer=request.user,
        ).exists():
            raise serializers.ValidationError(
                "You have already offered help on this request."
            )

        return attrs
