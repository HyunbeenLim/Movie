from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class User(AbstractUser):
    followings = models.ManyToManyField('self', symmetrical=False, related_name='followers')
    nickname = models.CharField(max_length=30, unique=True, null=False, blank=False, default='default_nickname')

class Avatar(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    preset = models.PositiveSmallIntegerField(default=0)
    photo = models.BinaryField(default=bytes)
