import re

from .common import CategoryRules


def appliance_rules(profile):
    # Short family codes are often shared by many sizes.
    model = profile.fields.get('model', '')
    if len(model) < 6 or not re.search(r'[a-zа-я]', model):
        return CategoryRules(('brand', 'model', 'variant_code'), exact_only=True)
    return CategoryRules()
