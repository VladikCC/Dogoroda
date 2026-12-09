import json
import re


NEXT_DATA_SCRIPT = re.compile(
    rb"""<script\b(?=[^>]*\sid\s*=\s*(?:"__NEXT_DATA__"|'__NEXT_DATA__'))[^>]*>"""
    rb"(.*?)</script\s*>",
    re.IGNORECASE | re.DOTALL,
)


class NextSearch:
    def __init__(self, base):
        self.base = base
        self.build_id = None

    def page_props(self, path, get, **request):
        build_id = self.build_id
        if build_id:
            route = path.rstrip("/") or "/index"
            response = get(
                f"{self.base}/_next/data/{build_id}{route}.json",
                **{
                    **request,
                    "headers": {
                        **request.get("headers", {}),
                        "Accept": "application/json",
                        "x-nextjs-data": "1",
                    },
                },
            )
            if response.status_code not in (404, 410):
                response.raise_for_status()
                try:
                    page_props = json.loads(response.content).get("pageProps")
                except (ValueError, AttributeError):
                    page_props = None
                if isinstance(page_props, dict) and "__N_REDIRECT" not in page_props:
                    return page_props

        response = get(self.base + path, **request)
        response.raise_for_status()
        script = NEXT_DATA_SCRIPT.search(response.content)
        if script is None:
            raise ValueError(f"{self.base} не вернул данные Next.js")

        data = json.loads(script[1])
        build_id = data.get("buildId")
        if isinstance(build_id, str) and re.fullmatch(r"[\w-]+", build_id, re.ASCII):
            self.build_id = build_id
        return data["props"]["pageProps"]
