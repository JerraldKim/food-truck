from django.db import models
import uuid

# Create your models here.
class Menus(models.Model):
    id = models.CharField(primary_key=True, default=uuid.uuid4, editable = False)
    truck_id = models.IntegerField()
    menu_name = models.TextField()
    price = models.IntegerField()

    class Meta:
        managed = False
        db_table = 'menus'

class Trucks(models.Model):
    id = models.AutoField(primary_key=True, editable = False)
    truck_name = models.TextField()
    description = models.TextField()
    vendor_id = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'trucks'

class Users(models.Model):
    sub = models.CharField(primary_key=True, default=uuid.uuid4, editable = False)
    username = models.CharField(max_length=255)
    password = models.CharField(max_length=255)
    role = models.CharField(max_length=255)
    email = models.CharField(max_length=255)

    class Meta:
        managed = False
        db_table = 'users'
