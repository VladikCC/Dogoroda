"""Default condition of listings from outlets and auction catalogues.

Shared by ingestion and older rows lacking a per-item declaration. A listing
in these catalogues alone does not establish that it is new, used or damaged.
"""

import re

CATALOG_CONDITION = dict.fromkeys(('btbu', 'ucenenka', 'naskidke'), 'unverified')

ROLE_PATTERNS = {
    'part': re.compile(r'\b(?:запасные части|запчасти|spare parts)\b', re.I),
    'accessory': re.compile(r'\b(?:акс{1,2}ес{1,2}уары|accessories|пульты?)\b', re.I),
    'supply': re.compile(r'\b(?:филаменты?|фотополимерная смола|расходные материалы)\b', re.I),
}


def catalog_role(categories):
    """WooCommerce can put a brand *after* an explicit spare-parts category."""
    return next((role for role, pattern in ROLE_PATTERNS.items()
                 if any(pattern.search(name) for name in categories)), None)
