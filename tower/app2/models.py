from django.db import models
from .models import *


import os
from django.core.files import File
from django.conf import settings

class Company(models.Model):
    name = models.CharField(max_length=100, unique=True)
   

    def save(self, *args, **kwargs):
        self.name = self.name.upper()
        super(Company, self).save(*args, **kwargs)

    def __str__(self):
        return self.name

class StuNo(models.Model):
    str_number = models.CharField(max_length=100, unique=True)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='stu_numbers')

    def __str__(self):
        return self.str_number

# class MaterialOrder1(models.Model):
#     assembly_id = models.CharField(max_length=100,unique=True)
#     assembly_category = models.CharField(max_length=100)
#     mn = models.CharField(max_length=100,unique=True)
#     dwg_no = models.CharField(max_length=100)  # New field for DWG No
#     description = models.TextField()
#     total = models.IntegerField()
#     str_numbers = models.ManyToManyField(StuNo, related_name='material_orders')  # Many-to-many relation

#     def __str__(self):
#         return self.assembly_id



class MaterialOrder1(models.Model):
    pass
    # assembly_id = models.IntegerField()  # Removed unique=True
    # assembly_category = models.CharField(max_length=100)
    # mn = models.IntegerField(null=True, blank=True)  # Removed max_length
    # dwg_no = models.CharField(max_length=100)  # DWG No field
    # description = models.TextField()
    # total = models.IntegerField()
    # type = models.CharField(max_length=100, null=True, blank=True)  # New field for type
    # count = models.IntegerField(null=True, blank=True)  # New field for count
    # item = models.CharField(max_length=255, null=True, blank=True)  # New field for item
    # unit = models.CharField(
    #     max_length=100,
    #     null=True,
    #     blank=True,
    #     choices=[
    #         ('EA', 'Each'),
    #         ('KG', 'Kilogram'),
    #         ('LBS', 'Pounds'),
    #         ('FT', 'Feet'),
    #         ('IN', 'Inches'),
    #         ('CUSTOM', 'Custom')
    #     ]
    # )
    # qty = models.IntegerField(null=True, blank=True)  # New field for quantity
    # no_of_assemblies = models.IntegerField(null=True, blank=True)  # New field for number of assemblies
    # assembly_total = models.IntegerField(null=True, blank=True)  # New field for assembly total
    # cutsheet = models.FileField(upload_to='cutsheets/', null=True, blank=True)  # File field for cutsheet
    # str_numbers = models.ManyToManyField('StuNo', related_name='material_orders')  # Many-to-many relation

    # class Meta:
    #     unique_together = ('assembly_id', 'mn', 'assembly_category')  # Composite unique constraint

    # def fetch_and_save_cutsheets(self):
    #     if self.mn:
    #         cutsheet_folder = os.path.join(settings.MEDIA_ROOT, 'Catalog_Cutsheets', str(self.mn))
    #         if os.path.exists(cutsheet_folder):
    #             for file_name in os.listdir(cutsheet_folder):
    #                 file_path = os.path.join(cutsheet_folder, file_name)
    #                 if file_name.endswith('.pdf'):  # Check if file is a PDF
    #                     with open(file_path, 'rb') as file:
    #                         self.cutsheet.save(file_name, File(file), save=True)
    #                     break  # Save only the first PDF
    #     self.save()

    # def __str__(self):
    #     return str(self.assembly_id)

    
from django.utils import timezone


class MaterialOrder2(models.Model):
    mn = models.CharField(max_length=100)  # Removed unique=True
    description = models.TextField()
    unit = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        choices=[
            ('EA', 'Each'),
            ('KG', 'Kilogram'),
            ('LBS', 'Pounds'),
            ('FT', 'Feet'),
            ('IN', 'Inches')
           
        ]
    )
    qty = models.IntegerField(null=True, blank=True)
    str_number = models.CharField(max_length=100)  # Added str_number field
    company = models.ForeignKey('Company', on_delete=models.CASCADE, related_name='material_orders')  # ADD THIS

    def __str__(self):
        return self.mn


class DeletedMaterialOrder(models.Model):
    material_order = models.ForeignKey(MaterialOrder2, on_delete=models.CASCADE)
    mn = models.CharField(max_length=100)
    description = models.TextField()
    unit = models.CharField(
        max_length=100,
        null=True,
        blank=True,
        choices=[
            ('EA', 'Each'),
            ('KG', 'Kilogram'),
            ('LBS', 'Pounds'),
            ('FT', 'Feet'),
            ('IN', 'Inches')
          
        ]
    )
    qty = models.IntegerField(null=True, blank=True)
    deleted_at = models.DateTimeField(default=timezone.now)
    company = models.ForeignKey('Company', on_delete=models.CASCADE, related_name='deleted_orders')  # ADD THIS

    def __str__(self):
        return f"{self.mn} - {self.qty}"
    
    
class Assembly3DModel(models.Model):
    PART_TYPE_CHOICES = [
        ('line-tower', 'Line & Tower Hardware'),
        ('suspension', 'Suspension Clamps'),
        ('deadends', 'Deadends'),
        ('splices', 'Splices & Sleeves'),
        ('terminals', 'Terminals & Taps'),
        ('conductor', 'Conductor Protection'),
    ]
    
    UNITS = [
        ('LBS', 'LBS'),
        ('KIP', 'KIP'),
        ('KN', 'KN'),
        ('N', 'N'),
        ('KG', 'KG'),
        ('FT', 'FT'),
        ('IN', 'IN'),
        ('CUSTOM', 'Custom'),
    ]
    
    name = models.CharField(max_length=255)
    part_type = models.CharField(max_length=100, choices=PART_TYPE_CHOICES)
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='assembly_3d_models')
    glb_file = models.FileField(upload_to='assemblies/3d_models/')
    
    strength = models.FloatField(help_text="Strength value for this model", default=0.0)
    unit = models.CharField(max_length=10, choices=UNITS, default='EA')
    custom_unit = models.CharField(max_length=50, blank=True, null=True, help_text="Custom unit name")
    
    # Dimensions
    length = models.CharField(max_length=50, null=True, blank=True, verbose_name="L (mm)")
    height = models.CharField(max_length=50, null=True, blank=True, verbose_name="H (mm)")
    width = models.CharField(max_length=50, null=True, blank=True, verbose_name="W (mm)")
    depth = models.CharField(max_length=50, null=True, blank=True, verbose_name="Dept")
    j_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="J (mm)")
    radius = models.CharField(max_length=50, null=True, blank=True, verbose_name="R (mm)")
    diameter = models.CharField(max_length=50, null=True, blank=True, verbose_name="Diameter (mm)")
    b_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="B (mm)")
    f_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="F (mm)")
    pd_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="PD (mm)")
    d_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="D (mm)")
    c_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="C (mm)")
    bd_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="BD (mm)")
    t_diameter = models.CharField(max_length=50, null=True, blank=True, verbose_name="T Diameter (mm)")
    t_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="T (mm)")
    s_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="S (mm)")
    s_diameter = models.CharField(max_length=50, null=True, blank=True, verbose_name="S Diameter (mm)")
    bd_diameter = models.CharField(max_length=50, null=True, blank=True, verbose_name="BD Diameter (mm)")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['name', 'company', 'part_type']
    
    def __str__(self):
        return f"{self.name} - {self.company.name}"
    
    @property
    def display_unit(self):
        """Return the unit to display, handling custom units"""
        if self.unit == 'CUSTOM' and self.custom_unit:
            return self.custom_unit
        return self.get_unit_display()
    
class SelectedHardware(models.Model):
    name = models.CharField(max_length=255, unique=True)
    part_type = models.CharField(max_length=100)
    model_url = models.URLField(blank=True, null=True)  
    assembly_3d_model = models.ForeignKey(Assembly3DModel, on_delete=models.SET_NULL, null=True, blank=True, related_name='hardware_items')
    original_dimensions = models.JSONField(null=True, blank=True)  # Stores original dimensions as JSON
    is_resized = models.BooleanField(default=False)  # Flag to indicate if dimensions were modified
    
    # Changed all FloatFields to CharFields
    length = models.CharField(max_length=50, null=True, blank=True, verbose_name="L (mm)")
    height = models.CharField(max_length=50, null=True, blank=True, verbose_name="H (mm)")
    width = models.CharField(max_length=50, null=True, blank=True, verbose_name="W (mm)")
    j_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="J (mm)")
    radius = models.CharField(max_length=50, null=True, blank=True, verbose_name="R (mm)")
    diameter = models.CharField(max_length=50, null=True, blank=True, verbose_name="Diameter (mm)")
    b_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="B (mm)")
    f_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="F (mm)")
    pd_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="PD (mm)")
    d_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="D (mm)")
    c_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="C (mm)")
    bd_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="BD (mm)")
    t_diameter = models.CharField(max_length=50, null=True, blank=True, verbose_name="T Diameter (mm)")
    t_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="T (mm)")
    s_dimension = models.CharField(max_length=50, null=True, blank=True, verbose_name="S (mm)")
    s_diameter = models.CharField(max_length=50, null=True, blank=True, verbose_name="S Diameter (mm)")
    bd_diameter = models.CharField(max_length=50, null=True, blank=True, verbose_name="BD Diameter (mm)")

    def __str__(self):
        return f"{self.name} ({self.part_type})"
    
    @property
    def get_model_url(self):
        """Get model URL from either direct URL or assembly 3D model"""
        if self.assembly_3d_model and self.assembly_3d_model.glb_file:
            return self.assembly_3d_model.glb_file.url
        return self.model_url
    
    
import uuid

class AssemblyData(models.Model):
    assembly_name = models.CharField(max_length=255)
    total_quantity = models.IntegerField()
    part_type = models.CharField(max_length=100)
    hardware_items = models.ManyToManyField(SelectedHardware, related_name='assemblies')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='assembly_data')  # 👈 Add this line
    glb_file = models.FileField(upload_to='assemblies/glb_files/', null=True, blank=True)
    scene_data = models.JSONField(null=True, blank=True)  # To store the scene state
    
    def __str__(self):
        return self.assembly_name 
    
    def save_glb_file(self, glb_data):
        filename = f"assembly_{self.id}_{uuid.uuid4().hex[:8]}.glb"
        self.glb_file.save(filename, glb_data)
        self.save()

    

class Cutsheet(models.Model):
    name = models.CharField(max_length=255)
    file = models.FileField(upload_to='cutsheetss/')

    def __str__(self):
        return self.name
    
    
    

# models.py (already exists)
class Catalog(models.Model):
    catalog_no = models.CharField(max_length=50)
    name = models.CharField(max_length=255)
    manufacturer = models.CharField(max_length=255)
    total_parts = models.PositiveIntegerField(default=0)
    file = models.FileField(upload_to='catalogs/')
    file_type = models.CharField(
        max_length=20,
        choices=[
            ('excel', 'Excel'), 
            ('pdf', 'PDF'),
            ('csv', 'CSV'),
            ('docx', 'Word'),
            ('pptx', 'PowerPoint'),
            ('text', 'Text')
        ],
        default='excel'
    )
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='catalog')

    def __str__(self):
        return self.name
   
class Hardware(models.Model):
    hardware_no = models.CharField(max_length=50)
    name = models.CharField(max_length=255)
    manufacturer = models.CharField(max_length=255)
    total_parts = models.PositiveIntegerField(default=0)
    file = models.FileField(upload_to='hardware/')
    file_type = models.CharField(
        max_length=20,
        choices=[
            ('excel', 'Excel'), 
            ('pdf', 'PDF'),
            ('csv', 'CSV'),
            ('docx', 'Word'),
            ('pptx', 'PowerPoint'),
            ('text', 'Text')
        ],
        default='excel'
    )
  
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='hardware')

    def __str__(self):
        return self.name



class Coversheet(models.Model):
    hardware_no = models.CharField(max_length=50)
    name = models.CharField(max_length=255)
    manufacturer = models.CharField(max_length=255)
    total_parts = models.PositiveIntegerField(default=0)  # Defaults to 0 for non-Excel files
    file = models.FileField(upload_to='coversheets/')
    file_type = models.CharField(
        max_length=10,
        choices=[('excel', 'Excel'), ('pdf', 'PDF')],
        default='excel'
    )
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='coversheets')  # Add company field


    def __str__(self):
        return self.name
    
    
class Import_Assembly(models.Model):
    assembly_no = models.CharField(max_length=50)
    name = models.CharField(max_length=255)
    manufacturer = models.CharField(max_length=255)
    total_parts = models.PositiveIntegerField(default=0)
    file = models.FileField(upload_to='import_assemblies/')
    file_type = models.CharField(
        max_length=20,
        choices=[
            ('excel', 'Excel'), 
            ('pdf', 'PDF'),
            ('csv', 'CSV'),
            ('docx', 'Word'),
            ('pptx', 'PowerPoint'),
            ('text', 'Text')
        ],
        default='excel'
    )
    company = models.ForeignKey(
        Company, 
        on_delete=models.CASCADE, 
        related_name="import_assemblies"
    )

    def __str__(self):
        return self.name

from django.db import models, transaction
from django.db.models import Max
from django.core.files.storage import FileSystemStorage

class CustomFileSystemStorage(FileSystemStorage):
    def delete(self, name):
        # Don't actually delete the file
        pass

class Assembly(models.Model):
    assembly_idd = models.IntegerField()  # Not globally unique anymore
    assembly_file = models.FileField(
            upload_to='assembly_files/',
            null=True,
            blank=True,
            storage=CustomFileSystemStorage()  # Use our custom storage
    )    
    assembly_category = models.CharField(max_length=100)
    dwg_no = models.CharField(max_length=100)
    type_description = models.TextField()
    total = models.IntegerField()
    str_numbers = models.ManyToManyField('StuNo', related_name='assemblies')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='assemblies')
    assembly_data = models.ForeignKey(
        'AssemblyData', 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True, 
        related_name='assemblies'
    )  # New field

    class Meta:
        unique_together = ('company', 'assembly_idd')  # Enforce uniqueness per company

    def save(self, *args, **kwargs):
        if not self.pk:
            with transaction.atomic():
                # Get the highest existing assembly_idd for this company
                max_id = Assembly.objects.filter(company=self.company).aggregate(
                    max_id=Max('assembly_idd')
                )['max_id']
                self.assembly_idd = (max_id or 0) + 1

        super().save(*args, **kwargs)

    def __str__(self):
        return f"Assembly {self.assembly_idd} - {self.assembly_category}"


class AssemblyPart(models.Model):
    assembly = models.ForeignKey(Assembly, on_delete=models.CASCADE, related_name='parts')  # One-to-Many relation
    catalog_entry = models.ForeignKey('PartCatalog', on_delete=models.SET_NULL, null=True, blank=True, related_name='assembly_parts')
    part_number = models.CharField(max_length=50)  # Part number (not unique)
    part_description = models.TextField()  # Description of the part
    count = models.IntegerField(null=True, blank=True)  # Count of parts
    item = models.CharField(max_length=255, null=True, blank=True)  # Item details
    unit = models.CharField(
        max_length=100,
        null=True,
        blank=True,
    )
    qty = models.IntegerField(null=True, blank=True)  # Quantity
    no_of_assemblies = models.IntegerField(null=True, blank=True)  # Number of assemblies
    assembly_total = models.IntegerField(null=True, blank=True)  # Total per assembly
    cutsheet = models.FileField(upload_to='cutsheets/', null=True, blank=True)  # Cutsheet file
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='assemblies_part')  

    def fetch_and_save_cutsheets(self):
        if not self.part_number:
            return False

        # Look in Catalog_Cutsheets/[part_number]/ for files
        catalog_dir = os.path.join(settings.MEDIA_ROOT, 'Catalog_Cutsheets', str(self.part_number))
        
        if not os.path.exists(catalog_dir):
            # Try alternative case variations if exact match not found
            variations = [
                str(self.part_number).upper(),
                str(self.part_number).lower(),
                str(self.part_number).title(),
            ]
            for variation in variations:
                variation_path = os.path.join(settings.MEDIA_ROOT, 'Catalog_Cutsheets', variation)
                if os.path.exists(variation_path):
                    catalog_dir = variation_path
                    break
            else:
                return False  # No matching folder found
        
        try:
            # Get all supported files in the directory
            supported_extensions = ['.pdf', '.xlsx', '.xls', '.csv', '.txt']
            files = [f for f in os.listdir(catalog_dir) 
                    if os.path.splitext(f.lower())[1] in supported_extensions]
            
            if not files:
                return False  # No supported files found
            
            # Sort files to get the most recent one (by modification time)
            files.sort(key=lambda x: os.path.getmtime(os.path.join(catalog_dir, x)), reverse=True)
            
            # Take the first (most recent) file
            file_path = os.path.join(catalog_dir, files[0])
            
            # Save it to the cutsheet field with original name
            with open(file_path, 'rb') as file:
                self.cutsheet.save(files[0], File(file), save=True)
            return True
            
        except Exception as e:
            print(f"Error fetching cutsheet for part {self.part_number}: {e}")
            return False
    
    def save_cutsheet_to_catalog(self, uploaded_file=None):
        if not self.part_number:
            return False
            
        # Create Catalog_Cutsheets/[part_number] directory if it doesn't exist
        catalog_dir = os.path.join(settings.MEDIA_ROOT, 'Catalog_Cutsheets', str(self.part_number))
        os.makedirs(catalog_dir, exist_ok=True)
        
        # Determine the filename
        if uploaded_file:
            # Use original filename but ensure it has the part number
            original_name = uploaded_file.name
            base, ext = os.path.splitext(original_name)
            
            # Use part number as base name with original extension
            filename = f"{self.part_number}{ext}"
            
            # Handle duplicate filenames
            counter = 1
            while os.path.exists(os.path.join(catalog_dir, filename)):
                filename = f"{self.part_number}_{counter}{ext}"
                counter += 1
        elif self.cutsheet:
            # If using existing cutsheet, maintain its extension
            original_name = os.path.basename(self.cutsheet.name)
            base, ext = os.path.splitext(original_name)
            filename = f"{self.part_number}{ext}"
        else:
            return False
        
        # Save path for the catalog cutsheet
        catalog_path = os.path.join(catalog_dir, filename)
        
        try:
            # If a new file was uploaded, save it
            if uploaded_file:
                with open(catalog_path, 'wb+') as destination:
                    for chunk in uploaded_file.chunks():
                        destination.write(chunk)
                
                # Also update the instance's cutsheet field
                self.cutsheet.save(filename, uploaded_file, save=False)
                return True
                
            # If no file was uploaded but we have a cutsheet, copy it to catalog
            elif self.cutsheet and not os.path.exists(catalog_path):
                with open(self.cutsheet.path, 'rb') as source, open(catalog_path, 'wb') as destination:
                    destination.write(source.read())
                return True
                
        except Exception as e:
            print(f"Error saving cutsheet to catalog: {e}")
            return False
                
                
    def get_available_cutsheets(self):
        if not self.part_number:
            return []
        
        catalog_dir = os.path.join(settings.MEDIA_ROOT, 'Catalog_Cutsheets', str(self.part_number))
        if not os.path.exists(catalog_dir):
            return []
        
        pdf_files = [f for f in os.listdir(catalog_dir) if f.lower().endswith('.pdf')]
        return sorted(pdf_files)

    def __str__(self):
        return f"Part {self.part_number} for Assembly {self.assembly.assembly_idd}"


class PartCatalog(models.Model):
    part_number = models.CharField(max_length=50)
    part_description = models.TextField(blank=True, null=True)  
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='part_catalogs')

    def __str__(self):
        return f"{self.part_number} ({self.company.name})"

from django.db import models

class CreateHardware(models.Model):
    name = models.CharField(max_length=255)
    type_of_hardware = models.CharField(max_length=255)
    selected_options = models.TextField(blank=True)
    unit = models.CharField(max_length=20, choices=[('Inches', 'Inches')])
    company = models.ForeignKey('Company', on_delete=models.CASCADE, related_name='hardwares')
    
    # File uploads - now supports CSV or PDF
    csv_file = models.FileField(upload_to='hardware_sub_category/', null=True, blank=True)
    glb_file = models.FileField(upload_to='hardware_glb_files/', null=True, blank=True)
    
    # Dimension fields
    length = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    height = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    width = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    j_dimension = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    radius = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    diameter = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    b_dimension = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    f_dimension = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    pd_dimension = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    d_dimension = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    c_dimension = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    bd_dimension = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    t_diameter = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    t_dimension = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    s_dimension = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    s_diameter = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    bd_diameter = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Custom dimensions stored as JSON
    custom_dimensions = models.JSONField(null=True, blank=True, default=dict)

    def __str__(self):
        return self.name


class GLBModel(models.Model):
    UNITS = [
        ('LBS', 'LBS'),
        ('KIP', 'KIP'),
        ('KN', 'KN'),
        ('N', 'N'),
        ('KG', 'KG'),
        ('FT', 'FT'),
        ('IN', 'IN'),
        ('CUSTOM', 'Custom'),
    ]
    
    name = models.CharField(max_length=255)
    glb_file = models.FileField(upload_to='glb_models/', blank=True, null=True)  # Made optional
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='glb_models')
    strength = models.FloatField(help_text="Strength value for this model", default=0.0)
    unit = models.CharField(max_length=10, choices=UNITS, default='EA')
    custom_unit = models.CharField(max_length=50, blank=True, null=True, help_text="Custom unit name")

    def __str__(self):
        return self.name
    
    def has_glb_file(self):
        return bool(self.glb_file)
    
    
    
    
class GeneralCatalog(models.Model):
    part_no = models.CharField(max_length=50, blank=True)
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    manufacturer = models.CharField(max_length=255, blank=True)
    uom = models.CharField(max_length=20, blank=True, verbose_name="Unit of Measurement")
    file = models.FileField(upload_to='general_catalog/')
    glb_file = models.FileField(upload_to='general_catalog_glb/', null=True, blank=True)
    file_type = models.CharField(
        max_length=20,
        choices=[
            ('excel', 'Excel'), 
            ('pdf', 'PDF'),
            ('csv', 'CSV'),
        ],
        default='excel'
    )
    company = models.ForeignKey('Company', on_delete=models.CASCADE, related_name='general_catalog')

    def __str__(self):
        return f"{self.part_no} - {self.name}"
    
    def save(self, *args, **kwargs):
        # Auto-detect file_type from file name if not set
        if self.file and not self.file_type:
            file_name = self.file.name
            ext = os.path.splitext(file_name)[1].lower().replace('.', '')
            if ext in ['pdf', 'csv', 'xlsx', 'xls']:
                self.file_type = ext
        super().save(*args, **kwargs)

    

class CutsheetCatalog(models.Model):
    part_no = models.CharField(max_length=50)  
    name = models.CharField(max_length=255)
    drawing_no = models.CharField(max_length=50, blank=True)  # Unique to Cutsheet
    file = models.FileField(upload_to='cutsheet_catalog/')
    file_type = models.CharField(
        max_length=20,
        choices=[
            ('pdf', 'PDF'),  
            ('docx', 'Word'),
            ('image', 'Image'),
            ('excel', 'Excel'),  # Added Excel
            ('csv', 'CSV'),      # Added CSV
        ],
        default='pdf'
    )
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='cutsheet_catalog')

    def __str__(self):
        return f"{self.drawing_no} - {self.name}"
    
    def save(self, *args, **kwargs):
        # Auto-detect file_type from file name if not set
        if self.file and not self.file_type:
            file_name = self.file.name
            ext = os.path.splitext(file_name)[1].lower().replace('.', '')
            # Map extensions to file types
            extension_map = {
                'pdf': 'pdf',
                'docx': 'docx',
                'doc': 'docx',
                'jpg': 'image',
                'jpeg': 'image',
                'png': 'image',
                'gif': 'image',
                'xlsx': 'excel',
                'xls': 'excel',
                'csv': 'csv',
                'txt': 'csv'  # Treat txt as CSV for simplicity
            }
            if ext in extension_map:
                self.file_type = extension_map[ext]
        super().save(*args, **kwargs)