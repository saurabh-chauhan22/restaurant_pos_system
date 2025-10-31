from django.db import models

__all__ = ['CookingPreferenceChoices']


class CookingPreferenceChoices(models.TextChoices):
    """Cooking preference choices for menu items that allow it"""
    NONE = 'none', 'Not Applicable'
    RARE = 'rare', 'Rare'
    MEDIUM_RARE = 'medium_rare', 'Medium Rare'
    MEDIUM = 'medium', 'Medium'
    MEDIUM_WELL = 'medium_well', 'Medium Well'
    WELL_DONE = 'well_done', 'Well Done'
