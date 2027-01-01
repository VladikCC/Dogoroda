from .common import CategoryRules


def furniture_rules(profile):
    fields = ('brand', 'dimensions', 'collection')
    if 'матрас' not in profile.tokens:
        fields += ('color', 'material')
    if 'диван' in profile.tokens:
        fields += ('configuration',)
    return CategoryRules(fields, 98 if profile.kind == 'decor' else 97, True)
