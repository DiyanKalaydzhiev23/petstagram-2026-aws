from http.client import responses
from unittest.mock import patch

from cloudinary import CloudinaryImage, CloudinaryResource
from django.contrib.auth import get_user_model
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from model_bakery import baker

from common.models import Like
from pets.models import Pet
from photos.models import Photo

UserModel = get_user_model()

class PhotoViewsTests(TestCase):
    def setUp(self):
        self.owner, self.other_user = baker.make(UserModel, _quantity=2)
        self.pet = baker.make(Pet, user=self.owner)
        self.photo = baker.make(Photo, photo=CloudinaryImage(), user=self.owner, tagged_pets=[self.pet])

    def test_photo_add_requires_login(self):
        response = self.client.get(reverse('photos:add'))

        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={reverse('photos:add')}",
            fetch_redirect_response=False,  # don't follow the redirect
        )

    def test_photo_add_uses_expected_template_for_authenticated_users(self):
        self.client.force_login(self.owner)

        response = self.client.get(reverse('photos:add'))

        self.assertEqual(200, response.status_code)
        self.assertTemplateUsed(response, "photos/photo-add-page.html")

    @patch("cloudinary.models.uploader.upload_resource")
    def test_photo_add_creates_photo_for_logged_in_user_and_redirects_home(self, mocked_upload):
        mocked_upload.return_value = CloudinaryResource("added-photo", type="upload", resource_type="image")
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse('photos:add'),
            data={
                "description": "A freshly added photo",
                "location": "Sofia",
                "tagged_pets": [self.pet.pk],
                "photo": SimpleUploadedFile("photo.jpg", b"fake-image", content_type="image/jpeg")
            }
        )

        created_photo = Photo.objects.exclude(pk=self.photo.pk).get()

        self.assertRedirects(response, reverse("common:home"))
        self.assertEqual(self.owner, created_photo.user)
        self.assertEqual("Sofia", created_photo.location)

    def test_photo_details_uses_expected_template_for_authenticated_users(self):
        self.client.force_login(self.owner)

        response = self.client.get(reverse('photos:details', kwargs={"pk": self.photo.pk}))

        self.assertEqual(200, response.status_code)
        self.assertTemplateUsed(response, "photos/photo-details-page.html")

    def test_photo_details_marks_photo_as_liked_for_authenticated_user(self):
        baker.make(Like, to_photo=self.photo, user=self.other_user)
        self.client.force_login(self.other_user)

        response = self.client.get(reverse('photos:details', kwargs={"pk": self.photo.pk}))

        self.assertTrue(response.context["photo"].is_liked_by_user)

    def test_photo_details_does_not_mark_photo_as_liked_for_not_authenticated_user(self):
        baker.make(Like, to_photo=self.photo, user=self.other_user)
        baker.make(Like, to_photo=self.photo, user=self.owner)

        response = self.client.get(reverse('photos:details', kwargs={"pk": self.photo.pk}))

        self.assertFalse(response.context["photo"].is_liked_by_user)

    def test_photo_edit_view_raises_403_when_non_owner_tries_to_edit(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse('photos:edit', kwargs={"pk": self.photo.pk}),
            data={
                "description": "A carefully edited description",
                "location": "Varna",
                "tagged_pets": [self.pet.pk],
                "photo": SimpleUploadedFile("photo.jpg", b"fake-image", content_type="image/jpeg")
            }
        )

        self.photo.refresh_from_db()

        self.assertEqual(403, response.status_code)
        self.assertNotEquals("Varna", self.photo.location)

    @patch("cloudinary.models.uploader.upload_resource")
    def test_photo_edit_view_lets_owner_edit(self, mocked_upload):
        mocked_upload.return_value = CloudinaryResource("added-photo", type="upload", resource_type="image")
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse('photos:edit', kwargs={"pk": self.photo.pk}),
            data={
                "description": "A carefully edited description",
                "location": "Varna",
                "tagged_pets": [self.pet.pk],
                "photo": SimpleUploadedFile("photo.jpg", b"fake-image", content_type="image/jpeg")
            }
        )

        self.photo.refresh_from_db()

        self.assertEqual(302, response.status_code)
        self.assertRedirects(response, reverse("photos:details", kwargs={"pk": self.photo.pk}))
        self.assertEqual("Varna", self.photo.location)

    def test_photo_delete_view_raises_403_when_non_owner_tries_to_delete(self):
        self.client.force_login(self.other_user)

        response = self.client.post(
            reverse('photos:delete', kwargs={"pk": self.photo.pk}),
        )

        self.photo.refresh_from_db()

        self.assertEqual(403, response.status_code)
        self.assertIsNotNone(self.photo)

    def test_photo_delete_view_lets_owner_delete_photo(self):
        self.client.force_login(self.owner)

        response = self.client.post(
            reverse('photos:delete', kwargs={"pk": self.photo.pk}),
        )

        with self.assertRaises(self.photo.DoesNotExist):
            self.photo.refresh_from_db()

        self.assertEqual(302, response.status_code)
