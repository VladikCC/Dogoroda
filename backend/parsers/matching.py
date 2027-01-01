from grouping.search import title_matches


def matches_search(query: str, title: str, fuzzy_search: bool = True, inaccuracy: int = 10, *,
                   category='', extra=()) -> bool:
    return title_matches(query, title, fuzzy_search, inaccuracy, category=category, extra=extra)
