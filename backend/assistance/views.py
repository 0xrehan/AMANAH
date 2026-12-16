from django.db import transaction
from django.utils import timezone

from rest_framework import generics, status
from rest_framework.exceptions import NotFound, ValidationError
from rest_framework.permissions import (
    BasePermission,
    IsAuthenticated,
    IsAuthenticatedOrReadOnly,
)
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AssistanceRequest, HelpOffer
from .serializers import AssistanceRequestSerializer, HelpOfferSerializer


class IsRequesterOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in ("GET", "HEAD", "OPTIONS"):
            return True

        return obj.requester_id == request.user.id


class AssistanceRequestListCreateView(generics.ListCreateAPIView):
    serializer_class = AssistanceRequestSerializer
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_queryset(self):
        queryset = AssistanceRequest.objects.select_related("requester")

        category = self.request.query_params.get("category")
        request_status = self.request.query_params.get("status")

        if category:
            queryset = queryset.filter(category=category)

        if request_status:
            queryset = queryset.filter(status=request_status)

        return queryset

    def perform_create(self, serializer):
        serializer.save(requester=self.request.user)


class AssistanceRequestDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset = AssistanceRequest.objects.select_related("requester")
    serializer_class = AssistanceRequestSerializer
    permission_classes = [
        IsAuthenticatedOrReadOnly,
        IsRequesterOrReadOnly,
    ]


class HelpOfferListCreateView(generics.ListCreateAPIView):
    serializer_class = HelpOfferSerializer
    permission_classes = [IsAuthenticated]

    def get_assistance_request(self):
        try:
            return AssistanceRequest.objects.get(
                pk=self.kwargs["request_id"]
            )
        except AssistanceRequest.DoesNotExist:
            raise NotFound("Assistance request not found.")

    def get_queryset(self):
        assistance_request = self.get_assistance_request()

        if assistance_request.requester_id == self.request.user.id:
            return HelpOffer.objects.filter(
                assistance_request=assistance_request
            ).select_related("volunteer")

        return HelpOffer.objects.filter(
            assistance_request=assistance_request,
            volunteer=self.request.user,
        ).select_related("volunteer")

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["assistance_request"] = self.get_assistance_request()
        return context

    def perform_create(self, serializer):
        serializer.save(
            assistance_request=self.get_assistance_request(),
            volunteer=self.request.user,
        )


class HelpOfferActionView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request, request_id, offer_id):
        try:
            assistance_request = (
                AssistanceRequest.objects.select_for_update().get(
                    pk=request_id
                )
            )
        except AssistanceRequest.DoesNotExist:
            raise NotFound("Assistance request not found.")

        try:
            offer = (
                HelpOffer.objects.select_for_update()
                .select_related("volunteer")
                .get(
                    pk=offer_id,
                    assistance_request=assistance_request,
                )
            )
        except HelpOffer.DoesNotExist:
            raise NotFound("Help offer not found.")

        action = request.data.get("action")

        if action not in ("accept", "decline", "withdraw"):
            raise ValidationError({
                "action": "Choose accept, decline, or withdraw."
            })

        if offer.status != HelpOffer.Status.PENDING:
            raise ValidationError(
                "Only pending offers can be changed."
            )

        if action in ("accept", "decline"):
            if assistance_request.requester_id != request.user.id:
                return Response(
                    {"detail": "Only the request owner can manage this offer."},
                    status=status.HTTP_403_FORBIDDEN,
                )

            if action == "accept":
                if assistance_request.status != AssistanceRequest.Status.OPEN:
                    raise ValidationError(
                        "Only open requests can accept an offer."
                    )

                offer.status = HelpOffer.Status.ACCEPTED
                offer.save(update_fields=["status", "updated_at"])

                HelpOffer.objects.filter(
                    assistance_request=assistance_request,
                    status=HelpOffer.Status.PENDING,
                ).exclude(pk=offer.pk).update(
                    status=HelpOffer.Status.DECLINED,
                    updated_at=timezone.now(),
                )

                assistance_request.status = (
                    AssistanceRequest.Status.IN_PROGRESS
                )
                assistance_request.save(
                    update_fields=["status", "updated_at"]
                )

            else:
                offer.status = HelpOffer.Status.DECLINED
                offer.save(update_fields=["status", "updated_at"])

        else:
            if offer.volunteer_id != request.user.id:
                return Response(
                    {"detail": "Only the volunteer can withdraw this offer."},
                    status=status.HTTP_403_FORBIDDEN,
                )

            offer.status = HelpOffer.Status.WITHDRAWN
            offer.save(update_fields=["status", "updated_at"])

        return Response(
            HelpOfferSerializer(offer).data,
            status=status.HTTP_200_OK,
        )
