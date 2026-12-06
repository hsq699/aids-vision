# -*- coding: utf-8 -*-
"""
注意：本文件未被 djangoProject3/urls.py include，实际路由以 djangoProject3/urls.py 为准。
原始版本存在三处冲突（两条空路径 ''、name='/user/login.html' 命名非法、name='index' 与
djangoProject3/urls.py 的 path('', views.login) 相互遮蔽），保留会误导阅读，已清理为最小可用集合。
如需启用本文件，请先在 djangoProject3/urls.py 中加 path('user/', include('user.urls'))。
"""
from django.urls import path
from . import views

app_name = 'user'

urlpatterns = [
    path('', views.welcome, name='welcome'),
    path('login/', views.login, name='login'),
    path('register/', views.register, name='register'),
]
