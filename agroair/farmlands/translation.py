from modeltranslation.translator import TranslationOptions, register

from .models import SensorType


@register(SensorType)
class SensorTypeTranslationOptions(TranslationOptions):
    fields = ('name', )
