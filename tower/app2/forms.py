# forms.py
from django import forms


from .models import *


class AssemblyForm(forms.ModelForm):
    hardware_items = forms.ModelMultipleChoiceField(
        queryset=SelectedHardware.objects.all(),
        widget=forms.SelectMultiple,
        required=False
    )

    class Meta:
        model = AssemblyData
        fields = ['assembly_name', 'total_quantity', 'part_type', 'hardware_items']
        
    def __init__(self, *args, **kwargs):
        company = kwargs.pop('company', None)
        super().__init__(*args, **kwargs)
        # No need for stu_number filtering anymore



from django import forms

class CutsheetUploadForm(forms.Form):
    pdf = forms.FileField(label="Select a PDF", required=True)
    keyword = forms.CharField(label="Keyword/Name to Search", required=True)


class UploadCutsheet(forms.Form):
    pdf_file = forms.FileField(label="Select a PDF", widget=forms.ClearableFileInput(attrs={'accept': 'application/pdf'}))


from .models import StuNo

class MaterialOrderForm(forms.Form):
    mn = forms.CharField(max_length=100,label="Material Number")
    qty = forms.IntegerField()
    str_number = forms.ModelChoiceField(queryset=StuNo.objects.all())


class MaterialOrderForm1(forms.Form):
    mn = forms.CharField(max_length=100, label="Material Number")
    qty = forms.IntegerField()
    UNIT_CHOICES = [
        ('EA', 'Each'),
        ('KG', 'Kilogram'),
        ('LBS', 'Pounds'),
        ('FT', 'Feet'),
        ('IN', 'Inches')
    ]
    unit = forms.ChoiceField(choices=UNIT_CHOICES, required=False)
    str_number = forms.CharField(max_length=100, label="Structure Number")
    
import re
from django.core.exceptions import ValidationError

class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name']
    
    def clean_name(self):
        name = self.cleaned_data.get('name')
        if name:
            # Remove any leading/trailing whitespace
            name = name.strip()
            
            # Check if name contains only letters, spaces, and allowed characters
            if not re.match(r'^[a-zA-Z\s\-\.]+$', name):
                raise ValidationError(
                    'Client name can only contain letters, spaces, hyphens, and periods.'
                )
            
            # Convert to uppercase (optional, based on your save method)
            name = name.upper()
            
        return name
        
from django.db import IntegrityError
     
        
class Assembly3DModelForm(forms.ModelForm):
    class Meta:
        model = Assembly3DModel
        fields = ['name', 'part_type', 'glb_file', 'length', 'height', 'width', 
                 'j_dimension', 'radius', 'diameter', 'b_dimension', 'f_dimension',
                 'pd_dimension', 'd_dimension', 'c_dimension', 'bd_dimension',
                 't_diameter', 't_dimension', 's_dimension', 's_diameter', 'bd_diameter']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter model name'}),
            'part_type': forms.Select(attrs={'class': 'form-control'}),
            'glb_file': forms.FileInput(attrs={'class': 'form-control', 'accept': '.glb'}),
        }
    
    def __init__(self, *args, **kwargs):
        self.company = kwargs.pop('company', None)
        super().__init__(*args, **kwargs)
        
        # Add form-control class to all dimension fields
        for field_name, field in self.fields.items():
            if field_name not in ['name', 'part_type', 'glb_file']:
                field.widget.attrs['class'] = 'form-control dimension-field'
                field.widget.attrs['placeholder'] = field.label
    
    def clean(self):
        cleaned_data = super().clean()
        name = cleaned_data.get('name')
        part_type = cleaned_data.get('part_type')
        
        # Check for duplicate before saving
        if name and part_type and self.company:
            # Check if a model with same name, company, and part_type already exists
            existing_model = Assembly3DModel.objects.filter(
                name=name,
                company=self.company,
                part_type=part_type
            )
            
            # If we're updating an existing instance, exclude it from the check
            if self.instance and self.instance.pk:
                existing_model = existing_model.exclude(pk=self.instance.pk)
            
            if existing_model.exists():
                # Add error to both name and part_type fields for better visibility
                self.add_error(
                    'name', 
                    f'A 3D model with this name and part type already exists. Please choose a different name or part type.'
                )
                self.add_error(
                    'part_type', 
                    f'A 3D model with name "{name}" and this part type already exists.'
                )
        
        return cleaned_data
    
    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.company:
            instance.company = self.company
        if commit:
            try:
                instance.save()
            except IntegrityError:
                # This should not happen if clean() method works properly
                raise forms.ValidationError(
                    "A 3D model with this name and part type already exists for your company."
                )
        return instance