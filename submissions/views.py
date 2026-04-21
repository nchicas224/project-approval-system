# submissions/views.py

from django.db import IntegrityError
from django.shortcuts import render,redirect
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.contrib import messages

from .forms import ProjectRequestForm, ProjectCreationRequestForm


# Create your views here.
@login_required
def submit_request(request: HttpRequest) -> HttpResponse:
    form = ProjectRequestForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        try:
            project_request = form.save(commit=False)
            project_request.created_by = request.user
            project_request.save()
    
            messages.success(request, 'Task request submitted successfully!')
            return redirect('dashboard')
        
        except Exception:
            messages.error(request, 'There was an error submitting your request. Please try again.')
    
    return render(request, 'submissions/task_form.html', {'form': form})

@login_required
def submit_project_creation_request(request):
    form = ProjectCreationRequestForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        try:
            project_creation_request = form.save(commit=False)
            project_creation_request.requested_by = request.user
            project_creation_request.save()

            messages.success(request, 'Project successfully requested!')
            return redirect('dashboard')
        
        except Exception:
            messages.error(request, 'There was an error submitting your Project Request. Please try again.')

    return render(request, 'submissions/project_creation_form.html', {'form': form})