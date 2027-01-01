from .common import CategoryRules


def building_rules(profile):
    fields = ('brand', 'model', 'sell_unit')
    if 'цемент' in profile.tokens:
        fields += ('mass',)
    if 'кабель' in profile.tokens or 'плитка' in profile.tokens:
        fields += ('dimensions',)
    return CategoryRules(fields, 97, True)
