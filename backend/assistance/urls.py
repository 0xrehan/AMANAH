from django.urls import path

from .views import (
    AssistanceRequestListCreateView,
    AssistanceRequestDetailView,
    HelpOfferListCreateView,
    HelpOfferActionView,
)

urlpatterns = [
    path("", AssistanceRequestListCreateView.as_view(), name="assistance-list"),
    path("<int:pk>/", AssistanceRequestDetailView.as_view(), name="assistance-detail"),
    path("<int:request_id>/offers/", HelpOfferListCreateView.as_view(), name="assistance-offers"),
    path(
        "<int:request_id>/offers/<int:offer_id>/action/",
        HelpOfferActionView.as_view(),
        name="assistance-offer-action",
    ),
]
