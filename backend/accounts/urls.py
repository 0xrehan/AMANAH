from django.urls import path

from .views import (
    RegisterView,
    LoginView,
    MyProfileView,
    MemberListView,
    MemberDetailView,
    ConnectionListCreateView,
    ConnectionActionView,
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('me/', MyProfileView.as_view(), name='my-profile'),

    path('members/', MemberListView.as_view(), name='member-list'),

    path('connections/', ConnectionListCreateView.as_view(), name='connections'),

    path(
        'connections/<int:pk>/<str:action>/',
        ConnectionActionView.as_view(),
        name='connection-action',
    ),

    path(
        'members/<str:username>/',
        MemberDetailView.as_view(),
        name='member-detail',
    ),
]
