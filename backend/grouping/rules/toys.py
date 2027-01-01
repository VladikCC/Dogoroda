from .common import CategoryRules


def toy_rules(profile):
    if profile.kind == 'games':
        return CategoryRules(('title', 'platform', 'edition', 'language'), exact_only=True)
    return CategoryRules(('brand', 'model'), exact_only=True)
