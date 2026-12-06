"""
URL configuration for djangoProject3 project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from user import views

urlpatterns = [
    path('', views.login, name='login'),
    path('login/', views.login),
    path('register/', views.register),
    path('welcome/', views.welcome),
    path('register/login/', views.login),
    # 为各个省份添加URL模式
    path('beijing.html', views.beijing_view),
    path('tianjin.html', views.tianjin_view),
    path('hebei.html', views.hebei_view),
    path('shanxi.html', views.shanxi_view),
    path('neimenggu.html', views.neimenggu_view),
    path('liaoning.html', views.liaoning_view),
    path('jilin.html', views.jilin_view),
    path('heilongjiang.html', views.heilongjiang_view),
    path('shanghai.html', views.shanghai_view),
    path('jiangsu.html', views.jiangsu_view),
    path('zhejiang.html', views.zhejiang_view),
    path('anhui.html', views.anhui_view),
    path('fujian.html', views.fujian_view),
    path('jiangxi.html', views.jiangxi_view),
    path('shandong.html', views.shandong_view),
    path('henan.html', views.henan_view),
    path('hubei.html', views.hubei_view),
    path('hunan.html', views.hunan_view),
    path('guangdong.html', views.guangdong_view),
    path('guangxi.html', views.guangxi_view),
    path('hainan.html', views.hainan_view),
    path('chongqing.html', views.chongqing_view),
    path('sichuan.html', views.sichuan_view),
    path('guizhou.html', views.guizhou_view),
    path('yunnan.html', views.yunnan_view),
    path('xizang.html', views.xizang_view),
    path('shanxi2.html', views.shanxi2_view),
    path('gansu.html', views.gansu_view),
    path('qinghai.html', views.qinghai_view),
    path('ningxia.html', views.ningxia_view),
    path('xinjiang.html', views.xinjiang_view),
    path('predict.html', views.index),
    path('predictmap.html', views.predictmap),
    path('hivview.html', views.hivview),
    path('aidsview.html', views.aidsview),
    path('register/', views.register, name='register'),
]
