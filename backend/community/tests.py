from django.contrib.auth.models import User
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class CommunitySecurityTests(APITestCase):

    def setUp(self):
        self.author = User.objects.create_user(
            username="post_author",
            email="author@example.com",
            password="Secure-Test-Password-2026!",
        )
        self.other_user = User.objects.create_user(
            username="other_member",
            email="other@example.com",
            password="Secure-Test-Password-2026!",
        )

    def test_posts_are_publicly_readable(self):
        response = self.client.get(reverse("post-list-create"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_anonymous_user_cannot_create_post(self):
        response = self.client.post(
            reverse("post-list-create"),
            {"content": "A community post"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_authenticated_user_can_create_post(self):
        self.client.force_authenticate(user=self.author)

        response = self.client.post(
            reverse("post-list-create"),
            {"content": "A community post"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["username"], self.author.username)

    def test_user_cannot_edit_another_users_post(self):
        from community.models import Post

        post = Post.objects.create(
            author=self.author,
            content="Original post",
        )

        self.client.force_authenticate(user=self.other_user)

        response = self.client.patch(
            reverse("post-detail", kwargs={"pk": post.pk}),
            {"content": "Unauthorized edit"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

        post.refresh_from_db()
        self.assertEqual(post.content, "Original post")

    def test_user_cannot_delete_another_users_post(self):
        from community.models import Post

        post = Post.objects.create(
            author=self.author,
            content="Original post",
        )

        self.client.force_authenticate(user=self.other_user)

        response = self.client.delete(
            reverse("post-detail", kwargs={"pk": post.pk})
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertTrue(Post.objects.filter(pk=post.pk).exists())
