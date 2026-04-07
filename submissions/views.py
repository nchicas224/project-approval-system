from django.shortcuts import render
from django.contrib.auth.decorators import login_required

from submissions.models import ProjectRequest
from django.shortcuts import redirect
from django.http import HttpRequest, HttpResponse

# Create your views here.

# Public home page (accessible to everyone)
def home(request):
    return render(request, "home.html")

# Dashboard page (only accessible to logged-in users)
@login_required
def dashboard_view(request):
    return render(request, "dashboard.html")

@login_required
def submit_request(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        ProjectRequest.objects.create(
            title=request.POST.get('title'),
            description=request.POST.get('description'),
            created_by=request.user,
            assigned_to=request.user
        )
        return redirect('dashboard')
    return render(request, 'submissions/form.html')