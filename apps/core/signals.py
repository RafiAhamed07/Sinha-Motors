import logging

from django.db.models.signals import post_delete, post_save

from apps.blog.models import Post
from apps.cms.models import (
    FAQ,
    HeroSlide,
    HomeSection,
    Service,
    Stat,
    TeamMember,
    Testimonial,
    ValueProp,
)
from apps.core.cache_utils import bump_cache_version
from apps.core.models import Page, SiteSettings
from apps.inventory.models import BodyType, Brand, Car, CarImage, CarModel, Feature

logger = logging.getLogger(__name__)

CACHE_INVALIDATING_MODELS = [
    Car,
    CarImage,
    Brand,
    CarModel,
    BodyType,
    Feature,
    HeroSlide,
    HomeSection,
    ValueProp,
    Stat,
    Testimonial,
    Service,
    TeamMember,
    FAQ,
    SiteSettings,
    Page,
    Post,
]


def handle_model_change(sender, instance, **kwargs):
    """Bumps cache version when any content-driving model is saved or deleted."""
    new_version = bump_cache_version()
    logger.debug(
        "Cache version bumped to %s due to %s change (%s)",
        new_version,
        sender.__name__,
        getattr(instance, "pk", ""),
    )


def register_cache_signals():
    """Register post_save and post_delete signals for all content models."""
    for model in CACHE_INVALIDATING_MODELS:
        post_save.connect(
            handle_model_change,
            sender=model,
            weak=False,
            dispatch_uid=f"cache_inval_save_{model._meta.label}",
        )
        post_delete.connect(
            handle_model_change,
            sender=model,
            weak=False,
            dispatch_uid=f"cache_inval_delete_{model._meta.label}",
        )
