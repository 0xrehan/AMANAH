from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from .models import AssistanceRequest, HelpOffer


class AssistanceRequestAPITests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="request_owner",
            password="TestPassword123!",
        )

        self.other_user = User.objects.create_user(
            username="other_member",
            password="TestPassword123!",
        )

        self.assistance_request = AssistanceRequest.objects.create(
            requester=self.owner,
            title="Need help with Python",
            description="Looking for someone to guide me in Python.",
            category=AssistanceRequest.Category.EDUCATION,
            location="Bengaluru",
        )

        self.list_url = "/api/assistance/"
        self.detail_url = f"/api/assistance/{self.assistance_request.id}/"

    def test_anyone_can_browse_requests(self):
        response = self.client.get(self.list_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_anonymous_user_cannot_create_request(self):
        response = self.client.post(
            self.list_url,
            {
                "title": "Need help",
                "description": "I need guidance.",
                "category": "education",
            },
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_401_UNAUTHORIZED,
        )

    def test_authenticated_user_can_create_request(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.post(
            self.list_url,
            {
                "title": "Need career guidance",
                "description": "Looking for career advice.",
                "category": "career",
                "location": "Bengaluru",
            },
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(
            AssistanceRequest.objects.count(),
            2,
        )
        self.assertEqual(
            AssistanceRequest.objects.latest("id").requester,
            self.other_user,
        )

    def test_other_user_cannot_edit_request(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.patch(
            self.detail_url,
            {"title": "Changed by another member"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )

    def test_other_user_cannot_delete_request(self):
        self.client.force_authenticate(user=self.other_user)

        response = self.client.delete(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_403_FORBIDDEN,
        )
        self.assertTrue(
            AssistanceRequest.objects.filter(
                id=self.assistance_request.id
            ).exists()
        )

    def test_owner_can_edit_request(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.patch(
            self.detail_url,
            {"title": "Updated Python assistance request"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assistance_request.refresh_from_db()
        self.assertEqual(
            self.assistance_request.title,
            "Updated Python assistance request",
        )

    def test_owner_can_delete_request(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.delete(self.detail_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_204_NO_CONTENT,
        )
        self.assertFalse(
            AssistanceRequest.objects.filter(
                id=self.assistance_request.id
            ).exists()
        )


class HelpOfferAPITests(APITestCase):

    def setUp(self):
        self.owner = User.objects.create_user(
            username="offer_owner",
            password="TestPassword123!",
        )
        self.volunteer = User.objects.create_user(
            username="offer_volunteer",
            password="TestPassword123!",
        )
        self.another_volunteer = User.objects.create_user(
            username="another_volunteer",
            password="TestPassword123!",
        )

        self.assistance_request = AssistanceRequest.objects.create(
            requester=self.owner,
            title="Need Python guidance",
            description="Looking for Python guidance.",
            category=AssistanceRequest.Category.EDUCATION,
        )

        self.offers_url = (
            f"/api/assistance/{self.assistance_request.id}/offers/"
        )

    def test_anonymous_user_cannot_submit_offer(self):
        response = self.client.post(
            self.offers_url,
            {"message": "I can help you."},
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_member_can_submit_offer(self):
        self.client.force_authenticate(user=self.volunteer)

        response = self.client.post(
            self.offers_url,
            {"message": "I can help you learn Python."},
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(HelpOffer.objects.count(), 1)
        self.assertEqual(
            HelpOffer.objects.first().volunteer,
            self.volunteer,
        )

    def test_request_owner_cannot_offer_help_on_own_request(self):
        self.client.force_authenticate(user=self.owner)

        response = self.client.post(
            self.offers_url,
            {"message": "I can help myself."},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(HelpOffer.objects.count(), 0)

    def test_duplicate_offer_is_rejected(self):
        HelpOffer.objects.create(
            assistance_request=self.assistance_request,
            volunteer=self.volunteer,
            message="First offer.",
        )
        self.client.force_authenticate(user=self.volunteer)

        response = self.client.post(
            self.offers_url,
            {"message": "Second offer."},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(HelpOffer.objects.count(), 1)

    def test_closed_request_cannot_receive_new_offer(self):
        self.assistance_request.status = AssistanceRequest.Status.COMPLETED
        self.assistance_request.save()

        self.client.force_authenticate(user=self.volunteer)

        response = self.client.post(
            self.offers_url,
            {"message": "I can help."},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(HelpOffer.objects.count(), 0)

    def test_request_owner_can_see_all_offers(self):
        HelpOffer.objects.create(
            assistance_request=self.assistance_request,
            volunteer=self.volunteer,
            message="First offer.",
        )
        HelpOffer.objects.create(
            assistance_request=self.assistance_request,
            volunteer=self.another_volunteer,
            message="Second offer.",
        )

        self.client.force_authenticate(user=self.owner)
        response = self.client.get(self.offers_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_volunteer_can_only_see_their_own_offer(self):
        HelpOffer.objects.create(
            assistance_request=self.assistance_request,
            volunteer=self.volunteer,
            message="My offer.",
        )
        HelpOffer.objects.create(
            assistance_request=self.assistance_request,
            volunteer=self.another_volunteer,
            message="Someone else's offer.",
        )

        self.client.force_authenticate(user=self.volunteer)
        response = self.client.get(self.offers_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["volunteer_username"],
            self.volunteer.username,
        )
