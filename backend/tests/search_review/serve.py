"""Loopback only. Static site plus unchanged production search routes."""
import os
from corpus import RAW, ROOT
assert str(RAW / 'pgsocket') in os.environ['DATABASE_URL']
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from main import app as api
import uvicorn

site = FastAPI()
# Keep the production API endpoints, limiting the catch-all to the search path.
site.router.routes.extend(r for r in api.routes if r.path.startswith('/search/'))
site.add_api_route('/search/', api.routes[-1].endpoint, methods=['GET'])
site.mount('/', StaticFiles(directory=ROOT / 'frontend', html=True))
uvicorn.run(site, host='127.0.0.1', port=int(os.environ.get("REVIEW_PORT", 18549)), access_log=False)
