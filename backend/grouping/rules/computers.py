from .common import CategoryRules


def computer_rules(profile):
    fields = ('brand', 'model')
    if profile.tokens & {'ноутбук', 'thinkpad', 'macbook', 'laptop', 'компьютер'}:
        fields += ('ram', 'storage', 'cpu')
    elif 'процессор' in profile.tokens:
        fields += ('packaging',)
    return CategoryRules(fields, exact_only=True)
