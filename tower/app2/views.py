from django.shortcuts import render
from .models import *
# Create your views here.
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt  # Only for development, use proper CSRF in production
@require_POST
def search_view(request):
    search_term = request.POST.get('search_term', '').lower()
    
    # For current page content search (client-side will handle this)
    # For database search, you would add logic here
    
    return JsonResponse({
        'status': 'success',
        'results': []
    })
    
def home(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    return render(request,'app2/home.html',{
        'company_name': company_name,
        'company_names': company_names
    })

def blank_page(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    return render(request,'app2/blank_project.html',{
        'company_name': company_name,
        'company_names': company_names
    })


def v1(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]

    if company_name:
        company = get_object_or_404(Company, name=company_name)
        # Get all STR numbers that have assemblies in this company
        stu_numbers = StuNo.objects.filter(assemblies__company=company).distinct()
    else:
        stu_numbers = StuNo.objects.none()

    return render(request, 'app2/v1.html', {
        'company_name': company_name,
        'company_names': company_names,
        'stu_numbers': stu_numbers,
    })

def get_assemblies_for_str(request, str_number):
    try:
        stu_no = StuNo.objects.get(str_number=str_number)
        # Get assemblies for this STR number that have assembly_data
        assemblies = Assembly.objects.filter(
            str_numbers=stu_no,
            assembly_data__isnull=False
        ).select_related('assembly_data')
        
        assemblies_data = []
        
        for assembly in assemblies:
            assemblies_data.append({
                'id': assembly.assembly_data.id,
                'name': assembly.assembly_data.assembly_name,
                'total_quantity': assembly.assembly_data.total_quantity,
                'part_type': assembly.assembly_data.part_type,
            })
            
        return JsonResponse({
            'success': True,
            'assemblies': assemblies_data,
        })
    except StuNo.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'STR number not found'})

def get_parts_for_assembly(request, assembly_id):
    try:
        assembly_data = AssemblyData.objects.get(id=assembly_id)
        parts = assembly_data.hardware_items.all()
        parts_data = []
        
        for part in parts:
            parts_data.append({
                'id': part.id,
                'name': part.name,
                'part_type': part.part_type,
                'model_url': part.model_url,
                'uuid': str(uuid.uuid4())  # Generate a unique UUID for each part
            })
            
        return JsonResponse({
            'success': True,
            'parts': parts_data,
            'glb_url': assembly_data.glb_file.url if assembly_data.glb_file else None,
            'scene_data': assembly_data.scene_data
        })
    except AssemblyData.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Assembly not found'})
    
    
def v2(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    return render(request,'app2/v2.html',{
        'company_name': company_name,
        'company_names': company_names
    })

from django.db.models import Prefetch

def v3(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    search_query = request.GET.get('search', '').strip()
    
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    # Get assemblies for the selected company with search functionality
    assemblies = []
    assembly_parts = []
    if company_name:
        company = Company.objects.filter(name=company_name).first()
        if company:
            assemblies = Assembly.objects.filter(company=company)
            
            # Apply search filter if search query exists
            if search_query:
                assemblies = assemblies.filter(
                    Q(assembly_idd__icontains=search_query) |
                    Q(assembly_category__icontains=search_query) |
                    Q(dwg_no__icontains=search_query) |
                    Q(type_description__icontains=search_query)
                )
            
            assemblies = assemblies.prefetch_related(
                Prefetch('parts', queryset=AssemblyPart.objects.select_related('catalog_entry'))
            ).order_by('assembly_idd')
            
            # Get all assembly parts for the company
            assembly_parts = AssemblyPart.objects.filter(company=company) \
                       .select_related('assembly') \
                       .order_by('assembly__assembly_idd', 'part_number')
    
    return render(request, 'app2/v3.html', {
        'company_name': company_name,
        'company_names': company_names,
        'assemblies': assemblies,
        'assembly_parts': assembly_parts,
        'search_query': search_query,
    })
    

from django.db.models import Sum, F, Count

def v4(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    # Get assemblies for the selected company
    assemblies = []
    company = None
    
    if company_name:
        company = Company.objects.filter(name=company_name).first()
        if company:
            # Get all assemblies with prefetched parts
            assemblies = Assembly.objects.filter(company=company)\
                           .prefetch_related(
                               'str_numbers',
                               Prefetch('parts', queryset=AssemblyPart.objects.select_related('catalog_entry'))
                           )\
                           .order_by('assembly_idd')
    
    return render(request, 'app2/v4.html', {
        'company_name': company_name,
        'company_names': company_names,
        'assemblies': assemblies,
        'company': company,
    })

def v5(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    # Get assemblies with prefetched parts
    assemblies = []
    if company_name:
        company = Company.objects.filter(name=company_name).first()
        if company:
            assemblies = Assembly.objects.filter(company=company)\
                           .prefetch_related(
                               Prefetch('parts', queryset=AssemblyPart.objects.all())
                           )\
                           .order_by('assembly_idd')
    
    return render(request, 'app2/v5.html', {
        'company_name': company_name,
        'company_names': company_names,
        'assemblies': assemblies,
    })

def v6(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    # Initialize data structures
    assemblies = []
    table_data = []
    numeral_totals = []
    numeral_range = range(10)
    
    if company_name:
        company = Company.objects.filter(name=company_name).first()
        if company:
            # Get assemblies with prefetched parts
            assemblies = Assembly.objects.filter(company=company)\
                           .prefetch_related(
                               Prefetch('parts', queryset=AssemblyPart.objects.all()),
                               'str_numbers'
                           )\
                           .order_by('assembly_idd')
            
            # Prepare Str No. Count data
            all_str_numbers = StuNo.objects.filter(company=company)
            numeral_counts = {i: 0 for i in range(10)}
            
            # Prepare table data
            for index, str_instance in enumerate(all_str_numbers, start=1):
                str_number = str_instance.str_number  # Changed from str_instance.str_number to str_instance.number
                digit_count = {i: str_number.count(str(i)) for i in range(10)}
                
                # Update total counts for each numeral
                for digit, count in digit_count.items():
                    numeral_counts[digit] += count
                
                row = {
                    'index': index,
                    'str_number': str_number,
                    'row_data': [digit_count[i] if digit_count[i] != 0 else "" for i in range(10)],
                }
                table_data.append(row)
            
            # Convert numeral_counts to a list for template
            numeral_totals = [numeral_counts[i] if numeral_counts[i] != 0 else "" for i in range(10)]
    
    return render(request, 'app2/v6.html', {
        'company_name': company_name,
        'company_names': company_names,
        'assemblies': assemblies,
        'table_data': table_data,
        'numeral_totals': numeral_totals,
        'numeral_range': numeral_range,
    })

def v7(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    # Initialize data structures
    assemblies = []
    table_data = []
    numeral_totals = []
    numeral_range = range(10)
    
    if company_name:
        company = Company.objects.filter(name=company_name).first()
        if company:
            # Get assemblies with prefetched parts for left table
            assemblies = Assembly.objects.filter(company=company)\
                           .prefetch_related(
                               Prefetch('parts', queryset=AssemblyPart.objects.all()),
                               'str_numbers'
                           )\
                           .order_by('assembly_idd')
            
            # Prepare Str No. Count data for right table
            all_str_numbers = StuNo.objects.filter(company=company)
            numeral_counts = {i: 0 for i in range(10)}
            
            # Prepare table data for right table
            for index, str_instance in enumerate(all_str_numbers, start=1):
                str_number = str_instance.str_number
                digit_count = {i: str_number.count(str(i)) for i in range(10)}
                
                # Update total counts for each numeral
                for digit, count in digit_count.items():
                    numeral_counts[digit] += count
                
                row = {
                    'index': index,
                    'str_number': str_number,
                    'row_data': [digit_count[i] if digit_count[i] != 0 else "" for i in range(10)],
                }
                table_data.append(row)
            
            # Convert numeral_counts to a list for template
            numeral_totals = [numeral_counts[i] if numeral_counts[i] != 0 else "" for i in range(10)]
    
    return render(request, 'app2/v7.html', {
        'company_name': company_name,
        'company_names': company_names,
        'assemblies': assemblies,
        'table_data': table_data,
        'numeral_totals': numeral_totals,
        'numeral_range': numeral_range,
    })

def v8(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    # Initialize data structures
    assemblies = []
    table_data = []
    numeral_totals = []
    numeral_range = range(10)
    
    if company_name:
        company = Company.objects.filter(name=company_name).first()
        if company:
            # Get assemblies for left side
            assemblies = Assembly.objects.filter(company=company)\
                           .prefetch_related('parts')\
                           .order_by('assembly_idd')
            
            # Prepare Str No. Count data for right side
            all_str_numbers = StuNo.objects.filter(company=company)
            numeral_counts = {i: 0 for i in range(10)}
            
            # Prepare table data for right table
            for index, str_instance in enumerate(all_str_numbers, start=1):
                str_number = str_instance.str_number
                digit_count = {i: str_number.count(str(i)) for i in range(10)}
                
                # Update total counts for each numeral
                for digit, count in digit_count.items():
                    numeral_counts[digit] += count
                
                row = {
                    'index': index,
                    'str_number': str_number,
                    'row_data': [digit_count[i] if digit_count[i] != 0 else "" for i in range(10)],
                }
                table_data.append(row)
            
            # Convert numeral_counts to a list for template
            numeral_totals = [numeral_counts[i] if numeral_counts[i] != 0 else "" for i in range(10)]
    
    return render(request, 'app2/v8.html', {
        'company_name': company_name,
        'company_names': company_names,
        'assemblies': assemblies,
        'table_data': table_data,
        'numeral_totals': numeral_totals,
        'numeral_range': numeral_range,
    })

def tab2(request):
    # Get the selected company from session
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    # Fetch assemblies for the selected company
    assemblies = Assembly.objects.filter(company=company).prefetch_related('parts').annotate(part_count=Count('parts')).order_by('assembly_idd')

    # Retrieve the highlighted ID from the session
    highlighted_id = request.session.pop('highlighted_id', None)

    return render(request, 'app2/tab2.html', {
        'assemblies': assemblies,
        'highlighted_id': highlighted_id,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })

    

    
def tab3(request):
    # Get the company name from the GET request or session
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    # Get all companies for the dropdown
    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]

    # Filter material orders based on the selected company
    material_orders = []
    if company_name:
        company = get_object_or_404(Company, name=company_name)
        material_orders = AssemblyPart.objects.filter(assembly__company=company)

    return render(request, 'app2/tab3.html', {
        'company_name': company_name,
        'company_names': company_names,
        'material_orders': material_orders,
    })

from collections import Counter
from django.db.models import Count



def tab4(request):
    # Get the selected company name from request or session
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    # Get all companies for dropdown
    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]

    # Filter StuNo based on the selected company
    all_str_numbers = []
    if company_name:
        company = get_object_or_404(Company, name=company_name)
        all_str_numbers = StuNo.objects.filter(company=company)

    # Initialize counts for each numeral (0-9)
    numeral_counts = {i: 0 for i in range(10)}

    # Prepare table data
    table_data = []
    for index, str_instance in enumerate(all_str_numbers, start=1):
        str_number = str_instance.str_number
        digit_count = {i: str_number.count(str(i)) for i in range(10)}

        # Update total counts for each numeral
        for digit, count in digit_count.items():
            numeral_counts[digit] += count

        row = {
            'index': index,
            'str_number': str_number,
            'row_data': [digit_count[i] if digit_count[i] != 0 else "" for i in range(10)],
        }
        table_data.append(row)

    # Convert numeral_counts to a list for easier template rendering
    numeral_totals = [numeral_counts[i] if numeral_counts[i] != 0 else "" for i in range(10)]

    context = {
        'table_data': table_data,
        'numeral_totals': numeral_totals,
        'numeral_range': range(10),
        'company_name': company_name,
        'company_names': company_names,
    }

    return render(request, 'app2/tab4.html', context)


from .models import MaterialOrder2


def tab5(request):
    # Fetch active data (remaining quantity > 0)
    active_data = MaterialOrder2.objects.filter(qty__gt=0).prefetch_related('str_numbers')
    removed_data = DeletedMaterialOrder.objects.select_related('material_order')

    return render(request, 'app2/tab5.html', {
        'active_data': active_data,
        'removed_data': removed_data,
    })
    
    
from django.conf import settings
import os
from .forms import UploadCutsheet


from django.utils.timezone import now
from django.utils import timezone
from .models import DeletedMaterialOrder

# this is for add now not for delete 
def delete_material_order(request):
    if request.method == "POST":
        mn_number = request.POST.get('mn_number')
        deleted_qty = request.POST.get('deleted_qty')
        str_number_id = request.POST.get('str_number')

        active_data = MaterialOrder2.objects.filter(qty__gt=0).prefetch_related('str_numbers')
        removed_data = DeletedMaterialOrder.objects.select_related('material_order')

        if not mn_number or not deleted_qty or not str_number_id:
            return render(request, 'app2/tab5.html', {
                'error_message': 'Invalid input. Please provide material number, quantity, and structure number.',
                'active_data': active_data,
                'removed_data': removed_data,
            })

        try:
            deleted_qty = int(deleted_qty)
        except ValueError:
            return render(request, 'app2/tab5.html', {
                'error_message': 'Invalid quantity entered.',
                'active_data': active_data,
                'removed_data': removed_data,
            })

        # Check if the material number exists
        material_orders = MaterialOrder2.objects.filter(mn=mn_number).prefetch_related('str_numbers')
        if not material_orders.exists():
            return render(request, 'app2/tab5.html', {
                'error_message': 'The material number does not exist in the database.',
                'active_data': active_data,
                'removed_data': removed_data,
            })

        for material_order in material_orders:
            if material_order.qty >= deleted_qty:
                material_order.qty -= deleted_qty
                material_order.save()

                deleted_order, created = DeletedMaterialOrder.objects.get_or_create(
                    material_order=material_order,
                    defaults={
                        'mn': material_order.mn,
                        'description': material_order.description,
                        'unit': material_order.unit,
                        'qty': deleted_qty,
                        'deleted_at': timezone.now(),
                    }
                )

                if not created:
                    deleted_order.qty += deleted_qty
                    deleted_order.save()

                if material_order.qty == 0:
                    material_order.delete()
                break
        else:
            return render(request, 'app2/tab5.html', {
                'error_message': 'Insufficient quantity to delete.',
                'active_data': active_data,
                'removed_data': removed_data,
            })

        return redirect('tab5')

    return redirect('tab5')




def c1(request):
    return render(request,'app2/c1.html')

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import CreateHardware

from collections import defaultdict

def c2(request):
    """Hardware From Existing - Display hardware grouped by type"""
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    # Get all hardware for this company
    all_hardwares = CreateHardware.objects.filter(company=company)
    
    # Group hardware by type
    grouped_hardwares = defaultdict(list)
    for hw in all_hardwares:
        grouped_hardwares[hw.type_of_hardware].append(hw.name)

    return render(request, 'app2/c2.html', {
        'company_name': company_name,
        'grouped_hardwares': dict(grouped_hardwares),
    })


def get_hardware_details(request):
    """Get complete hardware details including dimensions and file info"""
    hardware_name = request.GET.get('hardware_name')
    company_name = request.session.get('company_name')
    
    if not hardware_name:
        return JsonResponse({'success': False, 'error': 'No hardware name provided'})

    try:
        company = get_object_or_404(Company, name=company_name)
        hardware = get_object_or_404(CreateHardware, name=hardware_name, company=company)

        # Prepare dimensions data
        dimensions = {
            'Length': hardware.length,
            'Height': hardware.height,
            'Width': hardware.width,
            'J Dimension': hardware.j_dimension,
            'Radius': hardware.radius,
            'Diameter': hardware.diameter,
            'B Dimension': hardware.b_dimension,
            'F Dimension': hardware.f_dimension,
            'PD Dimension': hardware.pd_dimension,
            'D Dimension': hardware.d_dimension,
            'C Dimension': hardware.c_dimension,
            'BD Dimension': hardware.bd_dimension,
            'T Diameter': hardware.t_diameter,
            'T Dimension': hardware.t_dimension,
            'S Dimension': hardware.s_dimension,
            'S Diameter': hardware.s_diameter,
            'BD Diameter': hardware.bd_diameter,
        }
        
        # Filter out None/null values
        dimensions = {k: str(v) for k, v in dimensions.items() if v is not None}
        
        # Get custom dimensions
        custom_dimensions = hardware.custom_dimensions if hardware.custom_dimensions else {}

        # Get file information
        file_info = {
            'has_file': bool(hardware.csv_file),
            'file_name': hardware.csv_file.name if hardware.csv_file else None,
            'file_url': hardware.csv_file.url if hardware.csv_file else None,
            'file_type': 'csv' if hardware.csv_file and hardware.csv_file.name.lower().endswith('.csv') else 'pdf' if hardware.csv_file else None
        }

        return JsonResponse({
            'success': True,
            'hardware_name': hardware.name,
            'hardware_type': hardware.type_of_hardware,
            'dimensions': dimensions,
            'custom_dimensions': custom_dimensions,
            'file_info': file_info
        })

    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)})

    
from decimal import Decimal, InvalidOperation
import csv
import os
from django.conf import settings
    
def hardware_form(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)
    
    if request.method == "POST":
        name = request.POST.get('name', '').strip()
        type_of_hardware = request.POST.get('type_of_hardware', '').strip()
        uploaded_file = request.FILES.get('file_upload')
        glb_file = request.FILES.get('glb_file')
        
        # Basic validation
        if not name:
            messages.error(request, "Please enter a hardware name.")
            return redirect('hardware_form')
        
        if not type_of_hardware:
            messages.error(request, "Please select a hardware type.")
            return redirect('hardware_form')
        
        if not uploaded_file:
            messages.error(request, "Please upload a CSV or PDF file.")
            return redirect('hardware_form')
        
        # Validate file extension (CSV or PDF)
        file_extension = uploaded_file.name.lower().split('.')[-1]
        if file_extension not in ['csv', 'pdf']:
            messages.error(request, "Please upload a valid CSV or PDF file.")
            return redirect('hardware_form')
        
        # Validate GLB file extension if provided
        if glb_file and not glb_file.name.lower().endswith('.glb'):
            messages.error(request, "Please upload a valid GLB file (must end with .glb).")
            return redirect('hardware_form')
        
        # Check for existing hardware name
        existing_hardware = CreateHardware.objects.filter(
            company=company,
            type_of_hardware__iexact=type_of_hardware,
            name__iexact=name
        ).first()
        
        if existing_hardware:
            messages.error(request, f"Hardware with name '{name}' already exists in {type_of_hardware} category.")
            return redirect('hardware_form')
        
        # Create hardware entry
        try:
            # Collect dimension data
            dimensions_data = {
                'length': request.POST.get('length'),
                'height': request.POST.get('height'),
                'width': request.POST.get('width'),
                'j_dimension': request.POST.get('j_dimension'),
                'radius': request.POST.get('radius'),
                'diameter': request.POST.get('diameter'),
                'b_dimension': request.POST.get('b_dimension'),
                'f_dimension': request.POST.get('f_dimension'),
                'pd_dimension': request.POST.get('pd_dimension'),
                'd_dimension': request.POST.get('d_dimension'),
                'c_dimension': request.POST.get('c_dimension'),
                'bd_dimension': request.POST.get('bd_dimension'),
                't_diameter': request.POST.get('t_diameter'),
                't_dimension': request.POST.get('t_dimension'),
                's_dimension': request.POST.get('s_dimension'),
                's_diameter': request.POST.get('s_diameter'),
                'bd_diameter': request.POST.get('bd_diameter'),
            }
            
            # Collect custom dimensions
            custom_dimensions = {}
            custom_count = int(request.POST.get('custom_dimension_count', 0))
            for i in range(custom_count):
                key = request.POST.get(f'custom_key_{i}', '').strip()
                value = request.POST.get(f'custom_value_{i}', '').strip()
                if key and value:
                    custom_dimensions[key] = value
            
            # Helper function to convert to Decimal
            def to_decimal(value):
                if value and value.strip():
                    try:
                        return Decimal(value.strip())
                    except (InvalidOperation, ValueError):
                        return None
                return None
            
            # Create hardware with dimensions
            hardware = CreateHardware.objects.create(
                name=name,
                type_of_hardware=type_of_hardware,
                company=company,
                csv_file=uploaded_file,
                glb_file=glb_file,
                length=to_decimal(dimensions_data['length']),
                height=to_decimal(dimensions_data['height']),
                width=to_decimal(dimensions_data['width']),
                j_dimension=to_decimal(dimensions_data['j_dimension']),
                radius=to_decimal(dimensions_data['radius']),
                diameter=to_decimal(dimensions_data['diameter']),
                b_dimension=to_decimal(dimensions_data['b_dimension']),
                f_dimension=to_decimal(dimensions_data['f_dimension']),
                pd_dimension=to_decimal(dimensions_data['pd_dimension']),
                d_dimension=to_decimal(dimensions_data['d_dimension']),
                c_dimension=to_decimal(dimensions_data['c_dimension']),
                bd_dimension=to_decimal(dimensions_data['bd_dimension']),
                t_diameter=to_decimal(dimensions_data['t_diameter']),
                t_dimension=to_decimal(dimensions_data['t_dimension']),
                s_dimension=to_decimal(dimensions_data['s_dimension']),
                s_diameter=to_decimal(dimensions_data['s_diameter']),
                bd_diameter=to_decimal(dimensions_data['bd_diameter']),
                custom_dimensions=custom_dimensions if custom_dimensions else {}
            )
            
            # Determine file type
            file_type = 'csv' if file_extension == 'csv' else 'pdf'
            
            # Create corresponding GeneralCatalog entry with GLB file
            GeneralCatalog.objects.create(
                name=name,
                description=type_of_hardware,
                file=uploaded_file,
                glb_file=glb_file,  # ✅ Added: Save GLB file to GeneralCatalog
                file_type=file_type,
                company=company,
            )
            
            messages.success(request, f"'{name}' has been saved successfully to General Catalog!")
            return redirect('hardware_form')
            
        except Exception as e:
            messages.error(request, f"Error saving hardware: {str(e)}")
            return redirect('hardware_form')
    
    return render(request, 'app2/hardware_form.html', {
        'company_name': company_name,
    })


def check_hardware_exists(request):
    """Check if hardware name exists (removed CSV filename check)"""
    name = request.GET.get('name', '').strip()
    hardware_type = request.GET.get('type', '').strip()
    company_name = request.session.get('company_name')
    
    if not name or not hardware_type:
        return JsonResponse({'exists': False, 'error': 'Missing parameters'})
    
    try:
        company = Company.objects.get(name=company_name)
        exists = CreateHardware.objects.filter(
            company=company,
            type_of_hardware__iexact=hardware_type,
            name__iexact=name
        ).exists()
        
        return JsonResponse({
            'exists': exists,
            'message': exists and f"Hardware '{name}' already exists in {hardware_type} category" or ""
        })
        
    except Company.DoesNotExist:
        return JsonResponse({'exists': False, 'error': 'Company not found'})
    except Exception as e:
        return JsonResponse({'exists': False, 'error': str(e)})


def get_subcategories_csv(request):
    """Get subcategories from CSV file - only for CSV files"""
    hardware_name = request.GET.get('hardware_name')
    company_name = request.session.get('company_name')
    
    if not hardware_name:
        return JsonResponse({'success': False, 'error': 'No hardware name provided'})

    try:
        company = get_object_or_404(Company, name=company_name)
        hardware = get_object_or_404(CreateHardware, name=hardware_name, company=company)

        # Ensure file exists
        if not hardware.csv_file:
            return JsonResponse({'success': False, 'error': 'No file uploaded for this hardware'})

        # Check if it's actually a CSV file
        if not hardware.csv_file.name.lower().endswith('.csv'):
            return JsonResponse({'success': False, 'error': 'The uploaded file is not a CSV file. It may be a PDF.'})

        file_path = hardware.csv_file.path

        rows = []
        with open(file_path, newline='', encoding='utf-8-sig') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                cleaned_row = {
                    k.strip().lower().replace(" ", "_"): v.strip() if v else ""
                    for k, v in row.items()
                }
                rows.append(cleaned_row)

        if not rows:
            return JsonResponse({'success': False, 'error': 'CSV is empty'})

        return JsonResponse({'success': True, 'rows': rows})
        
    except Exception as e:
        return JsonResponse({'success': False, 'error': f'Error reading CSV: {str(e)}'})
    
    

def c3(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    return render(request,'app2/c3.html',{
        'company_name': company_name,
        'company_names': company_names
    })

def c4(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    return render(request,'app2/c4.html',{
        'company_name': company_name,
        'company_names': company_names
    })

def c5(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    
    return render(request,'app2/c5.html',{
        'company_name': company_name,
        'company_names': company_names
    })

def a1(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]

    # Get Assembly3DModel instances
    glb_models = Assembly3DModel.objects.filter(company__name=company_name) if company_name else []

    # Debug: Print what models are being fetched
    print(f"Company: {company_name}")
    print(f"Models fetched: {glb_models.count()}")
    for model in glb_models:
        print(f"  - {model.name}: width={model.width}, height={model.height}, length={model.length}, has_glb={bool(model.glb_file)}")

    return render(request, 'app2/a1.html', {
        'company_name': company_name,
        'company_names': company_names,
        'glb_models': glb_models,
    })

from django.shortcuts import redirect

def add_glb_model(request):
    if request.method == 'POST':
        company_name = request.session.get('company_name')
        if not company_name:
            return redirect('a1')
        
        try:
            company = Company.objects.get(name=company_name)
            
            # Get the unit value
            unit = request.POST.get('unit', 'EA')
            custom_unit = None
            
            # If custom unit is selected, get the custom unit value
            if unit == 'CUSTOM':
                custom_unit = request.POST.get('custom_unit', '').strip()
                # If custom unit is provided, use it; otherwise, fall back to 'EA'
                if not custom_unit:
                    unit = 'EA'
            
            # Create the model with optional GLB file
            GLBModel.objects.create(
                name=request.POST.get('name'),
                glb_file=request.FILES.get('glb_file'),  # This can be None
                company=company,
                strength=request.POST.get('strength', 0.0),
                unit=unit,
                custom_unit=custom_unit if unit == 'CUSTOM' else None
            )
            return redirect('a1')
        except Company.DoesNotExist:
            return redirect('a1')
    
    return render(request, 'app2/add_glb_model.html', {
        'company_name': request.session.get('company_name'),
        'units': GLBModel.UNITS
    })

from django.http import JsonResponse
from .models import GLBModel
import trimesh


import trimesh
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
import os

def extract_dimensions(glb_file_path):
    """Extract dimensions from GLB file using trimesh"""
    try:
        mesh = trimesh.load(glb_file_path)
        bounds = mesh.bounds  # returns [[min_x, min_y, min_z], [max_x, max_y, max_z]]
        min_corner, max_corner = bounds
        width = max_corner[0] - min_corner[0]
        height = max_corner[1] - min_corner[1]
        depth = max_corner[2] - min_corner[2]
        return {'width': width, 'height': height, 'depth': depth}
    except Exception as e:
        raise Exception(f"Failed to extract dimensions: {str(e)}")


def compare_models(request):
    """Compare selected Assembly3DModel instances using DB-stored dimensions only"""
    model_ids = request.GET.getlist('models[]')
    
    if len(model_ids) < 2:
        return JsonResponse({'error': 'Please select at least 2 models to compare.'}, status=400)
    
    try:
        models = Assembly3DModel.objects.filter(id__in=model_ids)
        if len(models) != len(model_ids):
            return JsonResponse({'error': 'One or more models not found.'}, status=404)
    except ValueError:
        return JsonResponse({'error': 'Invalid model ID.'}, status=400)

    dimensions = []
    for model in models:
        try:
            # Helper function to convert string to float safely (already in your code)
            def safe_float(value):
                if not value:
                    return None
                try:
                    cleaned = ''.join(c for c in str(value) if c.isdigit() or c in ['.', '-'])
                    if cleaned:
                        return float(cleaned)
                except:
                    pass
                return None
            
            # Directly use DB fields for dimensions (no GLB extraction)
            width_val = safe_float(model.width)
            height_val = safe_float(model.height)
            length_val = safe_float(model.length)  # Assuming length maps to depth
            
            dims = {
                'width': width_val,
                'height': height_val,
                'depth': length_val,  # Use length as depth
            }
            
            # Prepare model data (simplified, no GLB checks)
            model_data = {
                'id': model.id,
                'name': model.name,
                'part_type': model.get_part_type_display(),
                'strength': float(model.strength) if model.strength else 0,
                'display_unit': model.display_unit,
                'has_glb': bool(model.glb_file),  # Keep for display purposes, but not for dims
                'dimensions': dims,
                'width': dims.get('width'),
                'height': dims.get('height'),
                'depth': dims.get('depth'),
                'manual_dimensions': {  # Include for reference, but dims are from here
                    'width': model.width,
                    'height': model.height,
                    'length': model.length,
                    'diameter': model.diameter,
                    'radius': model.radius,
                }
            }
            dimensions.append(model_data)
            print(f"Model data prepared for {model.name}: {model_data}")
            
        except Exception as e:
            print(f"Error processing model {model.id}: {str(e)}")
            return JsonResponse({'error': f'Failed to process model {model.id}: {str(e)}'}, status=500)

    # Calculate comparisons between all pairs (unchanged, but now using DB dims)
    comparisons = []
    for i in range(len(dimensions)):
        for j in range(i+1, len(dimensions)):
            try:
                width1 = float(dimensions[i]['width'] or 0)
                height1 = float(dimensions[i]['height'] or 0)
                depth1 = float(dimensions[i]['depth'] or 0)
                
                width2 = float(dimensions[j]['width'] or 0)
                height2 = float(dimensions[j]['height'] or 0)
                depth2 = float(dimensions[j]['depth'] or 0)
                
                width_diff = abs(width1 - width2)
                height_diff = abs(height1 - height2)
                depth_diff = abs(depth1 - depth2)
                
                comparison = {
                    'model1': dimensions[i]['name'],
                    'model2': dimensions[j]['name'],
                    'width_diff': round(width_diff, 2),
                    'height_diff': round(height_diff, 2),
                    'depth_diff': round(depth_diff, 2)
                }
                comparisons.append(comparison)
            except Exception as e:
                print(f"Error comparing models {dimensions[i]['id']} and {dimensions[j]['id']}: {e}")
                continue

    print(f"Returning comparison data: {len(dimensions)} models, {len(comparisons)} comparisons")
    return JsonResponse({
        'success': True,
        'models': dimensions,
        'comparisons': comparisons
    })

def get_model_dimensions(request):
    """Get dimensions for a single Assembly3DModel from DB only"""
    model_id = request.GET.get('model_id')
    try:
        model = Assembly3DModel.objects.get(id=model_id)
    except Assembly3DModel.DoesNotExist:
        return JsonResponse({'error': 'Model not found.'}, status=404)

    # Always use DB-stored dimensions (no GLB extraction)
    return JsonResponse({
        'success': True,
        'width': model.width or "Not specified",
        'height': model.height or "Not specified",
        'length': model.length or "Not specified",
        'diameter': model.diameter or "Not specified",
        'radius': model.radius or "Not specified",
        'source': 'database',  # Updated to reflect DB source
        'has_glb': bool(model.glb_file),
        'name': model.name,
        'part_type': model.get_part_type_display(),
        'strength': model.strength,
        'unit': model.display_unit
    })

from django.shortcuts import render
from django.http import JsonResponse
from .models import Assembly3DModel  # Assuming Assembly3DModel is in your models.py; adjust import as needed

def a2(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    part_type = request.GET.get('part_type', '')  # Added part_type filtering as per requirements
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]

    # Filter by company, part_type (if provided), and model availability (GLB file exists)
    filters = {'glb_file__isnull': False}
    if company_name:
        filters['company__name'] = company_name
    if part_type:
        filters['part_type'] = part_type
    assembly_models = Assembly3DModel.objects.filter(**filters) if company_name else []

    return render(request, 'app2/a2.html', {
        'company_name': company_name,
        'part_type': part_type,  # Pass part_type to template for potential UI use
        'company_names': company_names,
        'assembly_models': assembly_models,  # Renamed from glb_models
    })

def check_same_dimensions(request):
    model1_id = request.GET.get('model1')
    model2_id = request.GET.get('model2')

    try:
        model1 = Assembly3DModel.objects.get(id=model1_id)  # Changed from GLBModel
        model2 = Assembly3DModel.objects.get(id=model2_id)  # Changed from GLBModel
    except Assembly3DModel.DoesNotExist:
        return JsonResponse({'error': 'One or both models not found.'}, status=404)

    # Check if both models have GLB files (for availability)
    if not model1.glb_file or not model2.glb_file:
        return JsonResponse({
            'error': 'One or both models do not have GLB files for dimension comparison.',
            'model1_has_glb': bool(model1.glb_file),
            'model2_has_glb': bool(model2.glb_file)
        }, status=400)

    # Use stored dimensions from Assembly3DModel instead of extracting from GLB file
    dims1 = {
        'width': model1.width,
        'height': model1.height,
        'depth': model1.depth
    }
    dims2 = {
        'width': model2.width,
        'height': model2.height,
        'depth': model2.depth
    }

    is_same = dims1 == dims2

    return JsonResponse({
        'model1_dimensions': dims1,
        'model2_dimensions': dims2,
        'is_same': is_same,
    })
    
    
from django.shortcuts import render
from django.http import JsonResponse
from .models import Assembly3DModel  # Assuming Assembly3DModel is in your models.py; adjust import as needed

def a3(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    part_type = request.GET.get('part_type', '')  # Added part_type filtering as per requirements
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]

    # Filter by company, part_type (if provided), and model availability (GLB file exists)
    filters = {'glb_file__isnull': False}
    if company_name:
        filters['company__name'] = company_name
    if part_type:
        filters['part_type'] = part_type
    assembly_models = Assembly3DModel.objects.filter(**filters) if company_name else []

    return render(request, 'app2/a3.html', {
        'company_name': company_name,
        'part_type': part_type,  # Pass part_type to template for potential UI use
        'company_names': company_names,
        'assembly_models': assembly_models,  # Renamed from glb_models
    })

def check_strength(request):
    if request.method == 'POST':
        model_ids = request.POST.getlist('model_ids[]')
        input_tension = float(request.POST.get('input_tension', 0))
        
        try:
            models = Assembly3DModel.objects.filter(id__in=model_ids)  # Changed from GLBModel
            
            # Find the minimum strength value (the weakest link)
            min_strength = min(model.strength for model in models) if models else 0
            
            # Compare input tension directly to the minimum strength
            passed = input_tension <= min_strength
            
            # Get the unit from the first model (assuming all models have same unit)
            unit = models.first().get_unit_display() if models else ""
            
            return JsonResponse({
                'passed': passed,
                'min_strength': min_strength,  # Changed from total_strength to min_strength
                'input_tension': input_tension,
                'unit': unit,
                'message': 'Part passes' if passed else 'Part fails'
            })
        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Invalid request'}, status=400)


def a4(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    return render(request,'app2/a4.html',{
        'company_name': company_name,
        'company_names': company_names
    })

def a5(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]
    return render(request,'app2/a5.html',{
        'company_name': company_name,
        'company_names': company_names
    })


from django.shortcuts import render, redirect
from .models import StuNo, MaterialOrder1,Assembly,AssemblyPart
from django.db import IntegrityError
from django.http import JsonResponse
from django.contrib import messages
from django.core.exceptions import ValidationError


def add_str(request):
    if request.method == 'POST':
        str_number = request.POST.get('str_number')
        company_name = request.session.get('company_name')  # Retrieve company from session

        if not company_name:
            return JsonResponse({'success': False, 'message': 'No company selected.'})

        company = get_object_or_404(Company, name=company_name)  # Fetch company object

        if str_number:
            try:
                # Check if the structure number already exists for this company
                if StuNo.objects.filter(str_number=str_number, company=company).exists():
                    return JsonResponse({'success': False, 'message': 'Structure number already exists for this company.'})

                # Create and associate the structure number with the company
                StuNo.objects.create(str_number=str_number, company=company)
                return JsonResponse({'success': True, 'message': 'Structure number added successfully.'})
            except Exception as e:
                return JsonResponse({'success': False, 'message': 'Error adding structure number.'})
        else:
            return JsonResponse({'success': False, 'message': 'No structure number provided.'})
    
    return redirect('get_material')

from django.template.defaultfilters import filesizeformat

def add_material(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)
    
    # Get unique assemblies with files
    all_assemblies = Assembly.objects.filter(company=company).exclude(assembly_file__exact='')
    unique_assemblies = {}
    for assembly in all_assemblies:
        if assembly.assembly_file.name not in unique_assemblies:
            unique_assemblies[assembly.assembly_file.name] = assembly
    existing_assemblies = list(unique_assemblies.values())
    
    assemblies_data = AssemblyData.objects.filter(company=company)

    if request.method == 'POST':
        use_existing_assembly = request.POST.get('use_existing_assembly') == 'yes'
        assembly_data_id = request.POST.get('assembly_data')  # Get selected AssemblyData

        if use_existing_assembly:
            existing_assembly_id = request.POST.get('existing_assembly')
            if not existing_assembly_id:
                error_message = "Please select an existing assembly file."
                return render_with_error(request, company, existing_assemblies, error_message, assemblies_data)
                
            assembly = get_object_or_404(Assembly, assembly_idd=existing_assembly_id, company=company)
            str_numbers = request.POST.getlist('str_number')

            # Get new values from the form
            new_assembly_category = request.POST.get('assembly_category')  # Get from form
            new_dw_no = request.POST.get('dwg_no')  # Required field
            new_type_description = request.POST.get('description')  # Required field
            new_total = request.POST.get('total')  # Required field

            # Validate that all required fields are provided
            if not new_assembly_category or not new_dw_no or not new_type_description or not new_total:
                error_message = "All fields are required."
                return render_with_error(request, company, existing_assemblies, error_message, assemblies_data)

            try:
                # Create new assembly with new values
                new_assembly = Assembly.objects.create(
                    assembly_category=new_assembly_category,  # Use the new category from the form
                    dwg_no=new_dw_no,
                    type_description=new_type_description,
                    total=int(new_total),  # Ensure total is an integer
                    company=company,
                    assembly_file=assembly.assembly_file,  # Reference the existing file
                    assembly_data_id=assembly_data_id  # Set the AssemblyData relation
                )
                new_assembly.str_numbers.set(str_numbers)
                return redirect('get_material')
            except IntegrityError:
                error_message = "An error occurred while creating the assembly. Please ensure all fields are correct."
                return render_with_error(request, company, existing_assemblies, error_message, assemblies_data)
        else:
            # Handle the case for creating a new assembly without using existing
            assembly_category = request.POST.get('assembly_category')
            dwg_no = request.POST.get('dwg_no')
            description = request.POST.get('description')
            total = request.POST.get('total')
            assembly_file = request.FILES.get('assembly_file')

            # Validate that all required fields are provided
            if not assembly_category or not dwg_no or not description or not total:
                error_message = "All fields are required."
                return render_with_error(request, company, existing_assemblies, error_message, assemblies_data)  # FIXED HERE

            # Validate file if provided
            if assembly_file:
                # Check if file with same name already exists
                if any(assembly_file.name == a.assembly_file.name for a in existing_assemblies):
                    error_message = f"A file with the name '{assembly_file.name}' already exists."
                    return render_with_error(request, company, existing_assemblies, error_message, assemblies_data)  # FIXED HERE
                    
                # Validate file type
                valid_extensions = ['.pdf', '.xlsx', '.xls']
                ext = os.path.splitext(assembly_file.name)[1].lower()
                if ext not in valid_extensions:
                    error_message = f"Invalid file type ({ext}). Only PDF and Excel files are allowed."
                    return render_with_error(request, company, existing_assemblies, error_message, assemblies_data)  # FIXED HERE
                
                # Validate file size
                if assembly_file.size > 10 * 1024 * 1024:
                    error_message = f"File too large ({filesizeformat(assembly_file.size)}). Maximum size is 10MB."
                    return render_with_error(request, company, existing_assemblies, error_message, assemblies_data)  # FIXED HERE

            total = int(total) if total and total.isdigit() else 0
            str_numbers = request.POST.getlist('str_number')

            # Check for duplicate assembly (only when creating new)
            if not use_existing_assembly and Assembly.objects.filter(
                company=company,
                assembly_category=assembly_category,
                dwg_no=dwg_no,
                type_description=description,
                assembly_file__isnull=not bool(assembly_file)
            ).exists():
                error_message = "An assembly with these details already exists."
                return render_with_error(request, company, existing_assemblies, error_message, assemblies_data)  # FIXED HERE

            try:
                assembly = Assembly.objects.create(
                    assembly_category=assembly_category,
                    dwg_no=dwg_no,
                    type_description=description,
                    total=total,
                    company=company,
                    assembly_file=assembly_file,
                    assembly_data_id=assembly_data_id  # Set the AssemblyData relation
                )
                assembly.str_numbers.set(str_numbers)
                return redirect('get_material')
            except IntegrityError:
                error_message = "An error occurred. Please try again."
                return render_with_error(request, company, existing_assemblies, error_message, assemblies_data)  # FIXED HERE

    stu_numbers = StuNo.objects.filter(company=company)
    return render(request, 'app2/add_material.html', {
        'stu_numbers': stu_numbers,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
        'existing_assemblies': existing_assemblies,
        'assemblies_data': assemblies_data,  # Add to context
    })

def render_with_error(request, company, existing_assemblies, error_message, assemblies_data):
    stu_numbers = StuNo.objects.filter(company=company)
    return render(
        request, 'app2/add_material.html',
        {
            'error_message': error_message,
            'stu_numbers': stu_numbers,
            'company_name': company.name,
            'company_names': [(c.name, c.name) for c in Company.objects.all()],
            'existing_assemblies': existing_assemblies,
            'assemblies_data': assemblies_data,  # Add to context
        }
    )



from django.shortcuts import render, get_object_or_404

def get_material(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    assemblies = Assembly.objects.filter(company=company)
    assembly_data = [{
        'assembly': a,
        'related_str_no': a.str_numbers.all(),
        'has_file': bool(a.assembly_file)  # Add this field
    } for a in assemblies]

    return render(request, 'app2/get_material.html', {
        'assembly_data': assembly_data,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })
    
    
# views.py
import os
import pandas as pd
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, render
from django.contrib import messages

def view_assembly_file(request, pk):
    assembly = get_object_or_404(Assembly, pk=pk)

    if not assembly.assembly_file:
        raise Http404("No file attached")

    file_path = assembly.assembly_file.path

    if not os.path.exists(file_path):
        raise Http404("File not found")

    extension = os.path.splitext(file_path)[1].lower()

    try:
        # PDF → open in browser
        if extension == '.pdf':
            return FileResponse(
                open(file_path, 'rb'),
                content_type='application/pdf'
            )

        # CSV / Excel → render as table
        elif extension in ['.csv', '.xlsx', '.xls']:
            df = pd.read_csv(file_path) if extension == '.csv' else pd.read_excel(file_path)
            html_table = df.to_html(
                classes='data-table',
                index=False,
                escape=False
            )
            return render(request, 'app2/assembly_file_display.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': assembly.assembly_file.name,
                'title': f"Assembly {assembly.assembly_idd}"
            })

        # Text files
        elif extension == '.txt':
            with open(file_path, 'r') as f:
                content = f.read()
            return render(request, 'app2/assembly_file_display.html', {
                'content': content,
                'file_type': 'text',
                'file_name': assembly.assembly_file.name,
                'title': f"Assembly {assembly.assembly_idd}"
            })

        # Fallback → download
        return FileResponse(open(file_path, 'rb'), as_attachment=True)

    except Exception as e:
        messages.error(request, f"Error viewing file: {str(e)}")
        return redirect('get_material')


def edit_material(request, pk):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)
    assembly = get_object_or_404(Assembly, assembly_idd=pk, company=company)
    
    # Get unique existing assemblies excluding current one
    all_assemblies = Assembly.objects.filter(company=company).exclude(assembly_file__exact='').exclude(pk=assembly.pk)
    unique_assemblies = {}
    for a in all_assemblies:
        if a.assembly_file.name not in unique_assemblies:
            unique_assemblies[a.assembly_file.name] = a
    existing_assemblies = list(unique_assemblies.values())
    
    assemblies_data = AssemblyData.objects.filter(company=company)

    if request.method == 'POST':
        use_existing_file = request.POST.get('use_existing_file') == 'yes'
        assembly.assembly_data_id = request.POST.get('assembly_data')  # Update AssemblyData relation

        
        if use_existing_file:
            existing_assembly_id = request.POST.get('existing_assembly')
            if existing_assembly_id:
                existing_assembly = get_object_or_404(Assembly, assembly_idd=existing_assembly_id, company=company)
                
                # Don't delete the old file if it's the same as the new one
                if assembly.assembly_file.name != existing_assembly.assembly_file.name:
                    if assembly.assembly_file:
                        assembly.assembly_file.delete()
                
                # Reference the existing file without creating a copy
                assembly.assembly_file = existing_assembly.assembly_file.name
                # Prevent future deletion
                assembly.assembly_file.storage.delete = lambda name: None

        else:
            new_file = request.FILES.get('assembly_file')
            if new_file:
                # Check if file with same name already exists
                if any(new_file.name == a.assembly_file.name for a in existing_assemblies):
                    error_message = f"A file with the name '{new_file.name}' already exists."
                    return render_with_edit_error(request, company, assembly, existing_assemblies, error_message,assemblies_data)
                
                # Validate file type
                valid_extensions = ['.pdf', '.xlsx', '.xls']
                ext = os.path.splitext(new_file.name)[1].lower()
                if ext not in valid_extensions:
                    error_message = f"Invalid file type ({ext}). Only PDF and Excel files are allowed."
                    return render_with_edit_error(request, company, assembly, existing_assemblies, error_message,assemblies_data)
                
                # Validate file size
                if new_file.size > 10 * 1024 * 1024:
                    error_message = f"File too large ({filesizeformat(new_file.size)}). Maximum size is 10MB."
                    return render_with_edit_error(request, company, assembly, existing_assemblies, error_message,assemblies_data)
                
                # Delete old file if it exists
                if assembly.assembly_file:
                    assembly.assembly_file.delete()
                assembly.assembly_file = new_file

        # Update other fields
        assembly.assembly_category = request.POST.get('assembly_category', assembly.assembly_category)
        assembly.dwg_no = request.POST.get('dwg_no', assembly.dwg_no)
        assembly.type_description = request.POST.get('type_description', assembly.type_description)
        
        total = request.POST.get('total')
        assembly.total = int(total) if total and total.isdigit() else assembly.total
        
        str_number_ids = request.POST.getlist('str_number')

        try:
            assembly.save()
            str_number_ids = list(map(int, str_number_ids))
            assembly.str_numbers.set(str_number_ids)
            return redirect('get_material')
        except IntegrityError:
            error_message = "An error occurred while saving the assembly."
            return render_with_edit_error(request, company, assembly, existing_assemblies, error_message,assemblies_data)

    stu_numbers = StuNo.objects.all()
    return render(request, 'app2/edit_material.html', {
        'assembly': assembly,
        'stu_numbers': stu_numbers,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
        'existing_assemblies': existing_assemblies,
        'assemblies_data': assemblies_data,  # Add to context

    })
    
    
def render_with_edit_error(request, company, assembly, existing_assemblies, error_message,assemblies_data):
    stu_numbers = StuNo.objects.all()
    return render(request, 'app2/edit_material.html', {
        'assembly': assembly,
        'stu_numbers': stu_numbers,
        'company_name': company.name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
        'existing_assemblies': existing_assemblies,
        'assemblies_data': assemblies_data,  # Add to context
        'error_message': error_message
    })


    
def delete_material(request, pk):
    # Fetch the assembly to delete
    assembly = get_object_or_404(Assembly, pk=pk)

    # Delete the assembly
    assembly.delete()

    return redirect('get_material')  # Redirect to the list page





from django.shortcuts import render, redirect
from django.db import IntegrityError
from .models import MaterialOrder1, StuNo

def edit_assembly_part(request, part_id):
    # Get the selected company from session
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    # Get the assembly part, ensuring it belongs to the selected company's assembly
    assembly_part = get_object_or_404(AssemblyPart, id=part_id, assembly__company=company)
    
    # Use the same catalog logic as add_assembly_part
    general_parts = set(GeneralCatalog.objects.filter(company=company).values_list('part_no', flat=True))
    cutsheet_parts = set(CutsheetCatalog.objects.filter(company=company).values_list('part_no', flat=True))
    catalog_parts = sorted(list(general_parts | cutsheet_parts))

    if request.method == 'POST':
        action = request.POST.get('action')
        use_existing = request.POST.get('use_existing') == 'yes'
        selected_part_no = request.POST.get('selected_part_no')
        part_number = request.POST.get('part_number')
        part_description = request.POST.get('part_description')
        count = int(request.POST.get('count', 0)) if request.POST.get('count', '').isdigit() else 0
        item = request.POST.get('item')

        unit = request.POST.get('unit')
        if unit == 'CUSTOM':
            custom_unit = request.POST.get('custom_unit', '').strip()
            unit = custom_unit if custom_unit else 'CUSTOM'

        qty = int(request.POST.get('qty', 0)) if request.POST.get('qty', '').isdigit() else 0
        no_of_assemblies = int(request.POST.get('no_of_assemblies', 0)) if request.POST.get('no_of_assemblies', '').isdigit() else 0
        assembly_total = qty * no_of_assemblies

        catalog_entry = None
        cutsheet_auto_populated = False
        cutsheet_file = None

        # Handle catalog selection logic (same as add form)
        if use_existing and selected_part_no:
            part_number = selected_part_no  # Set part_number from selection
            
            # Auto-populate cutsheet and description from catalog
            general_entry = GeneralCatalog.objects.filter(company=company, part_no=selected_part_no).first()
            cutsheet_entry = CutsheetCatalog.objects.filter(company=company, part_no=selected_part_no).first()
            hardware_entry = Hardware.objects.filter(company=company, hardware_no=selected_part_no).first()
            assembly_part_entry = AssemblyPart.objects.filter(company=company, part_number=selected_part_no).first()
            
            # Priority: AssemblyPart > GeneralCatalog > CutsheetCatalog > Hardware
            if assembly_part_entry and assembly_part_entry.part_description:
                part_description = assembly_part_entry.part_description
                if assembly_part_entry.cutsheet:
                    try:
                        # Get the original file name and extension
                        original_name = os.path.basename(assembly_part_entry.cutsheet.name)
                        with open(assembly_part_entry.cutsheet.path, 'rb') as f:
                            file_content = f.read()
                        cutsheet_file = ContentFile(file_content, name=original_name)  # Keep original name
                        cutsheet_auto_populated = True
                    except Exception as e:
                        messages.error(request, f"Error reading file from Assembly Part: {str(e)}")

            elif general_entry:
                if general_entry.file:
                    try:
                        # Get the original file name and extension
                        original_name = os.path.basename(general_entry.file.name)
                        with open(general_entry.file.path, 'rb') as f:
                            file_content = f.read()
                        cutsheet_file = ContentFile(file_content, name=original_name)  # Keep original name
                        cutsheet_auto_populated = True
                    except Exception as e:
                        messages.error(request, f"Error reading file from General Catalog: {str(e)}")
                part_description = general_entry.description or general_entry.name or part_description
            elif cutsheet_entry:
                if cutsheet_entry.file:
                    try:
                        # Get the original file name and extension
                        original_name = os.path.basename(cutsheet_entry.file.name)
                        with open(cutsheet_entry.file.path, 'rb') as f:
                            file_content = f.read()
                        cutsheet_file = ContentFile(file_content, name=original_name)  # Keep original name
                        cutsheet_auto_populated = True
                    except Exception as e:
                        messages.error(request, f"Error reading file from Cutsheet Catalog: {str(e)}")
                part_description = cutsheet_entry.name or part_description
            elif hardware_entry:
                if hardware_entry.file:
                    try:
                        # Get the original file name and extension
                        original_name = os.path.basename(hardware_entry.file.name)
                        with open(hardware_entry.file.path, 'rb') as f:
                            file_content = f.read()
                        cutsheet_file = ContentFile(file_content, name=original_name)  # Keep original name
                        cutsheet_auto_populated = True
                    except Exception as e:
                        messages.error(request, f"Error reading file from Hardware: {str(e)}")
                part_description = hardware_entry.name or part_description
            else:
                messages.warning(request, f"No cutsheet file found for part {selected_part_no} in catalogs.")

        # Update assembly part
        assembly_part.part_number = part_number
        assembly_part.catalog_entry = catalog_entry
        assembly_part.part_description = part_description
        assembly_part.count = count
        assembly_part.item = item
        assembly_part.unit = unit
        assembly_part.qty = qty
        assembly_part.no_of_assemblies = no_of_assemblies
        assembly_part.assembly_total = assembly_total

        # Handle cutsheet upload
        uploaded_cutsheet = request.FILES.get('cutsheet')
        
        if cutsheet_auto_populated and cutsheet_file:
            # Save the auto-populated cutsheet with original name
            assembly_part.cutsheet.save(cutsheet_file.name, cutsheet_file, save=True)
            messages.success(request, f"Cutsheet auto-populated from catalog for part {part_number}")
        elif uploaded_cutsheet:
            assembly_part.cutsheet = uploaded_cutsheet
            assembly_part.save()
            if not assembly_part.save_cutsheet_to_catalog(uploaded_cutsheet):
                messages.warning(request, "Cutsheet was saved but could not be added to catalog")
        elif not cutsheet_auto_populated and not assembly_part.cutsheet:
            if not assembly_part.fetch_and_save_cutsheets():
                messages.info(request, "No cutsheet found in catalog for this part number")

        try:
            assembly_part.save()
            request.session['highlighted_id'] = assembly_part.assembly.assembly_idd
            return redirect('tab2')
        except IntegrityError:
            error_message = "An error occurred while saving the part."
            return render(request, 'app2/edit_assembly_part.html', {
                'assembly_part': assembly_part,
                'company_name': company_name,
                'catalog_parts': catalog_parts,
                'error_message': error_message
            })

    return render(request, 'app2/edit_assembly_part.html', {
        'assembly_part': assembly_part,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
        'catalog_parts': catalog_parts
    })


from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import IntegrityError
from .models import Assembly, AssemblyPart, PartCatalog, GeneralCatalog, CutsheetCatalog, Company
from django.core.files.base import ContentFile
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
import os
from django.conf import settings
from django.core.files import File

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db import IntegrityError
from django.core.exceptions import ValidationError
from .models import Assembly, AssemblyPart, GeneralCatalog, CutsheetCatalog, Company
from django.core.files.base import ContentFile
from io import BytesIO
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Table, TableStyle
from reportlab.lib import colors
import os
from django.conf import settings
from django.core.files import File

def generate_assembly_part_pdf(assembly_part):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    
    elements = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        alignment=1,
        spaceAfter=20
    )
    elements.append(Paragraph(f"Assembly Part: {assembly_part.part_number}", title_style))
    
    # Part details
    data = [
        ["Part Number:", assembly_part.part_number],
        ["Description:", assembly_part.part_description],
        ["Count:", str(assembly_part.count)],
        ["Item:", assembly_part.item or "-"],
        ["Unit:", assembly_part.unit],
        ["Quantity:", str(assembly_part.qty)],
        ["No. of Assemblies:", str(assembly_part.no_of_assemblies)],
        ["Assembly Total:", str(assembly_part.assembly_total)],
    ]
    
    table = Table(data, colWidths=[150, 350])
    table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    
    elements.append(table)
    doc.build(elements)
    
    pdf = buffer.getvalue()
    buffer.close()
    return pdf

def view_assembly_cutsheet(request, pk):
    """View Assembly Part cutsheet file (PDF, Excel, CSV) in browser."""
    assembly_part = get_object_or_404(AssemblyPart, pk=pk)
    
    if not assembly_part.cutsheet:
        raise Http404("No cutsheet file found")
    
    file_path = assembly_part.cutsheet.path
    
    if not os.path.exists(file_path):
        raise Http404("File not found")
    
    extension = os.path.splitext(file_path)[1].lower()
    
    try:
        # PDF - direct view (existing behavior)
        if extension == '.pdf':
            mime_type = 'application/pdf'
            return FileResponse(open(file_path, 'rb'), content_type=mime_type)
        
        # Text files - display with styling
        elif extension == '.txt':
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            return render(request, 'app2/catalog_file_display1.html', {
                'content': content,
                'file_type': 'text',
                'file_name': assembly_part.cutsheet.name,
                'title': f"Assembly Part: {assembly_part.part_number}"
            })
        
        # CSV/Excel - display as HTML table (similar to General Catalog)
        elif extension in ['.csv', '.xlsx', '.xls']:
            # Read the file with pandas
            try:
                if extension == '.csv':
                    df = pd.read_csv(file_path)
                else:
                    df = pd.read_excel(file_path)
                
                # Convert to HTML table
                html_table = df.to_html(classes='data-table', index=False, escape=False)
                
                return render(request, 'app2/catalog_file_display1.html', {
                    'content': html_table,
                    'file_type': 'table',
                    'file_name': assembly_part.cutsheet.name,
                    'title': f"Assembly Part: {assembly_part.part_number}"
                })
            except Exception as e:
                # If pandas can't read it, try to download it instead
                messages.warning(request, f"Could not display file as table: {str(e)}")
                return FileResponse(open(file_path, 'rb'), as_attachment=True)
        
        # Fallback - download for unsupported types
        else:
            return FileResponse(open(file_path, 'rb'), as_attachment=True)
    
    except Exception as e:
        # Fallback to download if there's an error displaying
        return FileResponse(open(file_path, 'rb'), as_attachment=True)


def add_assembly_part(request, assembly_idd):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)
    assembly = get_object_or_404(Assembly, assembly_idd=assembly_idd, company=company)
    
    # Query unique part_no from both catalogs for the company
    general_parts = set(GeneralCatalog.objects.filter(company=company).values_list('part_no', flat=True))
    cutsheet_parts = set(CutsheetCatalog.objects.filter(company=company).values_list('part_no', flat=True))
    catalog_parts = sorted(list(general_parts | cutsheet_parts))  # Unique part numbers from both

    if request.method == 'POST':
        action = request.POST.get('action')
        use_existing = request.POST.get('use_existing') == 'yes'
        selected_part_no = request.POST.get('selected_part_no')  # New field for selected catalog part
        part_number = request.POST.get('part_number', '').strip()
        part_description = request.POST.get('part_description', '').strip()
        count = int(request.POST.get('count', 0)) if request.POST.get('count', '').isdigit() else 0
        item = request.POST.get('item', '').strip()

        # Handle unit (including custom)
        unit = request.POST.get('unit')
        if unit == 'CUSTOM':
            custom_unit = request.POST.get('custom_unit', '').strip()
            unit = custom_unit if custom_unit else 'CUSTOM'

        # Initialize variables
        catalog_entry = None  # Not used for new logic, but kept for compatibility
        save_to_catalog = False
        cutsheet_auto_populated = False
        cutsheet_file = None

        # Handle catalog selection logic
        if use_existing and selected_part_no:
            part_number = selected_part_no  # Set part_number from selection
            
            # Auto-populate cutsheet and description from catalog
            general_entry = GeneralCatalog.objects.filter(company=company, part_no=selected_part_no).first()
            cutsheet_entry = CutsheetCatalog.objects.filter(company=company, part_no=selected_part_no).first()
            hardware_entry = Hardware.objects.filter(company=company, hardware_no=selected_part_no).first()
            assembly_part_entry = AssemblyPart.objects.filter(company=company, part_number=selected_part_no).first()
            
            # Priority: AssemblyPart > GeneralCatalog > CutsheetCatalog > Hardware
            if assembly_part_entry and assembly_part_entry.part_description:
                part_description = assembly_part_entry.part_description
                if assembly_part_entry.cutsheet:
                    try:
                        # Get the original file name and extension
                        original_name = os.path.basename(assembly_part_entry.cutsheet.name)
                        with open(assembly_part_entry.cutsheet.path, 'rb') as f:
                            file_content = f.read()
                        cutsheet_file = ContentFile(file_content, name=original_name)  # Keep original name
                        cutsheet_auto_populated = True
                    except Exception as e:
                        messages.error(request, f"Error reading file from Assembly Part: {str(e)}")
            elif general_entry:
                if general_entry.file:
                    try:
                        # Get the original file name and extension
                        original_name = os.path.basename(general_entry.file.name)
                        with open(general_entry.file.path, 'rb') as f:
                            file_content = f.read()
                        cutsheet_file = ContentFile(file_content, name=original_name)  # Keep original name
                        cutsheet_auto_populated = True
                    except Exception as e:
                        messages.error(request, f"Error reading file from General Catalog: {str(e)}")
                part_description = general_entry.description or general_entry.name or part_description
            elif cutsheet_entry:
                if cutsheet_entry.file:
                    try:
                        # Get the original file name and extension
                        original_name = os.path.basename(cutsheet_entry.file.name)
                        with open(cutsheet_entry.file.path, 'rb') as f:
                            file_content = f.read()
                        cutsheet_file = ContentFile(file_content, name=original_name)  # Keep original name
                        cutsheet_auto_populated = True
                    except Exception as e:
                        messages.error(request, f"Error reading file from Cutsheet Catalog: {str(e)}")
                part_description = cutsheet_entry.name or part_description
            elif hardware_entry:
                if hardware_entry.file:
                    try:
                        # Get the original file name and extension
                        original_name = os.path.basename(hardware_entry.file.name)
                        with open(hardware_entry.file.path, 'rb') as f:
                            file_content = f.read()
                        cutsheet_file = ContentFile(file_content, name=original_name)  # Keep original name
                        cutsheet_auto_populated = True
                    except Exception as e:
                        messages.error(request, f"Error reading file from Hardware: {str(e)}")
                part_description = hardware_entry.name or part_description
            else:
                messages.warning(request, f"No cutsheet file found for part {selected_part_no} in catalogs. You can upload manually.")

        elif action == 'save_and_add':
            if not part_number:
                messages.error(request, "Part number is required when not using existing catalog")
                return render(request, 'app2/add_assembly_part.html', {
                    'assembly': assembly,
                    'total': assembly.total,
                    'company_name': company_name,
                    'company_names': [(c.name, c.name) for c in Company.objects.all()],
                    'catalog_parts': catalog_parts,
                })
            
            # Only create new catalog entry if we're saving to catalog (existing logic)
            if request.POST.get('catalog_type'):
                save_to_catalog = True

        # Create the assembly part
        try:
            assembly_part = AssemblyPart(
                assembly=assembly,
                company=company,
                part_number=part_number,
                part_description=part_description,
                count=count,
                item=item,
                unit=unit,
                qty=int(request.POST.get('qty', 0)),
                no_of_assemblies=int(request.POST.get('no_of_assemblies', 0)),
                assembly_total=int(request.POST.get('qty', 0)) * int(request.POST.get('no_of_assemblies', 0)),
                catalog_entry=catalog_entry if action == 'save_and_add' else None
            )
            
            print(f"DEBUG: Attempting to save AssemblyPart with unit='{unit}', custom_unit='{request.POST.get('custom_unit', '')}', part_number='{part_number}'")
            
            assembly_part.full_clean()  # Validate model fields
            print("DEBUG: full_clean() passed. Saving AssemblyPart...")
            assembly_part.save()

            # Handle cutsheet - store it temporarily for catalog saving
            uploaded_cutsheet = request.FILES.get('cutsheet')
            cutsheet_to_save_to_catalog = None
            
            if cutsheet_auto_populated and cutsheet_file:
                # Save the auto-populated cutsheet with original name
                assembly_part.cutsheet.save(cutsheet_file.name, cutsheet_file, save=True)
                cutsheet_to_save_to_catalog = cutsheet_file
                messages.success(request, f"Cutsheet auto-populated from catalog for part {part_number}")
            elif uploaded_cutsheet:
                # Manual upload
                assembly_part.cutsheet = uploaded_cutsheet
                assembly_part.save()
                cutsheet_to_save_to_catalog = uploaded_cutsheet
                if not assembly_part.save_cutsheet_to_catalog(uploaded_cutsheet):
                    messages.warning(request, "Cutsheet saved but could not be copied to catalog folder")
            elif not cutsheet_auto_populated:
                # Try to fetch from catalog if no file was uploaded and not auto-populated
                if not assembly_part.fetch_and_save_cutsheets():
                    messages.info(request, "No cutsheet found in catalog for this part number")

            # Save to General/Cutsheet Catalog if requested (now works for both new and existing parts)
            if request.POST.get('catalog_type'):
                catalog_type = request.POST['catalog_type']
                try:
                    # Get the file to save to catalog - prioritize the actual file over generated PDF
                    file_to_save = None
                    
                    if cutsheet_to_save_to_catalog:
                        # Use the actual uploaded/auto-populated file
                        file_to_save = cutsheet_to_save_to_catalog
                    elif assembly_part.cutsheet:
                        # Use the file from assembly part
                        try:
                            with open(assembly_part.cutsheet.path, 'rb') as f:
                                file_content = f.read()
                            # Preserve original file extension
                            original_name = os.path.basename(assembly_part.cutsheet.name)
                            file_to_save = ContentFile(file_content, name=original_name)
                        except Exception as e:
                            messages.warning(request, f"Could not read assembly part cutsheet: {str(e)}")
                    if not file_to_save:
                        # Fallback: generate PDF only if no file exists
                        messages.info(request, "No file found, generating PDF from part details")
                        pdf_content = generate_assembly_part_pdf(assembly_part)
                        file_to_save = ContentFile(pdf_content, name=f"{part_number}.pdf")
                    
                    # Save to the appropriate catalog
                    if catalog_type == 'general':
                        # Check if entry already exists
                        existing = GeneralCatalog.objects.filter(part_no=part_number, company=company).first()
                        if existing:
                            existing.file = file_to_save
                            existing.name = part_description[:255]
                            existing.description = part_description
                            existing.manufacturer = ""
                            existing.uom = assembly_part.unit
                            existing.file_type = os.path.splitext(file_to_save.name)[1].lower().replace('.', '')
                            existing.save()
                            messages.success(request, "Updated existing General Catalog entry with original file")
                        else:
                            GeneralCatalog.objects.create(
                                part_no=part_number,
                                name=part_description[:255],
                                description=part_description,
                                manufacturer="",
                                uom=assembly_part.unit,
                                file=file_to_save,
                                file_type=os.path.splitext(file_to_save.name)[1].lower().replace('.', ''),
                                company=company
                            )
                            messages.success(request, "Part saved to General Catalog with original file")
                    elif catalog_type == 'cutsheet':
                        # Check if entry already exists
                        existing = CutsheetCatalog.objects.filter(part_no=part_number, company=company).first()
                        if existing:
                            existing.file = file_to_save
                            existing.name = part_description[:255]
                            existing.drawing_no = part_number
                            existing.file_type = os.path.splitext(file_to_save.name)[1].lower().replace('.', '')
                            existing.save()
                            messages.success(request, "Updated existing Cutsheet Catalog entry with original file")
                        else:
                            CutsheetCatalog.objects.create(
                                part_no=part_number,
                                name=part_description[:255],
                                drawing_no=part_number,
                                file=file_to_save,
                                file_type=os.path.splitext(file_to_save.name)[1].lower().replace('.', ''),
                                company=company
                            )
                            messages.success(request, "Part saved to Cutsheet Catalog with original file")
                except Exception as e:
                    messages.error(request, f"Failed to save to catalog: {str(e)}")

            request.session['highlighted_id'] = str(assembly.assembly_idd)
            return redirect('tab2')

        except ValidationError as e:
            print(f"DEBUG: ValidationError caught: {e.messages}")
            messages.error(request, f"Validation error: {', '.join(e.messages)}")
            # Pass POST data back to re-populate form fields on error
            context = {
                'assembly': assembly,
                'total': assembly.total,
                'company_name': company_name,
                'company_names': [(c.name, c.name) for c in Company.objects.all()],
                'catalog_parts': catalog_parts,
                # Add these to preserve form state
                'form_data': request.POST,  # Pass all POST data for re-population
            }
            return render(request, 'app2/add_assembly_part.html', context)
        except IntegrityError as e:
            print(f"DEBUG: IntegrityError caught: {str(e)}")
            messages.error(request, f"Database error: {str(e)}")
            # Same context update here
            context = {
                'assembly': assembly,
                'total': assembly.total,
                'company_name': company_name,
                'company_names': [(c.name, c.name) for c in Company.objects.all()],
                'catalog_parts': catalog_parts,
                'form_data': request.POST,
            }
            return render(request, 'app2/add_assembly_part.html', context)

    return render(request, 'app2/add_assembly_part.html', {
        'assembly': assembly,
        'total': assembly.total,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
        'catalog_parts': catalog_parts,
    })
    
    
@csrf_exempt  # Add this decorator
def get_part_description(request):
    """AJAX endpoint to fetch part description based on selected part number"""
    part_no = request.GET.get('part_no', '').strip()
    company_name = request.session.get('company_name')
    
    print(f"DEBUG: Fetching description for part_no={part_no}, company={company_name}")
    
    if not part_no or not company_name:
        return JsonResponse({'description': '', 'error': 'Missing part_no or company'})
    
    try:
        company = Company.objects.get(name=company_name)
        
        # Check AssemblyPart first
        assembly_part = AssemblyPart.objects.filter(
            company=company, 
            part_number=part_no
        ).first()
        if assembly_part and assembly_part.part_description:
            return JsonResponse({'description': assembly_part.part_description, 'source': 'AssemblyPart'})
        
        # Check GeneralCatalog
        general_entry = GeneralCatalog.objects.filter(
            company=company, 
            part_no=part_no
        ).first()
        if general_entry:
            description = general_entry.description or general_entry.name
            return JsonResponse({'description': description, 'source': 'GeneralCatalog'})
        
        # Check CutsheetCatalog
        cutsheet_entry = CutsheetCatalog.objects.filter(
            company=company, 
            part_no=part_no
        ).first()
        if cutsheet_entry:
            return JsonResponse({'description': cutsheet_entry.name, 'source': 'CutsheetCatalog'})
        
        # Check Hardware
        hardware_entry = Hardware.objects.filter(
            company=company, 
            hardware_no=part_no
        ).first()
        if hardware_entry:
            return JsonResponse({'description': hardware_entry.name, 'source': 'Hardware'})
        
        return JsonResponse({'description': '', 'source': 'none'})
        
    except Company.DoesNotExist:
        return JsonResponse({'description': '', 'error': 'Company not found'})
    except Exception as e:
        return JsonResponse({'description': '', 'error': str(e)})
    
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

# @require_http_methods(["GET"])
# def get_part_description(request):
#     """AJAX endpoint to fetch part description based on selected part number"""
#     part_no = request.GET.get('part_no', '').strip()
#     company_name = request.session.get('company_name')
    
#     print(f"DEBUG: Fetching description for part_no={part_no}, company={company_name}")  # Debug line
    
#     if not part_no or not company_name:
#         return JsonResponse({'description': '', 'error': 'Missing part_no or company'})
    
#     try:
#         company = Company.objects.get(name=company_name)
        
#         # Check AssemblyPart first (most specific)
#         assembly_part = AssemblyPart.objects.filter(
#             company=company, 
#             part_number=part_no
#         ).first()
#         if assembly_part and assembly_part.part_description:
#             print(f"DEBUG: Found in AssemblyPart: {assembly_part.part_description[:50]}")
#             return JsonResponse({'description': assembly_part.part_description, 'source': 'AssemblyPart'})
        
#         # Check GeneralCatalog
#         general_entry = GeneralCatalog.objects.filter(
#             company=company, 
#             part_no=part_no
#         ).first()
#         if general_entry:
#             description = general_entry.description or general_entry.name
#             print(f"DEBUG: Found in GeneralCatalog: {description[:50]}")
#             return JsonResponse({'description': description, 'source': 'GeneralCatalog'})
        
#         # Check CutsheetCatalog
#         cutsheet_entry = CutsheetCatalog.objects.filter(
#             company=company, 
#             part_no=part_no
#         ).first()
#         if cutsheet_entry:
#             print(f"DEBUG: Found in CutsheetCatalog: {cutsheet_entry.name[:50]}")
#             return JsonResponse({'description': cutsheet_entry.name, 'source': 'CutsheetCatalog'})
        
#         # Check Hardware
#         hardware_entry = Hardware.objects.filter(
#             company=company, 
#             hardware_no=part_no
#         ).first()
#         if hardware_entry:
#             print(f"DEBUG: Found in Hardware: {hardware_entry.name[:50]}")
#             return JsonResponse({'description': hardware_entry.name, 'source': 'Hardware'})
        
#         print(f"DEBUG: No description found for part_no={part_no}")
#         return JsonResponse({'description': '', 'source': 'none'})
        
#     except Company.DoesNotExist:
#         print(f"DEBUG: Company not found: {company_name}")
#         return JsonResponse({'description': '', 'error': 'Company not found'})
#     except Exception as e:
#         print(f"DEBUG: Error - {str(e)}")
#         return JsonResponse({'description': '', 'error': str(e)})
    
    
def clear_highlight(request, assembly_idd):
    request.session.pop('highlighted_id', None)  # Clear the highlight session
    return redirect('tab2')

from django.shortcuts import render, redirect
from .forms import AssemblyForm
from .models import AssemblyData,SelectedHardware
from django.core.files.base import ContentFile
import base64
from .forms import *

def add_3d_model(request):
    """View to add new 3D model assembly"""
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name) if company_name else None
    
    if request.method == 'POST':
        form = Assembly3DModelForm(request.POST, request.FILES, company=company)
        if form.is_valid():
            assembly_3d_model = form.save()
            
            # Optionally create or update SelectedHardware entry
            hardware, created = SelectedHardware.objects.get_or_create(
                name=assembly_3d_model.name,
                defaults={
                    'part_type': assembly_3d_model.part_type,
                    'assembly_3d_model': assembly_3d_model
                }
            )
            
            if not created:
                hardware.assembly_3d_model = assembly_3d_model
                hardware.save()
            
            messages.success(request, '3D model added successfully!')
            return redirect('c1')
        else:
            # Show specific error message for duplicates
            duplicate_error = any(
                'already exists' in str(error) 
                for field_errors in form.errors.values() 
                for error in field_errors
            )
            if duplicate_error:
                messages.error(request, 'A 3D model with this name and part type combination already exists. Please use different values.')
            else:
                messages.error(request, 'Please correct the errors below.')
    else:
        form = Assembly3DModelForm(company=company)
    
    return render(request, 'app2/add_3d_model.html', {
        'form': form,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })

def get_3d_models_by_type(request):
    """API endpoint to get 3D models by part type for current company"""
    company_name = request.session.get('company_name')
    part_type = request.GET.get('part_type')
    
    if not company_name or not part_type:
        return JsonResponse({'success': False, 'error': 'Missing parameters'})
    
    company = get_object_or_404(Company, name=company_name)
    models = Assembly3DModel.objects.filter(company=company, part_type=part_type)
    
    data = []
    for model in models:
        data.append({
            'id': model.id,
            'name': model.name,
            'model_url': model.glb_file.url if model.glb_file else None,
            'strength': model.strength,
            'unit': model.unit,
            'custom_unit': model.custom_unit,
            'display_unit': model.display_unit,
            'dimensions': {
                'length': model.length,
                'height': model.height,
                'width': model.width,
                'j_dimension': model.j_dimension,
                'radius': model.radius,
                'diameter': model.diameter,
                'b_dimension': model.b_dimension,
                'f_dimension': model.f_dimension,
                'pd_dimension': model.pd_dimension,
                'd_dimension': model.d_dimension,
                'c_dimension': model.c_dimension,
                'bd_dimension': model.bd_dimension,
                't_diameter': model.t_diameter,
                't_dimension': model.t_dimension,
                's_dimension': model.s_dimension,
                's_diameter': model.s_diameter,
                'bd_diameter': model.bd_diameter,
            }
        })
    
    return JsonResponse({'success': True, 'models': data})

def edit_3d_model_list(request):
    """View to display list of 3D models for editing"""
    company_name = request.session.get('company_name')
    
    if not company_name:
        messages.error(request, 'Please select a company first.')
        return redirect('c1')
    
    company = get_object_or_404(Company, name=company_name)
    
    # Get all 3D models for this company
    assemblies = Assembly3DModel.objects.filter(company=company).order_by('-created_at')
    
    context = {
        'assemblies': assemblies,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    }
    
    return render(request, 'app2/edit_3d_model_list.html', context)


def edit_3d_model(request, model_id):
    """View to edit a specific 3D model"""
    company_name = request.session.get('company_name')
    
    if not company_name:
        messages.error(request, 'Please select a company first.')
        return redirect('c1')
    
    company = get_object_or_404(Company, name=company_name)
    assembly = get_object_or_404(Assembly3DModel, id=model_id, company=company)
    
    if request.method == 'POST':
        form = Assembly3DModelForm(request.POST, request.FILES, instance=assembly, company=company)
        if form.is_valid():
            updated_assembly = form.save()
            
            # Update related SelectedHardware if exists
            if hasattr(assembly, 'hardware_items') and assembly.hardware_items.exists():
                for hardware in assembly.hardware_items.all():
                    hardware.name = updated_assembly.name
                    hardware.part_type = updated_assembly.part_type
                    # Update dimensions
                    hardware.length = updated_assembly.length
                    hardware.height = updated_assembly.height
                    hardware.width = updated_assembly.width
                    hardware.j_dimension = updated_assembly.j_dimension
                    hardware.radius = updated_assembly.radius
                    hardware.diameter = updated_assembly.diameter
                    hardware.b_dimension = updated_assembly.b_dimension
                    hardware.f_dimension = updated_assembly.f_dimension
                    hardware.pd_dimension = updated_assembly.pd_dimension
                    hardware.d_dimension = updated_assembly.d_dimension
                    hardware.c_dimension = updated_assembly.c_dimension
                    hardware.bd_dimension = updated_assembly.bd_dimension
                    hardware.t_diameter = updated_assembly.t_diameter
                    hardware.t_dimension = updated_assembly.t_dimension
                    hardware.s_dimension = updated_assembly.s_dimension
                    hardware.s_diameter = updated_assembly.s_diameter
                    hardware.bd_diameter = updated_assembly.bd_diameter
                    hardware.save()
            
            messages.success(request, f'3D model "{updated_assembly.name}" updated successfully!')
            return redirect('edit_3d_model_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = Assembly3DModelForm(instance=assembly, company=company)
    
    context = {
        'form': form,
        'assembly': assembly,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
        'is_edit': True,
    }
    
    return render(request, 'app2/edit_3d_model.html', context)


@require_http_methods(["GET"])
def get_assembly_details(request, model_id):
    """API endpoint to get assembly details"""
    company_name = request.session.get('company_name')
    
    if not company_name:
        return JsonResponse({'success': False, 'error': 'No company selected'})
    
    company = get_object_or_404(Company, name=company_name)
    
    try:
        assembly = Assembly3DModel.objects.get(id=model_id, company=company)
        
        data = {
            'success': True,
            'assembly': {
                'id': assembly.id,
                'name': assembly.name,
                'part_type': assembly.part_type,
                'model_url': assembly.glb_file.url if assembly.glb_file else None,
                'strength': assembly.strength,
                'unit': assembly.unit,
                'custom_unit': assembly.custom_unit,
                'display_unit': assembly.display_unit,
                'dimensions': {
                    'length': assembly.length or '',
                    'height': assembly.height or '',
                    'width': assembly.width or '',
                    'depth': assembly.depth or '',
                    'j_dimension': assembly.j_dimension or '',
                    'radius': assembly.radius or '',
                    'diameter': assembly.diameter or '',
                    'b_dimension': assembly.b_dimension or '',
                    'f_dimension': assembly.f_dimension or '',
                    'pd_dimension': assembly.pd_dimension or '',
                    'd_dimension': assembly.d_dimension or '',
                    'c_dimension': assembly.c_dimension or '',
                    'bd_dimension': assembly.bd_dimension or '',
                    't_diameter': assembly.t_diameter or '',
                    't_dimension': assembly.t_dimension or '',
                    's_dimension': assembly.s_dimension or '',
                    's_diameter': assembly.s_diameter or '',
                    'bd_diameter': assembly.bd_diameter or '',
                }
            }
        }
        
        return JsonResponse(data)
    except Assembly3DModel.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Assembly not found'})


@require_http_methods(["DELETE"])
def delete_3d_model(request, model_id):
    """API endpoint to delete a 3D model"""
    company_name = request.session.get('company_name')
    
    if not company_name:
        return JsonResponse({'success': False, 'error': 'No company selected'})
    
    company = get_object_or_404(Company, name=company_name)
    
    try:
        assembly = Assembly3DModel.objects.get(id=model_id, company=company)
        assembly_name = assembly.name
        assembly.delete()
        
        return JsonResponse({
            'success': True,
            'message': f'3D model "{assembly_name}" deleted successfully!'
        })
    except Assembly3DModel.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Assembly not found'})



from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.core.files.uploadedfile import UploadedFile
from .models import Assembly3DModel, Company

class BulkUploadGLB(APIView):
    """
    API view for bulk uploading GLB files to create Assembly3DModel instances.
    Expects:
    - 'glb_files': A list of GLB files (multipart/form-data)
    - 'part_type': The part type (from PART_TYPE_CHOICES)
    - 'company': The company ID (integer)
    For each file, the model name will be derived from the filename (without extension).
    Dimensions can be added later via update if needed.
    """
    
    def post(self, request):
        files = request.FILES.getlist('glb_files')
        part_type = request.data.get('part_type')
        company_id = request.data.get('company')
        
        if not files:
            return Response({'error': 'No GLB files provided'}, status=status.HTTP_400_BAD_REQUEST)
        
        if not part_type or part_type not in dict(Assembly3DModel.PART_TYPE_CHOICES):
            return Response({'error': 'Invalid or missing part_type'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            company = Company.objects.get(id=company_id)
        except Company.DoesNotExist:
            return Response({'error': 'Company not found'}, status=status.HTTP_400_BAD_REQUEST)
        
        created_instances = []
        errors = []
        
        for file in files:
            # Check file size (optional, but good practice)
            if file.size > 50 * 1024 * 1024:  # 50 MB limit per file
                errors.append(f"File {file.name} exceeds 50 MB limit")
                continue
            
            # Derive name from filename (remove extension)
            name = file.name.rsplit('.', 1)[0] if '.' in file.name else file.name
            
            # Check for uniqueness (based on unique_together)
            if Assembly3DModel.objects.filter(name=name, company=company, part_type=part_type).exists():
                errors.append(f"Duplicate found for {name} - skipped")
                continue
            
            try:
                # Create and save instance
                instance = Assembly3DModel(
                    name=name,
                    part_type=part_type,
                    company=company,
                    glb_file=file
                )
                instance.save()
                created_instances.append({
                    'id': instance.id,
                    'name': instance.name,
                    'file_size': file.size
                })
            except Exception as e:
                errors.append(f"Error saving {file.name}: {str(e)}")
        
        response_data = {
            'message': f'Successfully created {len(created_instances)} instances',
            'created': created_instances,
        }
        if errors:
            response_data['errors'] = errors
        
        return Response(response_data, status=status.HTTP_201_CREATED if created_instances else status.HTTP_400_BAD_REQUEST)

from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Company

class CompanyListAPIView(APIView):
    """
    Simple API to get all companies with IDs
    """
    def get(self, request):
        companies = Company.objects.all().values('id', 'name')
        companies_list = list(companies)  # Convert QuerySet to list
        
        return Response({
            'count': len(companies_list),
            'companies': companies_list
        }, status=status.HTTP_200_OK)

def save_assembly(request):
    if request.method == 'POST':
        company_name = request.session.get('company_name')
        company = get_object_or_404(Company, name=company_name)
        
        form = AssemblyForm(request.POST, company=company)
        if form.is_valid():
            assembly_instance = form.save(commit=False)
            assembly_instance.company = company
            assembly_instance.save()
            form.save_m2m()
            
            # Save hardware items - now using backend 3D models
            for key, values in request.POST.items():
                if key.startswith('hardware_items_'):
                    part_type = key.replace('hardware_items_', '')
                    hardware_items = request.POST.getlist(key)
                    for item in hardware_items:
                        try:
                            # Try to get hardware with backend 3D model first
                            hardware = SelectedHardware.objects.get(
                                name=item,
                                assembly_3d_model__company=company
                            )
                        except SelectedHardware.DoesNotExist:
                            # Fallback to existing behavior
                            hardware, created = SelectedHardware.objects.get_or_create(
                                name=item, 
                                defaults={'part_type': part_type}
                            )
                        
                        assembly_instance.hardware_items.add(hardware)

            # Save 3D scene data and GLB file (existing code remains)
            scene_data = request.POST.get('scene_data')
            if scene_data:
                try:
                    assembly_instance.scene_data = json.loads(scene_data)
                except json.JSONDecodeError:
                    pass

            glb_data = request.POST.get('glb_data')
            if glb_data:
                try:
                    format, glb_str = glb_data.split(';base64,') 
                    decoded_file = base64.b64decode(glb_str)
                    filename = f"assembly_{assembly_instance.id}_{uuid.uuid4().hex[:8]}.glb"
                    assembly_instance.save_glb_file(ContentFile(decoded_file, name=filename))
                except Exception as e:
                    print(f"Error saving GLB file: {str(e)}")

            assembly_instance.save()
            return JsonResponse({
                'success': True,
                'assembly_id': assembly_instance.id,
                'assembly_name': assembly_instance.assembly_name
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Form is not valid',
                'errors': form.errors
            }, status=400)
    else:
        company_name = request.session.get('company_name')
        company = get_object_or_404(Company, name=company_name) if company_name else None
        
        form = AssemblyForm(company=company)
        return render(request, 'app2/save_assembly.html', {
            'form': form,
            'company_name': company_name,
            'company_names': [(c.name, c.name) for c in Company.objects.all()],
        })


from django.views.decorators.csrf import csrf_exempt
   

def save_dimensions(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            name = data.get('name')
            dimensions = data.get('dimensions')
            is_resized = data.get('is_resized', False)  # Flag for resized dimensions
            
            if not name or not dimensions:
                return JsonResponse({'success': False, 'error': 'Missing name or dimensions'}, status=400)
                
            try:
                hardware = SelectedHardware.objects.get(name=name)
                
                # Store original dimensions if this is the first save
                if not hardware.original_dimensions:
                    original_dims = {
                        'length': hardware.length,
                        'height': hardware.height,
                        'width': hardware.width,
                        # Add all other dimensions
                    }
                    hardware.original_dimensions = json.dumps(original_dims)
                
                # Update dimensions
                for dim_name, value in dimensions.items():
                    if hasattr(hardware, dim_name):
                        setattr(hardware, dim_name, value)
                        
                        # If this is a resize operation, update the resized flag
                        if is_resized:
                            hardware.is_resized = True
                
                hardware.save()
                
                return JsonResponse({'success': True})
            except SelectedHardware.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Hardware not found'}, status=404)
                
        except json.JSONDecodeError:
            return JsonResponse({'success': False, 'error': 'Invalid JSON'}, status=400)
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=500)
    return JsonResponse({'success': False, 'error': 'Invalid method'}, status=405)

def export_glb(request, assembly_id):
    assembly = get_object_or_404(AssemblyData, pk=assembly_id)
    if not assembly.glb_file:
        return JsonResponse({'success': False, 'error': 'No GLB file available'})
    
    with assembly.glb_file.open('rb') as f:
        response = HttpResponse(f.read(), content_type='application/octet-stream')
        response['Content-Disposition'] = f'attachment; filename="{assembly.assembly_name}.glb"'
        return response
    
def get_hardware_dimensions(request):
    name = request.GET.get('name')
    if not name:
        return JsonResponse({
            'success': False,
            'error': 'Name parameter is required'
        }, status=400)
    
    try:
        hardware = SelectedHardware.objects.get(name=name)
        dimensions = {
            'length': hardware.length,
            'height': hardware.height,
            'width': hardware.width,
            'j_dimension': hardware.j_dimension,
            'radius': hardware.radius,
            'diameter': hardware.diameter,
            'b_dimension': hardware.b_dimension,
            'f_dimension': hardware.f_dimension,
            'pd_dimension': hardware.pd_dimension,
            'd_dimension': hardware.d_dimension,
            'c_dimension': hardware.c_dimension,
            'bd_dimension': hardware.bd_dimension,
            't_diameter': hardware.t_diameter,
            't_dimension': hardware.t_dimension,
            's_dimension': hardware.s_dimension,
            's_diameter': hardware.s_diameter,
            'bd_diameter': hardware.bd_diameter,
        }
        
        return JsonResponse({
            'success': True,
            'dimensions': dimensions
        })
        
    except SelectedHardware.DoesNotExist:
        return JsonResponse({
            'success': False,
            'error': 'Hardware not found'
        }, status=404)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)

def get_parts(request):
    parts = SelectedHardware.objects.all()
    data = [{'id': part.id, 'name': part.name, 'image_url': part.image_url} for part in parts]
    return JsonResponse(data, safe=False)

def get_assembly(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    # Filter AssemblyData based on the logged-in company with prefetch for performance
    assemblies = AssemblyData.objects.prefetch_related(
        'hardware_items'
    ).filter(company=company)

    data = []
    for assembly in assemblies:
        hardware_items = assembly.hardware_items.all()
        part_types = set(item.part_type for item in hardware_items)
        data.append({
            'id': assembly.id,
            'assembly_name': assembly.assembly_name,
            'total_quantity': assembly.total_quantity,
            'part_type': assembly.part_type,
            'hardware_items': hardware_items,
            'glb_file': assembly.glb_file.url if assembly.glb_file else None,
        })

    return render(request, 'app2/assembly_list.html', {
        'assemblies': data,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })




import os
import PyPDF2
from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import Cutsheet
from .forms import CutsheetUploadForm
from django.conf import settings  # To access MEDIA_ROOT

# def upload_cutsheet(request):
#     if request.method == "POST":
#         form = CutsheetUploadForm(request.POST, request.FILES)
#         if form.is_valid():
#             pdf_file = request.FILES['pdf']
#             keyword = form.cleaned_data['keyword']

#             pdf_reader = PyPDF2.PdfReader(pdf_file)
#             pdf_writer = PyPDF2.PdfWriter()

#             # Search for the keyword in the PDF and extract relevant pages
#             for page_number, page in enumerate(pdf_reader.pages):
#                 text = page.extract_text()
#                 if keyword.lower() in text.lower():  # Case-insensitive search
#                     pdf_writer.add_page(page)

#             # Check if any pages were extracted
#             if not pdf_writer.pages:
#                 return HttpResponse(f"No pages found containing the keyword '{keyword}'.", status=404)

#             # Create directory if it doesn't exist
#             cutsheets_dir = os.path.join(settings.MEDIA_ROOT, "cutsheetss")
#             os.makedirs(cutsheets_dir, exist_ok=True)

#             # Save the extracted pages as a new PDF
#             output_filename = f"{keyword}_extracted.pdf"
#             output_path = os.path.join(cutsheets_dir, output_filename)
#             with open(output_path, "wb") as output_file:
#                 pdf_writer.write(output_file)

#             # Save the extracted PDF to the database
#             new_cutsheet = Cutsheet(name=f"Cutsheet for {keyword}", file=f"cutsheetss/{output_filename}")
#             new_cutsheet.save()

#             return redirect('cutsheet_list')  # Redirect to the list view

#     else:
#         form = CutsheetUploadForm()

#     return render(request, 'app2/upload_cutsheet.html', {'form': form})



# import os
# import fitz  # PyMuPDF
# from django.shortcuts import render, redirect
# from django.http import HttpResponse
# from .models import Cutsheet
# from .forms import CutsheetUploadForm
# from django.conf import settings

# def upload_cutsheet(request):
#     if request.method == "POST":
#         form = CutsheetUploadForm(request.POST, request.FILES)
#         if form.is_valid():
#             pdf_file = request.FILES['pdf']
#             keyword = form.cleaned_data['keyword']

#             # Load the PDF with PyMuPDF
#             pdf_document = fitz.open(stream=pdf_file.read(), filetype="pdf")
#             pdf_writer = fitz.Document()

#             # Search for the keyword and extract relevant pages
#             for page_number in range(len(pdf_document)):
#                 page = pdf_document[page_number]
#                 text = page.get_text()
#                 if keyword.lower() in text.lower():  # Case-insensitive search
#                     pdf_writer.insert_pdf(pdf_document, from_page=page_number, to_page=page_number)

#             # Check if any pages were extracted
#             if pdf_writer.page_count == 0:
#                 return HttpResponse(f"No pages found containing the keyword '{keyword}'.", status=404)

#             # Create directory if it doesn't exist
#             cutsheets_dir = os.path.join(settings.MEDIA_ROOT, "cutsheetss")
#             os.makedirs(cutsheets_dir, exist_ok=True)

#             # Save the extracted pages as a new PDF
#             output_filename = f"{keyword}_extracted.pdf"
#             output_path = os.path.join(cutsheets_dir, output_filename)
#             pdf_writer.save(output_path)
#             pdf_writer.close()

#             # Save the extracted PDF to the database
#             new_cutsheet = Cutsheet(name=f"Cutsheet for {keyword}", file=f"cutsheetss/{output_filename}")
#             new_cutsheet.save()

#             return redirect('cutsheet_list')

#     else:
#         form = CutsheetUploadForm()

#     return render(request, 'app2/upload_cutsheet.html', {'form': form})



# def cutsheet_list(request):
#     cutsheets = Cutsheet.objects.all()
#     return render(request, 'app2/cutsheet_list.html', {'cutsheets': cutsheets})



from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from django.urls import reverse
from django.contrib import messages
from django.core.files.storage import FileSystemStorage
import pandas as pd
from .models import Catalog

# Views

def upload_catalog(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    if request.method == 'POST' and request.FILES.get('catalog_file'):
        catalog_file = request.FILES['catalog_file']
        file_extension = os.path.splitext(catalog_file.name)[1].lower()
        file_size_mb = catalog_file.size / (1024 * 1024)

        SUPPORTED_TYPES = {
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.csv': 'csv',
            '.pdf': 'pdf',
            '.docx': 'docx',
            '.pptx': 'pptx',
            '.txt': 'text',
        }

        if file_extension not in SUPPORTED_TYPES:
            messages.error(request, "Unsupported file type.")
            return redirect('upload_catalog')

        if file_size_mb > 35:
            messages.error(request, "File size exceeds 30MB limit. Please upload a smaller file.")
            return redirect('upload_catalog')

        total_parts = 0
        try:
            if file_extension in ['.xlsx', '.xls', '.csv']:
                df = pd.read_excel(catalog_file) if 'xls' in file_extension else pd.read_csv(catalog_file)
                total_parts = len(df)
            elif file_extension == '.pdf':
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    for chunk in catalog_file.chunks():
                        tmp.write(chunk)
                    tmp_path = tmp.name
                reader = PdfReader(tmp_path)
                total_parts = len(reader.pages)
                os.remove(tmp_path)

            file_type = SUPPORTED_TYPES[file_extension]
            Catalog.objects.create(
                catalog_no=request.POST['catalog_no'],
                name=request.POST['name'],
                manufacturer=request.POST['manufacturer'],
                total_parts=total_parts,
                file=catalog_file,
                file_type=file_type,
                company=company
            )
            messages.success(request, f"{file_type.capitalize()} file uploaded successfully.")
            return redirect('tab6')

        except Exception as e:
            messages.error(request, f"Error processing file: {str(e)}")
            return redirect('upload_catalog')

    return render(request, 'app2/upload_catalog.html', {
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })

def view_catalog_file(request, pk):
    catalog = get_object_or_404(Catalog, pk=pk)
    file_path = catalog.file.path

    if not os.path.exists(file_path):
        raise Http404("File not found")

    extension = os.path.splitext(file_path)[1].lower()

    try:
        if extension == '.pdf':
            mime_type = 'application/pdf'
            return FileResponse(open(file_path, 'rb'), content_type=mime_type)
        
        elif extension == '.txt':
            with open(file_path, 'r') as f:
                content = f.read()
            return render(request, 'app2/catalog_file_display.html', {
                'content': content,
                'file_type': 'text',
                'file_name': catalog.file.name
            })
        
        elif extension == '.csv':
            df = pd.read_csv(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/catalog_file_display.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': catalog.file.name
            })
        
        elif extension in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/catalog_file_display.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': catalog.file.name
            })
        
        elif extension == '.docx':
            doc = Document(file_path)
            content = "\n".join([para.text for para in doc.paragraphs])
            return render(request, 'app2/catalog_file_display.html', {
                'content': content,
                'file_type': 'text',
                'file_name': catalog.file.name
            })
        
        elif extension == '.pptx':
            prs = pptx.Presentation(file_path)
            content = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        content.append(shape.text)
            return render(request, 'app2/catalog_file_display.html', {
                'content': "\n".join(content),
                'file_type': 'text',
                'file_name': catalog.file.name
            })
        
        else:
            return FileResponse(open(file_path, 'rb'), as_attachment=True)
            
    except Exception as e:
        messages.error(request, f"Error viewing file: {str(e)}")
        return redirect('tab6')

def catalog_list(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)
    catalogs = Catalog.objects.filter(company=company)

    return render(request, 'app2/catalog_list.html', {
        'catalogs': catalogs,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })


from .models import Hardware


from django.shortcuts import render, redirect, get_object_or_404
from django.core.files.storage import FileSystemStorage
from django.contrib import messages
import pandas as pd
import json
from .models import Hardware

def hardware_list(request):
    """Displays the list of hardware records filtered by the selected company."""
    
    # Get the selected company from session
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    # Fetch hardware only for the selected company
    hardwares = Hardware.objects.filter(company=company)

    return render(request, 'app2/hardware_list.html', {
        'hardwares': hardwares,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })

@require_POST
def delete_hardware_items(request):
    """Delete selected hardware items."""
    try:
        data = json.loads(request.body)
        item_ids = data.get('item_ids', [])
        
        if not item_ids:
            return JsonResponse({'success': False, 'message': 'No items selected'}, status=400)
        
        company_name = request.session.get('company_name')
        company = get_object_or_404(Company, name=company_name)
        
        # Delete only items belonging to the current company
        deleted_count = Hardware.objects.filter(
            id__in=item_ids,
            company=company
        ).delete()[0]
        
        return JsonResponse({
            'success': True,
            'message': f'Successfully deleted {deleted_count} hardware item(s)',
            'deleted_count': deleted_count
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)


import logging
import tempfile
from PyPDF2 import PdfReader

logger = logging.getLogger(__name__)


def upload_hardware(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    if request.method == 'POST' and request.FILES.get('hardware_file'):
        hardware_file = request.FILES['hardware_file']
        file_extension = os.path.splitext(hardware_file.name)[1].lower()
        file_size_mb = hardware_file.size / (1024 * 1024)

        SUPPORTED_TYPES = {
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.csv': 'csv',
            '.pdf': 'pdf',
            '.docx': 'docx',
            '.pptx': 'pptx',
            '.txt': 'text',
        }

        if file_extension not in SUPPORTED_TYPES:
            messages.error(request, "Unsupported file type.")
            return redirect('upload_hardware')

        if file_size_mb > 35:
            messages.error(request, "File size exceeds 30MB limit. Please upload a smaller file.")
            return redirect('upload_hardware')

        total_parts = 0
        try:
            # Parse file to get information
            if file_extension in ['.xlsx', '.xls', '.csv']:
                df = pd.read_excel(hardware_file) if 'xls' in file_extension else pd.read_csv(hardware_file)
                total_parts = len(df)
            elif file_extension == '.pdf':
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    for chunk in hardware_file.chunks():
                        tmp.write(chunk)
                    tmp_path = tmp.name
                reader = PdfReader(tmp_path)
                total_parts = len(reader.pages)
                os.remove(tmp_path)
            # For other file types, total_parts remains 0

            # Get form data
            hardware_no = request.POST['hardware_no']
            name = request.POST['name']
            manufacturer = request.POST['manufacturer']
            file_type = SUPPORTED_TYPES[file_extension]

            # Create Hardware entry
            hardware = Hardware.objects.create(
                hardware_no=hardware_no,
                name=name,
                manufacturer=manufacturer,
                total_parts=total_parts,
                file=hardware_file,
                file_type=file_type,
                company=company
            )

            # ALWAYS create GeneralCatalog entry for every hardware upload
            GeneralCatalog.objects.create(
                part_no=hardware_no,
                name=name,
                description=name,
                manufacturer=manufacturer,
                uom="",  # Can be left blank or extracted if available
                file=hardware_file,  # Link the same file
                file_type=file_type,
                company=company
            )

            # Create CutsheetCatalog entry for ALL file types (PDF, Excel, CSV)
            # Map file_type to CutsheetCatalog file_type
            cutsheet_file_type_map = {
                'excel': 'excel',
                'csv': 'csv',
                'pdf': 'pdf',
                'docx': 'docx',
                'pptx': 'pdf',  # Default to pdf for pptx
                'text': 'csv'   # Treat text as CSV
            }
            
            cutsheet_file_type = cutsheet_file_type_map.get(file_type, 'pdf')
            
            # For Excel/CSV files, you might want to extract additional data
            if file_extension in ['.xlsx', '.xls', '.csv']:
                # Try to extract additional fields from the Excel/CSV
                drawing_no = hardware_no  # Default to hardware_no
                
                # If the Excel/CSV has specific columns, extract them
                try:
                    if 'drawing_no' in df.columns or 'Drawing No' in df.columns:
                        drawing_col = 'drawing_no' if 'drawing_no' in df.columns else 'Drawing No'
                        drawing_no = str(df[drawing_col].iloc[0]) if len(df) > 0 else hardware_no
                except:
                    drawing_no = hardware_no
            else:
                drawing_no = hardware_no

            # Create CutsheetCatalog entry
            CutsheetCatalog.objects.create(
                part_no=hardware_no,
                name=name,
                drawing_no=drawing_no,
                file=hardware_file,
                file_type=cutsheet_file_type,
                company=company
            )

            messages.success(request, f"Hardware uploaded successfully and added to both catalogs.")
            return redirect('hardware_list')

        except Exception as e:
            messages.error(request, f"Error processing file: {str(e)}")
            return redirect('upload_hardware')

    return render(request, 'app2/upload_hardware.html', {
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })
    
    
# THIS CODE IS TO EXTRCT IMAGES ALSO FROM PDF  

# def upload_hardware(request):
#     company_name = request.session.get('company_name')
#     company = get_object_or_404(Company, name=company_name)

#     if request.method == 'POST' and request.FILES.get('hardware_file'):
#         hardware_file = request.FILES['hardware_file']
#         file_extension = os.path.splitext(hardware_file.name)[1].lower()
#         file_size_mb = hardware_file.size / (1024 * 1024)  # Convert bytes to MB

#         SUPPORTED_TYPES = {
#             '.xlsx': 'excel',
#             '.xls': 'excel',
#             '.csv': 'csv',
#             '.pdf': 'pdf',
#             '.docx': 'docx',
#             '.pptx': 'pptx',
#             '.txt': 'text',
#         }

#         if file_extension not in SUPPORTED_TYPES:
#             messages.error(request, "Unsupported file type.")
#             return redirect('upload_hardware')

#         if file_size_mb > 35:
#             messages.error(request, "File size exceeds 30MB limit. Please upload a smaller file.")
#             return redirect('upload_hardware')

#         total_parts = 0
#         try:
#             if file_extension in ['.xlsx', '.xls', '.csv']:
#                 df = pd.read_excel(hardware_file) if 'xls' in file_extension else pd.read_csv(hardware_file)
#                 total_parts = len(df)

#             elif file_extension == '.pdf':
#                 with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
#                     for chunk in hardware_file.chunks():
#                         tmp.write(chunk)
#                     tmp_path = tmp.name

#                 doc = fitz.open(tmp_path)
#                 total_parts = len(doc)  # Page count

#                 # Ensure the output directory exists
#                 image_output_dir = os.path.join(settings.MEDIA_ROOT, "extracted_images")
#                 os.makedirs(image_output_dir, exist_ok=True)

#                 image_paths = []

#                 for page_index in range(len(doc)):
#                     for img_index, img in enumerate(doc.get_page_images(page_index)):
#                         xref = img[0]
#                         base_image = doc.extract_image(xref)
#                         image_bytes = base_image["image"]
#                         image_ext = base_image["ext"]
#                         image_filename = f"{request.POST['hardware_no']}_page{page_index}_{img_index}.{image_ext}"
#                         image_path = os.path.join(image_output_dir, image_filename)

#                         with open(image_path, "wb") as f:
#                             f.write(image_bytes)

#                         image_paths.append(image_path)

#                 doc.close()
#                 os.remove(tmp_path)

#             # Word, PowerPoint, Text — total_parts remains 0 or optional processing can be added here.

#             file_type = SUPPORTED_TYPES[file_extension]
#             Hardware.objects.create(
#                 hardware_no=request.POST['hardware_no'],
#                 name=request.POST['name'],
#                 manufacturer=request.POST['manufacturer'],
#                 total_parts=total_parts,
#                 file=hardware_file,
#                 file_type=file_type,
#                 company=company
#             )

#             messages.success(request, f"{file_type.capitalize()} file uploaded successfully.")
#             return redirect('hardware_list')

#         except Exception as e:
#             messages.error(request, f"Error processing file: {str(e)}")
#             return redirect('upload_hardware')

#     return render(request, 'app2/upload_hardware.html', {
#         'company_name': company_name,
#         'company_names': [(c.name, c.name) for c in Company.objects.all()],
#     })

from django.http import FileResponse, Http404
import tempfile
from docx import Document
import pptx
from django.utils.html import escape


def view_hardware_file(request, pk):
    hardware = get_object_or_404(Hardware, pk=pk)
    file_path = hardware.file.path

    if not os.path.exists(file_path):
        raise Http404("File not found")

    extension = os.path.splitext(file_path)[1].lower()

    try:
        # PDF - direct view
        if extension == '.pdf':
            mime_type = 'application/pdf'
            return FileResponse(open(file_path, 'rb'), content_type=mime_type)
        
        # Text files - display with styling
        elif extension == '.txt':
            with open(file_path, 'r') as f:
                content = f.read()
            return render(request, 'app2/hardware_file_display.html', {
                'content': content,
                'file_type': 'text',
                'file_name': hardware.file.name
            })
        
        # CSV - display as styled HTML table
        elif extension == '.csv':
            df = pd.read_csv(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/hardware_file_display.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': hardware.file.name
            })
        
        # Excel - display as styled HTML table
        elif extension in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/hardware_file_display.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': hardware.file.name
            })
        
        # Word - extract text and display with styling
        elif extension == '.docx':
            doc = Document(file_path)
            content = "\n".join([para.text for para in doc.paragraphs])
            return render(request, 'app2/hardware_file_display.html', {
                'content': content,
                'file_type': 'text',
                'file_name': hardware.file.name
            })
        
        # PowerPoint - extract text and display with styling
        elif extension == '.pptx':
            prs = pptx.Presentation(file_path)
            content = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        content.append(shape.text)
            return render(request, 'app2/hardware_file_display.html', {
                'content': "\n".join(content),
                'file_type': 'text',
                'file_name': hardware.file.name
            })
        
        # Fallback - download
        else:
            return FileResponse(open(file_path, 'rb'), as_attachment=True)
            
    except Exception as e:
        messages.error(request, f"Error viewing file: {str(e)}")
        return redirect('hardware_list')




    
from .forms import MaterialOrderForm
from django.db.models import Sum


import os
import pandas as pd
from django.conf import settings
from django.shortcuts import render, redirect
from django.db.models import Sum
from .models import MaterialOrder2, DeletedMaterialOrder, StuNo
from .forms import MaterialOrderForm

def get_material_data_from_excel(mn):
    """
    Fetch description and unit from Excel files in the media/catalogs folder using material number (mn).
    
    Args:
        mn (str): The material number to search for.
    
    Returns:
        dict: A dictionary containing description and unit, or None if not found.
    """
    catalogs_folder = os.path.join(settings.MEDIA_ROOT, 'catalogs')
    
    # Loop through all Excel files in the catalogs folder
    for file_name in os.listdir(catalogs_folder):
        if file_name.endswith('.xlsx') or file_name.endswith('.xls'):
            file_path = os.path.join(catalogs_folder, file_name)
            try:
                # Read the Excel file
                df = pd.read_excel(file_path)

                # Check if the material number exists in the 'mn' column
                material_data = df[df['mn'] == mn]
                if not material_data.empty:
                    description = material_data.iloc[0]['description']
                    unit = material_data.iloc[0]['unit']
                    return {'description': description, 'unit': unit}
            except Exception as e:
                print(f"Error reading {file_name}: {e}")
                
    return None  # Return None if mn is not found in any file


from .forms import MaterialOrderForm1

def add_removals(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    if request.method == 'POST':
        form = MaterialOrderForm1(request.POST)
        if form.is_valid():
            mn = form.cleaned_data['mn']
            qty = form.cleaned_data['qty']
            str_number = form.cleaned_data['str_number']
            form_unit = form.cleaned_data['unit'] or "Unit not found"

            # Get description from PartCatalog
            description = "Description not found"
            try:
                part = PartCatalog.objects.get(
                    part_number=mn,
                    company=company
                )
                description = part.part_description or "Description not found"
            except PartCatalog.DoesNotExist:
                pass  # Keep default "Description not found"

            material_order, created = MaterialOrder2.objects.get_or_create(
                mn=mn,
                str_number=str_number,
                company=company,
                defaults={
                    'description': description,
                    'unit': form_unit,
                    'qty': qty
                },
            )
            
            if not created:
                material_order.qty += qty
                material_order.save()

            # Handle DeletedMaterialOrder
            try:
                deleted_material_order = DeletedMaterialOrder.objects.get(
                    material_order__mn=mn,
                    material_order__str_number=str_number,
                    company=company
                )
                deleted_material_order.qty += qty
                deleted_material_order.save()
            except DeletedMaterialOrder.DoesNotExist:
                deleted_material_order = DeletedMaterialOrder.objects.create(
                    material_order=material_order,
                    mn=mn,
                    description=description,
                    unit=form_unit,
                    qty=qty,
                    company=company
                )

            return redirect('tab5')
    else:
        form = MaterialOrderForm1()

    active_data = MaterialOrder2.objects.filter(company=company)
    removed_data = DeletedMaterialOrder.objects.filter(company=company).values(
        'material_order__mn', 'description'
    ).annotate(total_qty=Sum('qty'))

    return render(request, 'app2/tab5.html', {
        'form': form,
        'active_data': active_data,
        'removed_data': removed_data,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })


def view_removals(request):
    active_data = MaterialOrder2.objects.all()
    removed_data = DeletedMaterialOrder.objects.values('material_order__mn').annotate(total_qty=Sum('qty'))
    return render(request, 'app2/tab5.html', {'active_data': active_data, 'removed_data': removed_data})




from .models import Coversheet

def upload_coversheet(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    if request.method == 'POST' and request.FILES.get('coversheet_file'):
        coversheet_file = request.FILES['coversheet_file']
        file_extension = os.path.splitext(coversheet_file.name)[1].lower()
        file_size_mb = coversheet_file.size / (1024 * 1024)  # Convert bytes to MB

        SUPPORTED_TYPES = {
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.csv': 'csv',
            '.pdf': 'pdf',
            '.docx': 'docx',
            '.pptx': 'pptx',
            '.txt': 'text',
        }

        if file_extension not in SUPPORTED_TYPES:
            messages.error(request, "Unsupported file type.")
            return redirect('upload_coversheet')

        if file_size_mb > 35:
            messages.error(request, "File size exceeds 30MB limit. Please upload a smaller file.")
            return redirect('upload_coversheet')

        total_parts = 0
        try:
            if file_extension in ['.xlsx', '.xls', '.csv']:
                df = pd.read_excel(coversheet_file) if 'xls' in file_extension else pd.read_csv(coversheet_file)
                total_parts = len(df)
            elif file_extension == '.pdf':
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    for chunk in coversheet_file.chunks():
                        tmp.write(chunk)
                    tmp_path = tmp.name
                reader = PdfReader(tmp_path)
                total_parts = len(reader.pages)
                os.remove(tmp_path)

            file_type = SUPPORTED_TYPES[file_extension]
            Coversheet.objects.create(
                hardware_no=request.POST['hardware_no'],
                name=request.POST['name'],
                manufacturer=request.POST['manufacturer'],
                total_parts=total_parts,
                file=coversheet_file,
                file_type=file_type,
                company=company
            )
            messages.success(request, f"{file_type.capitalize()} file uploaded successfully.")
            return redirect('coversheet_list')

        except Exception as e:
            messages.error(request, f"Error processing file: {str(e)}")
            return redirect('upload_coversheet')

    return render(request, 'app2/upload_coversheet.html', {
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })

def view_coversheet_file(request, pk):
    coversheet = get_object_or_404(Coversheet, pk=pk)
    file_path = coversheet.file.path

    if not os.path.exists(file_path):
        raise Http404("File not found")

    extension = os.path.splitext(file_path)[1].lower()

    try:
        # PDF - direct view
        if extension == '.pdf':
            mime_type = 'application/pdf'
            return FileResponse(open(file_path, 'rb'), content_type=mime_type)
        
        # Text files - display with styling
        elif extension == '.txt':
            with open(file_path, 'r') as f:
                content = f.read()
            return render(request, 'app2/coversheet_file_display.html', {
                'content': content,
                'file_type': 'text',
                'file_name': coversheet.file.name
            })
        
        # CSV - display as styled HTML table
        elif extension == '.csv':
            df = pd.read_csv(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/coversheet_file_display.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': coversheet.file.name
            })
        
        # Excel - display as styled HTML table
        elif extension in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/coversheet_file_display.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': coversheet.file.name
            })
        
        # Word - extract text and display with styling
        elif extension == '.docx':
            doc = Document(file_path)
            content = "\n".join([para.text for para in doc.paragraphs])
            return render(request, 'app2/coversheet_file_display.html', {
                'content': content,
                'file_type': 'text',
                'file_name': coversheet.file.name
            })
        
        # PowerPoint - extract text and display with styling
        elif extension == '.pptx':
            prs = pptx.Presentation(file_path)
            content = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        content.append(shape.text)
            return render(request, 'app2/coversheet_file_display.html', {
                'content': "\n".join(content),
                'file_type': 'text',
                'file_name': coversheet.file.name
            })
        
        # Fallback - download
        else:
            return FileResponse(open(file_path, 'rb'), as_attachment=True)
            
    except Exception as e:
        messages.error(request, f"Error viewing file: {str(e)}")
        return redirect('coversheet_list')

def coversheet_list(request):
    """Displays the list of coversheet records filtered by the selected company."""
    
    # Get the selected company from session
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    # Fetch coversheets only for the selected company
    coversheets = Coversheet.objects.filter(company=company)

    return render(request, 'app2/coversheet_list.html', {
        'coversheets': coversheets,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })





    
from .models import Import_Assembly

logger = logging.getLogger(__name__)

def upload_import_assembly(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    if request.method == 'POST' and request.FILES.get('assembly_file'):
        assembly_file = request.FILES['assembly_file']
        file_extension = os.path.splitext(assembly_file.name)[1].lower()
        file_size_mb = assembly_file.size / (1024 * 1024)  # Convert bytes to MB

        SUPPORTED_TYPES = {
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.csv': 'csv',
            '.pdf': 'pdf',
            '.docx': 'docx',
            '.pptx': 'pptx',
            '.txt': 'text',
        }

        if file_extension not in SUPPORTED_TYPES:
            messages.error(request, "Unsupported file type.")
            return redirect('upload_assembly')

        if file_size_mb > 35:
            messages.error(request, "File size exceeds 35MB limit. Please upload a smaller file.")
            return redirect('upload_assembly')

        total_parts = 0
        try:
            if file_extension in ['.xlsx', '.xls', '.csv']:
                df = pd.read_excel(assembly_file) if 'xls' in file_extension else pd.read_csv(assembly_file)
                total_parts = len(df)
            elif file_extension == '.pdf':
                with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
                    for chunk in assembly_file.chunks():
                        tmp.write(chunk)
                    tmp_path = tmp.name
                reader = PdfReader(tmp_path)
                total_parts = len(reader.pages)
                os.remove(tmp_path)

            file_type = SUPPORTED_TYPES[file_extension]
            Import_Assembly.objects.create(
                assembly_no=request.POST['assembly_no'],
                name=request.POST['name'],
                manufacturer=request.POST['manufacturer'],
                total_parts=total_parts,
                file=assembly_file,
                file_type=file_type,
                company=company
            )
            messages.success(request, f"{file_type.capitalize()} file uploaded successfully.")
            return redirect('assembly_list')

        except Exception as e:
            messages.error(request, f"Error processing file: {str(e)}")
            return redirect('upload_assembly')

    return render(request, 'app2/upload_import_assembly.html', {
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })

def view_import_assembly_file(request, pk):
    import_assembly = get_object_or_404(Import_Assembly, pk=pk)
    file_path = import_assembly.file.path

    if not os.path.exists(file_path):
        raise Http404("File not found")

    extension = os.path.splitext(file_path)[1].lower()

    try:
        # PDF - direct view
        if extension == '.pdf':
            mime_type = 'application/pdf'
            return FileResponse(open(file_path, 'rb'), content_type=mime_type)
        
        # Text files - display with styling
        elif extension == '.txt':
            with open(file_path, 'r') as f:
                content = f.read()
            return render(request, 'app2/import_assembly_file_display.html', {
                'content': content,
                'file_type': 'text',
                'file_name': import_assembly.file.name
            })
        
        # CSV - display as styled HTML table
        elif extension == '.csv':
            df = pd.read_csv(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/import_assembly_file_display.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': import_assembly.file.name
            })
        
        # Excel - display as styled HTML table
        elif extension in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/import_assembly_file_display.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': import_assembly.file.name
            })
        
        # Word - extract text and display with styling
        elif extension == '.docx':
            doc = Document(file_path)
            content = "\n".join([para.text for para in doc.paragraphs])
            return render(request, 'app2/import_assembly_file_display.html', {
                'content': content,
                'file_type': 'text',
                'file_name': import_assembly.file.name
            })
        
        # PowerPoint - extract text and display with styling
        elif extension == '.pptx':
            prs = pptx.Presentation(file_path)
            content = []
            for slide in prs.slides:
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        content.append(shape.text)
            return render(request, 'app2/import_assembly_file_display.html', {
                'content': "\n".join(content),
                'file_type': 'text',
                'file_name': import_assembly.file.name
            })
        
        # Fallback - download
        else:
            return FileResponse(open(file_path, 'rb'), as_attachment=True)
            
    except Exception as e:
        messages.error(request, f"Error viewing file: {str(e)}")
        return redirect('assembly_list')

def import_assembly_list(request):
    """Displays the list of import assembly records filtered by the selected company."""
    
    # Get the selected company from session
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    # Fetch import assemblies only for the selected company
    import_assemblies = Import_Assembly.objects.filter(company=company)

    return render(request, 'app2/import_assembly_list.html', {
        'import_assemblies': import_assemblies,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })
    

    
from .forms import CompanyForm

def add_company(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    if request.method == 'POST':
        form = CompanyForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('companies')
    else:
        form = CompanyForm()

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]

    return render(request, 'app2/add_company.html', {
        'form': form,
        'company_name': company_name,
        'company_names': company_names
    })
    
    
from django.db.models import Count, Q

def company_view(request):
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]

    return render(request, 'app2/company.html', {
        'companies': companies,
        'company_name': company_name,
        'company_names': company_names
    })


def edit_company(request, pk):
    company = get_object_or_404(Company, pk=pk)

    if request.method == 'POST':
        form = CompanyForm(request.POST, instance=company)
        if form.is_valid():
            form.save()
            return redirect('companies')
    else:
        form = CompanyForm(instance=company)

    return render(request, 'app2/add_company.html', {'form': form, 'company_name': company.name})


def delete_company(request, pk):
    company = get_object_or_404(Company, pk=pk)
    company.delete()
    return redirect('companies')


def upload_general_catalog(request):
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    if request.method == 'POST' and request.FILES.get('catalog_file'):
        catalog_file = request.FILES['catalog_file']
        file_extension = os.path.splitext(catalog_file.name)[1].lower()
        file_size_mb = catalog_file.size / (1024 * 1024)  # Convert bytes to MB

        SUPPORTED_TYPES = {
            '.xlsx': 'excel',
            '.xls': 'excel',
            '.csv': 'csv',
            '.pdf': 'pdf',
            '.docx': 'docx',
            '.pptx': 'pptx',
            '.txt': 'text',
        }

        if file_extension not in SUPPORTED_TYPES:
            messages.error(request, "Unsupported file type.")
            return redirect('upload_general_catalog')

        if file_size_mb > 35:
            messages.error(request, "File size exceeds 30MB limit. Please upload a smaller file.")
            return redirect('upload_general_catalog')

        try:
            file_type = SUPPORTED_TYPES[file_extension]
            GeneralCatalog.objects.create(
                part_no=request.POST['part_no'],
                name=request.POST['name'],
                description=request.POST.get('description', ''),
                manufacturer=request.POST.get('manufacturer', ''),
                uom=request.POST.get('uom', ''),
                file=catalog_file,
                file_type=file_type,
                company=company
            )
            messages.success(request, f"{file_type.capitalize()} file uploaded successfully.")
            return redirect('general_catalog_list')

        except Exception as e:
            messages.error(request, f"Error processing file: {str(e)}")
            return redirect('upload_general_catalog')

    return render(request, 'app2/upload_general_catalog.html', {
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })

def edit_general_catalog(request, pk):
    """Edit an existing General Catalog item."""
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)
    catalog_item = get_object_or_404(GeneralCatalog, pk=pk, company=company)
    
    if request.method == 'POST':
        try:
            catalog_item.part_no = request.POST['part_no']
            catalog_item.name = request.POST['name']
            catalog_item.description = request.POST.get('description', '')
            catalog_item.manufacturer = request.POST.get('manufacturer', '')
            catalog_item.uom = request.POST.get('uom', '')
            
            # Handle file upload if a new file is provided
            if request.FILES.get('catalog_file'):
                catalog_file = request.FILES['catalog_file']
                file_extension = os.path.splitext(catalog_file.name)[1].lower()
                file_size_mb = catalog_file.size / (1024 * 1024)  # Convert bytes to MB
                
                SUPPORTED_TYPES = {
                    '.xlsx': 'excel',
                    '.xls': 'excel',
                    '.csv': 'csv',
                    '.pdf': 'pdf',
                }
                
                if file_extension not in SUPPORTED_TYPES:
                    messages.error(request, "Unsupported file type.")
                    return redirect('edit_general_catalog', pk=pk)
                
                if file_size_mb > 35:
                    messages.error(request, "File size exceeds 35MB limit. Please upload a smaller file.")
                    return redirect('edit_general_catalog', pk=pk)
                
                catalog_item.file = catalog_file
                catalog_item.file_type = SUPPORTED_TYPES[file_extension]
            
            catalog_item.save()
            messages.success(request, "Catalog item updated successfully.")
            return redirect('general_catalog_list')
            
        except Exception as e:
            messages.error(request, f"Error updating item: {str(e)}")
            return redirect('edit_general_catalog', pk=pk)
    
    return render(request, 'app2/edit_general_catalog.html', {
        'item': catalog_item,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })

from django.shortcuts import render, redirect
from django.contrib import messages

def upload_cutsheet(request):
    # Get the selected company name from GET or session
    company_name = request.GET.get('company_name') or request.session.get('company_name')
    if company_name:
        request.session['company_name'] = company_name

    # Retrieve all company names
    companies = Company.objects.all()
    company_names = [(company.name, company.name) for company in companies]

    if request.method == 'POST':
        form = UploadCutsheet(request.POST, request.FILES)
        if form.is_valid():
            try:
                # Get form data
                cutsheet_file = form.cleaned_data['cutsheet_file']  # Changed from pdf_file
                part_no = form.cleaned_data['part_no']
                name = form.cleaned_data['name']
                drawing_no = form.cleaned_data.get('drawing_no', '')
                
                # Get the company object
                company = None
                if company_name:
                    try:
                        company = Company.objects.get(name=company_name)
                    except Company.DoesNotExist:
                        messages.error(request, 'Selected company does not exist.')
                        return render(request, 'app2/upload_cutsheet1.html', {
                            'form': form,
                            'company_name': company_name,
                            'company_names': company_names,
                        })
                else:
                    # If no company is selected, you might want to handle this case
                    messages.error(request, 'Please select a company.')
                    return render(request, 'app2/upload_cutsheet1.html', {
                        'form': form,
                        'company_name': company_name,
                        'company_names': company_names,
                    })

                # Create and save the CutsheetCatalog instance
                cutsheet = CutsheetCatalog(
                    part_no=part_no,
                    name=name,
                    drawing_no=drawing_no,
                    file=cutsheet_file,
                    company=company
                )
                cutsheet.save()  # This will auto-detect file_type and save to media folder
                
                # Add success message
                messages.success(request, 'Cutsheet uploaded successfully!')
                
                # Redirect to cutsheet list page
                return redirect('cutsheet_list1')
                
            except Exception as e:
                messages.error(request, f'Error uploading cutsheet: {str(e)}')
        else:
            messages.error(request, 'Invalid form submission. Please check your inputs.')
    else:
        form = UploadCutsheet()

    return render(request, 'app2/upload_cutsheet1.html', {
        'form': form,
        'company_name': company_name,
        'company_names': company_names,
    })

def general_catalog_list(request):
    """Displays the list of General Catalog parts for the selected company."""
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    general_catalogs = GeneralCatalog.objects.filter(company=company)

    return render(request, 'app2/general_catalog_list.html', {
        'general_catalogs': general_catalogs,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })
    

@require_POST
def delete_general_catalog_items(request):
    """Delete selected general catalog items."""
    try:
        data = json.loads(request.body)
        item_ids = data.get('item_ids', [])
        
        if not item_ids:
            return JsonResponse({'success': False, 'message': 'No items selected'}, status=400)
        
        company_name = request.session.get('company_name')
        company = get_object_or_404(Company, name=company_name)
        
        # Delete only items belonging to the current company
        deleted_count = GeneralCatalog.objects.filter(
            id__in=item_ids,
            company=company
        ).delete()[0]
        
        return JsonResponse({
            'success': True,
            'message': f'Successfully deleted {deleted_count} item(s)',
            'deleted_count': deleted_count
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)
    
from django.views.decorators.clickjacking import xframe_options_exempt

@xframe_options_exempt
def view_3d_model(request, catalog_id):
    """Display the 3D model in a viewer instead of downloading"""
    catalog_item = get_object_or_404(GeneralCatalog, pk=catalog_id)
    
    if not catalog_item.glb_file:
        return HttpResponse("No 3D model available", status=404)
    
    return render(request, 'app2/3d_model_viewer.html', {
        'glb_file_url': catalog_item.glb_file.url,
        'catalog_item': catalog_item
    })
    
def cutsheet_list(request):
    """Displays the list of Cutsheet Catalog drawings for the selected company."""
    company_name = request.session.get('company_name')
    company = get_object_or_404(Company, name=company_name)

    cutsheets = CutsheetCatalog.objects.filter(company=company)

    return render(request, 'app2/cutsheet_list1.html', {
        'cutsheets': cutsheets,
        'company_name': company_name,
        'company_names': [(c.name, c.name) for c in Company.objects.all()],
    })
    
    
@require_POST
def delete_cutsheet_items(request):
    """Delete selected cutsheet items."""
    try:
        data = json.loads(request.body)
        item_ids = data.get('item_ids', [])
        
        if not item_ids:
            return JsonResponse({'success': False, 'message': 'No items selected'}, status=400)
        
        company_name = request.session.get('company_name')
        company = get_object_or_404(Company, name=company_name)
        
        # Delete only items belonging to the current company
        deleted_count = CutsheetCatalog.objects.filter(
            id__in=item_ids,
            company=company
        ).delete()[0]
        
        return JsonResponse({
            'success': True,
            'message': f'Successfully deleted {deleted_count} cutsheet(s)',
            'deleted_count': deleted_count
        })
    
    except Exception as e:
        return JsonResponse({'success': False, 'message': str(e)}, status=500)

    
from django.http import FileResponse

def view_general_catalog_file(request, pk):
    catalog_item = get_object_or_404(GeneralCatalog, pk=pk)
    file_path = catalog_item.file.path

    if not os.path.exists(file_path):
        raise Http404("File not found")

    extension = os.path.splitext(file_path)[1].lower()

    try:
        # PDF - direct view
        if extension == '.pdf':
            mime_type = 'application/pdf'
            return FileResponse(open(file_path, 'rb'), content_type=mime_type)
        
        # Text files - display with styling
        elif extension == '.txt':
            with open(file_path, 'r') as f:
                content = f.read()
            return render(request, 'app2/catalog_file_display1.html', {
                'content': content,
                'file_type': 'text',
                'file_name': catalog_item.file.name,
                'title': f"General Catalog: {catalog_item.part_no}"
            })
        
        # CSV/Excel - display as HTML table
        elif extension in ['.csv', '.xlsx', '.xls']:
            df = pd.read_csv(file_path) if extension == '.csv' else pd.read_excel(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/catalog_file_display1.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': catalog_item.file.name,
                'title': f"General Catalog: {catalog_item.part_no}"
            })
        
        # Fallback - download
        else:
            return FileResponse(open(file_path, 'rb'), as_attachment=True)

    except Exception as e:
        messages.error(request, f"Error viewing file: {str(e)}")
        return redirect('general_catalog_list')


import pandas as pd  # Ensure this import is at the top of your views.py file

def view_cutsheet_file(request, pk):
    cutsheet = get_object_or_404(CutsheetCatalog, pk=pk)
    file_path = cutsheet.file.path

    if not os.path.exists(file_path):
        raise Http404("File not found")

    extension = os.path.splitext(file_path)[1].lower()

    try:
        # PDF/Images - direct view
        if extension in ['.pdf', '.png', '.jpg', '.jpeg']:
            if extension == '.pdf':
                mime_type = 'application/pdf'
            else:
                mime_type = f'image/{extension[1:]}'  # 'image/png', 'image/jpg'
            return FileResponse(open(file_path, 'rb'), content_type=mime_type)
        
        # Word - extract text
        elif extension == '.docx':
            doc = Document(file_path)
            content = "\n".join([para.text for para in doc.paragraphs])
            return render(request, 'app2/catalog_file_display1.html', {
                'content': content,
                'file_type': 'text',
                'file_name': cutsheet.file.name,
                'title': f"Cutsheet: {cutsheet.drawing_no}"
            })
        
        # CSV/Excel - display as HTML table (inline in browser, like general_catalog)
        elif extension in ['.csv', '.xlsx', '.xls']:
            df = pd.read_csv(file_path) if extension == '.csv' else pd.read_excel(file_path)
            html_table = df.to_html(classes='data-table', index=False, escape=False)
            return render(request, 'app2/catalog_file_display1.html', {
                'content': html_table,
                'file_type': 'table',
                'file_name': cutsheet.file.name,
                'title': f"Cutsheet: {cutsheet.drawing_no}"
            })
        
        # Fallback - download
        else:
            return FileResponse(open(file_path, 'rb'), as_attachment=True)

    except Exception as e:
        messages.error(request, f"Error viewing file: {str(e)}")
        return redirect('cutsheet_list')