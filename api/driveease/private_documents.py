"""Private identity-document URL and ownership helpers."""

from urllib.parse import parse_qs, urlparse

from django.conf import settings
from django.core import signing
from django.urls import resolve, reverse

from .models import PrivateDocumentUpload

REFERENCE_PREFIX = "private-document:"
SIGNING_SALT = "driveease.private-document"


def private_document_reference(upload_id):
    return f"{REFERENCE_PREFIX}{upload_id}"


def _sign_upload_id(upload_id):
    return signing.dumps(str(upload_id), salt=SIGNING_SALT)


def issue_private_document_url(request, upload_id):
    path = reverse("private-document-download", kwargs={"upload_id": upload_id})
    url = f"{path}?token={_sign_upload_id(upload_id)}"
    return request.build_absolute_uri(url) if request else url


def private_document_id(value):
    if not isinstance(value, str):
        return None
    if value.startswith(REFERENCE_PREFIX):
        try:
            return int(value.removeprefix(REFERENCE_PREFIX))
        except ValueError:
            return None

    parsed = urlparse(value)
    try:
        match = resolve(parsed.path)
    except Exception:
        return None
    if match.url_name != "private-document-download":
        return None

    upload_id = match.kwargs["upload_id"]
    token = parse_qs(parsed.query).get("token", [None])[0]
    if not token:
        return None
    try:
        signed_id = signing.loads(
            token,
            salt=SIGNING_SALT,
            max_age=settings.PRIVATE_DOCUMENT_URL_TTL,
        )
    except signing.BadSignature:
        return None
    return upload_id if signed_id == str(upload_id) else None


def normalize_id_document_urls(values, user):
    normalized = []
    for value in values:
        upload_id = private_document_id(value)
        if upload_id is None:
            normalized.append(value)
            continue
        upload = PrivateDocumentUpload.objects.filter(pk=upload_id).first()
        existing_documents = (user.id_images or {}).get("images", [])
        if upload is None or (
            not user.is_staff
            and upload.uploaded_by_id != user.pk
            and private_document_reference(upload_id) not in existing_documents
        ):
            raise ValueError("One or more ID documents are not accessible.")
        normalized.append(private_document_reference(upload_id))
    return normalized


def present_id_document_urls(values, request):
    return [
        issue_private_document_url(request, upload_id)
        if (upload_id := private_document_id(value)) is not None
        else value
        for value in values
    ]
