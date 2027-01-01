from .common import CategoryRules


def phone_rules(profile):
    fields = ('brand', 'model', 'edition', 'storage', 'color')
    if profile.fields.get('series') != 'iphone':
        fields += ('ram',)
    return CategoryRules(fields)
