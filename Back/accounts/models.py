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


class LoginSession(models.Model):
    digest = models.CharField(max_length=64, primary_key=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    password_stamp = models.CharField(max_length=128)
    remember = models.BooleanField(default=False)
    expires_at = models.DateTimeField(db_index=True)
