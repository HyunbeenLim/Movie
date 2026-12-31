from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image
from rest_framework.test import APITestCase

from .models import User


class AvatarTests(APITestCase):
    def test_ownership_photo_and_reset(self):
        user = User.objects.create_user("viewer", nickname="viewer")
        url = f"/accounts/avatar/{user.pk}/"
        self.assertEqual(self.client.get(url).data["preset"], 0)
        self.assertEqual(self.client.put(url, {"preset": 1}).status_code, 403)
        self.client.force_authenticate(user)
        self.assertEqual(self.client.delete("/accounts/avatar/999/").status_code, 403)
        self.assertEqual(self.client.put(url, {"preset": 3}).status_code, 204)
        self.assertEqual(self.client.get(url).data["preset"], 3)
        invalid = SimpleUploadedFile("bad.jpg", b"bad")
        self.assertEqual(self.client.put(url, {"photo": invalid}).status_code, 400)
        buf = BytesIO()
        Image.new("RGB", (400, 300)).save(buf, "PNG")
        photo = SimpleUploadedFile("avatar.png", buf.getvalue())
        self.assertEqual(self.client.put(url, {"photo": photo}).status_code, 204)
        self.assertTrue(self.client.get(url).data["photo"])
        self.assertEqual(self.client.delete(url).status_code, 204)
        self.assertEqual(self.client.get(url).data, {"photo": "", "preset": 0})
