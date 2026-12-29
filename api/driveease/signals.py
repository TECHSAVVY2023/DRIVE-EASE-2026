"""Keep cached booking responses fresh when their related records change."""

from django.db import transaction
from django.db.models.signals import post_delete, post_save
from django.db.models.signals import m2m_changed
from django.dispatch import receiver

from .filter_options import clear_filter_options_cache
from .models import Accounts, Booking, CarType, Cars, Feature, Payment, Refund
from .utils.response_cache import (
    invalidate_booking_responses,
    invalidate_fleet_responses,
)


def _invalidate_after_commit(**kwargs):
    transaction.on_commit(invalidate_booking_responses)


@receiver(post_save, sender=Booking, dispatch_uid="driveease_booking_cache_save")
@receiver(post_delete, sender=Booking, dispatch_uid="driveease_booking_cache_delete")
@receiver(post_save, sender=Payment, dispatch_uid="driveease_payment_cache_save")
@receiver(post_delete, sender=Payment, dispatch_uid="driveease_payment_cache_delete")
@receiver(post_save, sender=Refund, dispatch_uid="driveease_refund_cache_save")
@receiver(post_delete, sender=Refund, dispatch_uid="driveease_refund_cache_delete")
@receiver(post_save, sender=Accounts, dispatch_uid="driveease_account_booking_cache_save")
@receiver(post_delete, sender=Accounts, dispatch_uid="driveease_account_booking_cache_delete")
@receiver(post_save, sender=Cars, dispatch_uid="driveease_car_booking_cache_save")
@receiver(post_delete, sender=Cars, dispatch_uid="driveease_car_booking_cache_delete")
def invalidate_booking_cache_on_model_change(sender, **kwargs):
    _invalidate_after_commit()


@receiver(post_save, sender=Cars, dispatch_uid="driveease_car_fleet_cache_save")
@receiver(post_delete, sender=Cars, dispatch_uid="driveease_car_fleet_cache_delete")
@receiver(post_save, sender=Booking, dispatch_uid="driveease_booking_fleet_cache_save")
@receiver(post_delete, sender=Booking, dispatch_uid="driveease_booking_fleet_cache_delete")
@receiver(post_save, sender=CarType, dispatch_uid="driveease_car_type_fleet_cache_save")
@receiver(post_delete, sender=CarType, dispatch_uid="driveease_car_type_fleet_cache_delete")
@receiver(post_save, sender=Feature, dispatch_uid="driveease_feature_fleet_cache_save")
@receiver(post_delete, sender=Feature, dispatch_uid="driveease_feature_fleet_cache_delete")
def invalidate_fleet_cache_on_model_change(sender, **kwargs):
    transaction.on_commit(invalidate_fleet_responses)
    transaction.on_commit(clear_filter_options_cache)


@receiver(
    m2m_changed,
    sender=Cars.features.through,
    dispatch_uid="driveease_car_features_fleet_cache_change",
)
def invalidate_fleet_cache_on_feature_assignment(sender, action, **kwargs):
    if action in {"post_add", "post_remove", "post_clear"}:
        transaction.on_commit(invalidate_fleet_responses)
        transaction.on_commit(clear_filter_options_cache)
