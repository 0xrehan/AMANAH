from django.contrib.auth.models import User
from django.core.cache import cache
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class AccountSecurityTests(APITestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username="member_one",
            email="member1@example.com",
            password="Secure-Test-Password-2026!",
        )
        self.other_user = User.objects.create_user(
            username="member_two",
            email="member2@example.com",
            password="Secure-Test-Password-2026!",
        )

    def test_registration_creates_user_with_hashed_password(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "new_member",
                "email": "newmember@example.com",
                "first_name": "New",
                "last_name": "Member",
                "password": "Unique-Secure-Password-2026!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        new_user = User.objects.get(username="new_member")
        self.assertTrue(
            new_user.check_password("Unique-Secure-Password-2026!")
        )

    def test_profile_requires_authentication(self):
        response = self.client.get(reverse("my-profile"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_access_own_profile(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.get(reverse("my-profile"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["username"], self.user.username)

    def test_user_can_send_connection_request(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            reverse("connections"),
            {"username": self.other_user.username},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_user_cannot_send_connection_request_to_self(self):
        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            reverse("connections"),
            {"username": self.user.username},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_receiver_can_accept_connection(self):
        from accounts.models import Connection

        connection = Connection.objects.create(
            sender=self.user,
            receiver=self.other_user,
        )

        self.client.force_authenticate(user=self.user)

        response = self.client.post(
            reverse(
                "connection-action",
                kwargs={"pk": connection.pk, "action": "accept"},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_receiver_can_accept_connection(self):
        from accounts.models import Connection

        connection = Connection.objects.create(
            sender=self.user,
            receiver=self.other_user,
        )

        self.client.force_authenticate(user=self.other_user)

        response = self.client.post(
            reverse(
                "connection-action",
                kwargs={"pk": connection.pk, "action": "accept"},
            )
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        connection.refresh_from_db()
        self.assertEqual(connection.status, Connection.Status.ACCEPTED)


    def test_registration_rate_limit_returns_429(self):
        cache.clear()
        statuses = []

        for attempt in range(6):
            response = self.client.post(
                reverse("register"),
                {
                    "username": f"throttle_user_{attempt}",
                    "email": f"throttle{attempt}@example.com",
                    "password": "Unique-Secure-Password-2026!",
                },
                format="json",
            )
            statuses.append(response.status_code)

        cache.clear()

        self.assertEqual(
            statuses,
            [status.HTTP_201_CREATED] * 5
            + [status.HTTP_429_TOO_MANY_REQUESTS],
        )

    def test_login_rate_limit_returns_429(self):
        cache.clear()
        credentials = {
            "username": self.user.username,
            "password": "Secure-Test-Password-2026!",
        }
        statuses = []

        for _ in range(11):
            response = self.client.post(
                reverse("login"),
                credentials,
                format="json",
            )
            statuses.append(response.status_code)

        cache.clear()

        self.assertEqual(
            statuses,
            [status.HTTP_200_OK] * 10
            + [status.HTTP_429_TOO_MANY_REQUESTS],
        )
