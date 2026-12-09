# assets/backend_django_snippet.py
# Django 极简后端片段，供 SKILL.md 第二步「各框架怎么写」引用（非可直接运行的完整模板）。
# 导出 WSGI application，交给 assets/server_runner.py 起 HTTPS。
from django.http import HttpResponse
from django.urls import path
from django.conf import settings
import django

settings.configure(ROOT_URLCONF=__name__, DEBUG=True, ALLOWED_HOSTS=["*"])
TASKPANE = "<!doctype html>...<script src='https://appsforoffice.microsoft.com/lib/1/hosted/office.js'></script>..."

urlpatterns = [
    path("taskpane", lambda r: HttpResponse(TASKPANE)),
    path("api/health", lambda r: HttpResponse("ok")),
]
django.setup()
application = django.core.handlers.wsgi.WSGIHandler()  # 导出的 WSGI app
