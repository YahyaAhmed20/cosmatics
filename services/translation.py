# services/translation.py
from modeltranslation.translator import translator, TranslationOptions
from .models import SpecialService

from .models import Category

class SpecialServiceTranslationOptions(TranslationOptions):
    fields = ()  # ممكن تسيبها فاضية طالما الحقول كلها موروثة من Service

translator.register(SpecialService, SpecialServiceTranslationOptions)



class CategoryTranslationOptions(TranslationOptions):
    fields = ('name',)

translator.register(Category, CategoryTranslationOptions)

