from cloudinary import CloudinaryImage
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase
from model_bakery import baker

from photos.models import Photo

UserModel = get_user_model()


class PhotoModelTests(TestCase):
    def setUp(self):
        self.user = baker.make(UserModel)
        self.photo = baker.prepare(
            Photo,
            photo=CloudinaryImage(),
            user=self.user
        )

    def test_photo_description_must_be_at_least_ten_characters(self):
        self.photo.description = "short"

        with self.assertRaises(ValidationError) as error:
            self.photo.full_clean()

        self.assertIn("description", error.exception.message_dict)

    def test_photo_description_allows_blank_fields(self):
        self.photo.description = None
        self.photo.full_clean()

    def test_photo_sets_date_of_publication_automatically(self):
        self.photo.date_of_publication = None  # Arrange
        self.photo.save()  # Act
        self.assertIsNotNone(self.photo.date_of_publication)  # Assert