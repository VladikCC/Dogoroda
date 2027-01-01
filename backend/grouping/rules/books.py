from .common import CategoryRules


def book_rules(profile):
    return CategoryRules(('author', 'title', 'language', 'edition', 'volume_number', 'binding'),
                         exact_only=True)
