import re

from rapidfuzz import fuzz


def matches_search(query: str, title: str, fuzzy_search: bool = True, inaccuracy: int = 10) -> bool:
    query = re.sub(r"[^\w/ ]", "", query.casefold()).strip()
    title = re.sub(r"[^\w/ ]", "", title.casefold()).strip()
    if not query:
        return False
    if query in title:
        return True
    return fuzzy_search and fuzz.token_set_ratio(query, title) >= 100 - inaccuracy
