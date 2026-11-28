"""Uploads API views."""

from rest_framework.views import APIView
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from django.shortcuts import redirect
from ..pagination import ( 
    ReviewPagination, FleetPagination, TransactionPagination, 
    NotificationPagination, AccountsPagination, AdminReviewPagination
)
from rest_framework.decorators import api_view, permission_classes
from ..models import ContactListModel, Cars, Reviews, ReviewHelpful, FileUploadModel, PrivateDocumentUpload, Booking, Payment, Notification, Accounts, CarType, Feature
from ..private_documents import issue_private_document_url, private_document_id
from ..serializers import ContactListSerializer
from ..forms import ContactListForm
from ..filter_options import get_filter_options
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from rest_framework.permissions import IsAdminUser
from django.shortcuts import get_object_or_404
from django.db import transaction
from django.db.models import F
from django.db.models import Exists, OuterRef
from django.db.models.fields import capfirst
from django.db.models import Avg, Count, Q, Sum
from django.db.models import Case, When, Value, BooleanField
from django.core import mail
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.utils import timezone
import traceback
import requests
import json
import calendar
from datetime import datetime, timedelta
from ..serializers import (
    ReviewSerializer, CarSerializer, FileUploadSerializer, BookingSerializer,
    PaymentSerializer, TransactionSerializer, NotificationSerializer, AccountsSerializer,
    CarCreateSerializer, CarTypeSerializer, FeatureSerializer, CarUpdateSerializer,
    AdminReviewSerializer,
)

class FileUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = FileUploadSerializer(
            data=request.data
        )

        serializer.is_valid(raise_exception=True)

        upload = serializer.save()

        return Response({
            "id": upload.id,
            "url": upload.file.url
        })


class PrivateDocumentUploadView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = FileUploadSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        upload = PrivateDocumentUpload.objects.create(
            file=serializer.validated_data["file"],
            uploaded_by=request.user,
        )
        return Response({"id": upload.id, "url": issue_private_document_url(request, upload.id)})


class PrivateDocumentDownloadView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, upload_id):
        if private_document_id(request.build_absolute_uri()) != upload_id:
            return Response({"detail": "Invalid or expired document link."}, status=status.HTTP_403_FORBIDDEN)
        upload = get_object_or_404(PrivateDocumentUpload, pk=upload_id)
        return redirect(upload.file.url)
