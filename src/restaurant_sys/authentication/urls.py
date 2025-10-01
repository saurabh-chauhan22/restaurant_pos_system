from django.urls import path
from .views import employee_login, employee_signup
from django.http import HttpResponse

def test_view(request):
    return HttpResponse("Hello, world. Task successful")

urlpatterns = [
    path('login/', employee_login, name='login'),
    path('login', employee_login, name='login'),
    path('signup/', employee_signup, name='signup'),
    path('signup', employee_signup, name='signup'),
]
