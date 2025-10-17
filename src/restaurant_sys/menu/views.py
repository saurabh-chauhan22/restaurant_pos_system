from django.shortcuts import render
from django.contrib.auth.decorators import login_required

@login_required()
def menu_home(request):
    return render(request, 'menu/menu.html')
