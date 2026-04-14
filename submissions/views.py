# submissions/views.py

from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.contrib import messages

from submissions.models import ProjectRequest
from .forms import ProjectRequestForm


# Create your views here.
@login_required
def submit_request(request: HttpRequest) -> HttpResponse:
    form = ProjectRequestForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        try:

            project = form.save(commit=False)
            project.created_by = request.user
            project.assigned_to = request.user
            project.save()
    
            messages.success(request, 'Project request submitted successfully!')

            return redirect('dashboard')
        
        except Exception:
            messages.error(request, 'There was an error submitting your request. Please try again.')
    
    return render(request, 'submissions/form.html', {'form': form})