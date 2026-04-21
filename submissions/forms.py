# submissions/forms.py

from django import forms
from .models import (
    ProjectRequest,
    Project,
    ProjectCreationRequest
)

class ProjectRequestForm(forms.ModelForm):
    project = forms.ModelChoiceField(
        queryset=Project.objects.filter(status='active', is_completed=False),
        empty_label='Select a project',
        widget=forms.Select(
            attrs={
                "class": "w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-400"
            }
        )
    )

    class Meta:
        model = ProjectRequest
        fields = ['project', 'title', 'description', 'priority']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-400'}),
            'description': forms.Textarea(attrs={'class': 'w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-400', 'rows': 5}),
            'priority': forms.Select(attrs={'class':'w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-400'})
        }
    
class ProjectCreationRequestForm(forms.ModelForm):
    class Meta:
        model = ProjectCreationRequest
        fields = ['title', 'description']
        labels = {
            'title': 'Project Title',
            'description': 'Project Description'
        }
        help_texts = {
            'description': 'Describe the project you wish to request and why it is needed.'
        }
        widgets = {
            'title': forms.TextInput(attrs={'class': 'w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-400'}),
            'description': forms.Textarea(attrs={'class': 'w-full border border-gray-300 rounded px-3 py-2 focus:outline-none focus:ring-2 focus:ring-blue-400', 'rows': 5})
        }
