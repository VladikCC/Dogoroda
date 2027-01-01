from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field
import json
from math import log
from pathlib import Path

from .attributes import TOKEN
from .normalize import normalize_title


VERSION = 1


@dataclass(frozen=True)
class Weights:
    values: dict[str, float] = field(default_factory=dict)
    count: int = 0

    def save(self, path: Path):
        path.write_text(json.dumps(dict(version=VERSION, count=self.count, weights=self.values),
                                   ensure_ascii=False), encoding='utf-8')

    @classmethod
    def load(cls, path: Path):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if (isinstance(data, dict) and data.get("version") == VERSION
                    and isinstance(data.get("count"), int) and isinstance(data.get("weights"), dict)
                    and all(isinstance(v, (int, float)) and 1 <= v <= 5 for v in data["weights"].values())):
                return cls(data["weights"], data['count'])
        except (OSError, ValueError):
            pass
        return cls()


def build_weights(titles: Iterable[str]) -> Weights:
    frequencies = Counter()
    count = 0
    for title in titles:
        count += 1
        frequencies.update(set(TOKEN.findall(normalize_title(title))))
    return Weights({word: min(5, 1 + log((count + 1) / (df + 1)))
                    for word, df in frequencies.items()}, count)
