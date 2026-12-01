from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from model_bakery import baker

from pets.models import Pet
from photos.forms import PhotoForm


class PhotoFormTests(TestCase):
    def setUp(self):
        self.pet = baker.make(Pet, name="a")

    def test_photo_from_excludes_user_field(self):
        # Arrange & Act
        form = PhotoForm()

        # Assert
        self.assertNotIn("user", form.fields)

    def test_photo_form_validates_description(self):
        # Arrange
        form = PhotoForm(
            data={
                "description": "short",
                "location": "Sofia",
                "tagged_pets": [self.pet.pk],
            },
            files={"photo": SimpleUploadedFile("photo.jpg", b"fake-image", content_type='image/jpeg')}
        )

        # Act and Assert
        self.assertFalse(form.is_valid())
        self.assertIn("description", form.errors)
