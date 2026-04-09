# views.py

from django.shortcuts import render

# Public home page (accessible to everyone)
def home(request):
    return render(request, "home.html")
