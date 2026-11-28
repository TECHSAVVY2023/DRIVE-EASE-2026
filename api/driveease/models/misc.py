from django.db import models
from django.conf import settings
from django.template import defaultfilters
from storages.backends.s3boto3 import S3Boto3Storage

from . import unique_upload_path
from ..fields import EncryptedCharField, EncryptedTextField


class PublicUploadStorage(S3Boto3Storage):
    default_acl = "public-read"
    querystring_auth = False


class PrivateDocumentStorage(S3Boto3Storage):
    default_acl = "private"
    querystring_auth = True
    querystring_expire = settings.PRIVATE_DOCUMENT_URL_TTL


class FileUploadModel(models.Model):
    file = models.FileField(storage=PublicUploadStorage(), upload_to=unique_upload_path)
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name


class PrivateDocumentUpload(models.Model):
    file = models.FileField(storage=PrivateDocumentStorage(), upload_to=unique_upload_path)
    uploaded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="private_document_uploads",
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.file.name


class ContactListModel(models.Model):
    contact_id = models.CharField(max_length=255, blank=True, null=True, default='')
    firstname = EncryptedCharField(max_length=512, blank=True, null=True, default='')
    lastname = EncryptedCharField(max_length=512, blank=True, null=True, default='')
    contact_email = EncryptedCharField(max_length=512, blank=True, null=True, default='')
    contact_number = EncryptedCharField(max_length=512, blank=True, null=True, default='')
    message = EncryptedTextField(blank=True, null=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)

    def created_at_formatted(self):
        return defaultfilters.date(self.created_at, 'M d, Y')
