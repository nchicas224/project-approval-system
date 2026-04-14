# views.py

from django.shortcuts import render

# Public home page (accessible to everyone)
def home(request):
    return render(request, "home.html")

def error_404(request, exception):
    render(request, '404.html', status=404)

def error_500(request):
    render(request, '500.html', status=500)
