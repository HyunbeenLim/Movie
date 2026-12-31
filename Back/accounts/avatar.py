from base64 import b64encode
from io import BytesIO

from django.shortcuts import get_object_or_404
from PIL import Image, ImageOps
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from .models import Avatar, User


@api_view(["GET", "PUT", "DELETE"])
@permission_classes([AllowAny])
def avatar(request, pk):
    if request.method != "GET" and request.user.pk != pk:
        return Response(status=403)
    get_object_or_404(User.objects.only("pk"), pk=pk)
    rows = Avatar.objects.filter(user_id=pk)
    if request.method == "DELETE":
        rows.delete()
        return Response(status=204)
    if request.method == "PUT":
        image = request.FILES.get("photo")
        preset = str(request.data.get("preset", "0"))
        if preset not in ("0", "1", "2", "3", "4") or (not image and "preset" not in request.data):
            return Response(status=400)
        output = BytesIO()
        if image:
            if image.size > 1024 * 1024:
                return Response(status=413)
            try:
                with Image.open(image, formats=["JPEG", "PNG", "WEBP"]) as source:
                    if max(source.size) > 2048:
                        return Response(status=400)
                    square = ImageOps.fit(ImageOps.exif_transpose(source).convert("RGB"), (320, 320))
                    square.save(output, "JPEG", quality=88)
            except (OSError, ValueError, Image.DecompressionBombError):
                return Response(status=400)
        Avatar.objects.update_or_create(user_id=pk, defaults={
            "preset": int(preset), "photo": output.getvalue(),
        })
        return Response(status=204)
    item = rows.first()
    return Response({
        "preset": item.preset if item else 0,
        "photo": b64encode(item.photo).decode() if item and item.photo else "",
    })
