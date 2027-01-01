from ..models import ProductProfile
from .appliances import appliance_rules
from .books import book_rules
from .building import building_rules
from .common import CategoryRules, check_fields
from .computers import computer_rules
from .furniture import furniture_rules
from .smartphones import phone_rules
from .toys import toy_rules


PROFILES = {
    'phone': phone_rules, 'computer': computer_rules, 'appliance': appliance_rules,
    'building': building_rules, 'furniture': furniture_rules, 'decor': furniture_rules,
    'books': book_rules, 'games': toy_rules, 'toys': toy_rules,
}
STRICT = {
    'peripheral': ('brand', 'model', 'color'),
    'ram_module': ('brand', 'model', 'storage'),
    'display': ('brand', 'model'),
    'tablet': ('brand', 'model', 'ram', 'storage', 'color'),
    'photo': ('brand', 'model', 'bundle'),
    'watch': ('brand', 'model', 'size'),
    'jewelry': ('model', 'purity', 'size', 'mass', 'inserts'),
    'medical': ('brand', 'model', 'bundle'),
    'accessory': ('brand', 'accessory_code', 'compatibility'),
}


def rules_for(profile: ProductProfile) -> CategoryRules:
    if resolver := PROFILES.get(profile.kind):
        return resolver(profile)
    if profile.kind in STRICT:
        return CategoryRules(STRICT[profile.kind], exact_only=True)
    if profile.kind == 'audio':
        if (profile.tokens & {'наушники', 'headphones', 'buds'}
                or profile.fields.get('model', '').startswith(('wh-', 'wf-'))):
            return CategoryRules(('brand', 'model', 'color'))
        return CategoryRules()
    model = profile.fields.get('model', '')
    required = ('brand', 'model', 'sell_unit')
    if len(model) < 5:
        required += ('variant_code',)
    return CategoryRules(required, 98, True)


def guard(a: ProductProfile, b: ProductProfile):
    required = rules_for(a).required + rules_for(b).required
    return check_fields(a, b, required)
