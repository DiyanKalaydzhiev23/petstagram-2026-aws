from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase

from photos.validators import FileSizeValidator


class FileSizeValidatorTests(TestCase):
    def test_file_size_validator_raises_for_files_over_limit(self):
        validator = FileSizeValidator(file_size=1)
        file = SimpleUploadedFile("large.png", b"a" * (1024 * 1024 + 1), content_type='image/jpeg')

        with self.assertRaisesMessage(ValidationError, "File size must be less than 1MB!"):
            validator(file)

    def test_file_size_validator_raises_custom_error_message_when_provided_for_files_over_limit(self):
        validator = FileSizeValidator(file_size=1, message="Custom")
        file = SimpleUploadedFile("large.png", b"a" * (1024 * 1024 + 1), content_type='image/jpeg')

        with self.assertRaisesMessage(ValidationError, "Custom"):
            validator(file)
