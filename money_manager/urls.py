"""
URL configuration for money_manager project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.0/topics/http/urls/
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
from django.contrib.auth import views as auth_views
from django.views.generic import RedirectView
from expenses.views import register
from django.conf import settings
from django.conf.urls.static import static
from expenses.views import terms_and_conditions
from expenses.views import delete_expense, delete_income
from expenses.views import landing_page

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', landing_page, name='home'),
    path('expenses/', include('expenses.urls')),
    path('login/', auth_views.LoginView.as_view(
        template_name='expenses/login.html',
        redirect_authenticated_user=True
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(
        template_name='expenses/logout.html',
        next_page='home',
        http_method_names=['get', 'post']  # Allow both GET and POST methods
    ), name='logout'),
    path('register/', register, name='register'),
    path('terms-and-conditions/', terms_and_conditions, name='terms_and_conditions'),
    path('expenses/delete_expense/<int:expense_id>/', delete_expense, name='delete_expense'),
    path('expenses/delete_income/<int:income_id>/', delete_income, name='delete_income'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
