from django.urls import path
from . import views  # Ensure you're importing views properly
from django.conf import settings
from django.conf.urls.static import static
from .views import BulkUploadGLB,CompanyListAPIView

urlpatterns = [
    path('search/', views.search_view, name='search'),
    path('home/', views.home, name='home'),  # Ensure you have a valid view  
    path('blank_page/', views.blank_page, name='blank_page'),
    path('v1/', views.v1, name='v1'),
    path('get-assemblies/<str:str_number>/', views.get_assemblies_for_str, name='get_assemblies_for_str'),
    path('get-parts/<int:assembly_id>/', views.get_parts_for_assembly, name='get_parts_for_assembly'),

    path('v2/', views.v2, name='v2'),
    path('v3/', views.v3, name='v3'),
    path('v4/', views.v4, name='v4'),
    path('v5/', views.v5, name='v5'),
    path('v6/', views.v6, name='v6'),
    path('v7/', views.v7, name='v7'),
    path('v8/', views.v8, name='v8'),
    path('tab2/', views.tab2, name='tab2'),
    path('tab3/', views.tab3, name='tab3'),
    path('tab4/', views.tab4, name='tab4'),
    #path('tab5/', views.tab5, name='tab5'),
    path('upload_cutsheet/', views.upload_cutsheet, name='upload_cutsheet'),
    path('delete_material_order/', views.delete_material_order, name='delete_material_order'),
    # path('c1/', views.c1, name='c1'),
    path('c2/', views.c2, name='c2'),
    path('hardwareform/', views.hardware_form, name='hardware_form'),
    path('check_hardware_exists/', views.check_hardware_exists, name='check_hardware_exists'),
    path('get_hardware_details/', views.get_hardware_details, name='get_hardware_details'),

    path('get_subcategories_csv/', views.get_subcategories_csv, name='get_subcategories_csv'),

    path('c3/', views.c3, name='c3'),
    path('c4/', views.c4, name='c4'),
    path('c5/', views.c5, name='c5'),
    path('a1/',views.a1, name='a1'),
    path('add_glb_model/', views.add_glb_model, name='add_glb_model'),

    path('compare_models/', views.compare_models, name='compare_models'),
    path('get_model_dimensions/', views.get_model_dimensions, name='get_model_dimensions'),
    path('a2/',views.a2, name='a2'),
    path('check_same_dimensions/', views.check_same_dimensions, name='check_same_dimensions'),
    path('a3/',views.a3, name='a3'),
    path('check-strength/', views.check_strength, name='check_strength'),

    path('a4/',views.a4, name='a4'),
    path('a5/',views.a5, name='a5'),
    path('add_str/', views.add_str, name='add_str'),
    path('add_material/', views.add_material, name='add_material'),
    
    path('material_order/', views.get_material, name='get_material'),
    path('assembly/view-file/<int:pk>/',views.view_assembly_file,name='view_assembly_file'),
    path('edit_material/<int:pk>/', views.edit_material, name='edit_material'),
    path('delete_material/<int:pk>/', views.delete_material, name='delete_material'),
    path('c1/', views.save_assembly, name='c1'),
    path('get_assembly/', views.get_assembly, name='get_assembly'),
    path('hardware/dimensions/', views.get_hardware_dimensions, name='hardware-dimensions-by-name'),
    path('save_dimensions/', views.save_dimensions, name='save_dimensions'),
    path('add_3d_model/', views.add_3d_model, name='add_3d_model'),
    path('get_3d_models/', views.get_3d_models_by_type, name='get_3d_models'),
    path('edit-3d-model/', views.edit_3d_model_list, name='edit_3d_model_list'),
    path('edit-3d-model/<int:model_id>/', views.edit_3d_model, name='edit_3d_model'),
    path('api/assembly-details/<int:model_id>/', views.get_assembly_details, name='get_assembly_details'),
    path('api/delete-3d-model/<int:model_id>/', views.delete_3d_model, name='delete_3d_model'),
    path('bulk_upload_glb/', BulkUploadGLB.as_view()),
    path('companies/', CompanyListAPIView.as_view(), name='company-list'),
    # Keep your existing ID-based URL if needed elsewhere

    #path('upload/', views.upload_cutsheet, name='upload_cutsheet'),
    #path('cutsheet_list/', views.cutsheet_list, name='cutsheet_list'),
    path('tab6/', views.catalog_list, name='tab6'),
    path('upload/', views.upload_catalog, name='upload_catalog'),
    path('view-catalog-file/<int:pk>/', views.view_catalog_file, name='view_catalog_file'),

    path('hardware/', views.hardware_list, name='hardware_list'),
    path('hardware/delete-items/', views.delete_hardware_items, name='delete_hardware_items'),
    path('upload_hardware/', views.upload_hardware, name='upload_hardware'),
    path('hardware/view-file/<int:pk>/', views.view_hardware_file, name='view_hardware_file'),
    path('tab5/', views.add_removals, name='tab5'),
    path('get_part_description/', views.get_part_description, name='get_part_description'),

    path('view_removals/', views.view_removals, name='view_removals'),
    path('coversheet/', views.coversheet_list, name='coversheet_list'),
    path('view_coversheet_file/<int:pk>/', views.view_coversheet_file, name='view_coversheet_file'),
    path('upload_coversheet/', views.upload_coversheet, name='upload_coversheet'),
    path('edit_assembly_part/<int:part_id>/', views.edit_assembly_part, name='edit_assembly_part'),
    path('add_assembly_part/<int:assembly_idd>/', views.add_assembly_part, name='add_assembly_part'),
    path('get-part-description/', views.get_part_description, name='get_part_description'),
    path('assembly-part/<int:pk>/view-cutsheet/', views.view_assembly_cutsheet, name='view_assembly_cutsheet'),
    path('clear-highlight/<int:material_order_id>/', views.clear_highlight, name='clear_highlight'),
    path('assembly/', views.import_assembly_list, name='assembly_list'),
    path('assembly/upload/', views.upload_import_assembly, name='upload_assembly'),
    path('view_import_assembly_file/<int:pk>/', views.view_import_assembly_file, name='view_import_assembly_file'),


    path('', views.company_view, name='companies'),
    path('add_company/', views.add_company, name='add_company'),
    path('edit_company/<int:pk>/', views.edit_company, name='edit_company'), 
    path('delete_company/<int:pk>/', views.delete_company, name='delete_company'),
    
    path('general-catalog/', views.general_catalog_list, name='general_catalog_list'),
    path('general-catalog/delete-items/', views.delete_general_catalog_items, name='delete_general_catalog_items'),
    path('view-3d-model/<int:catalog_id>/', views.view_3d_model, name='view_3d_model'),

    path('upload-general-catalog/', views.upload_general_catalog, name='upload_general_catalog'),
    path('view-general-catalog-file/<int:pk>/', views.view_general_catalog_file, name='view_general_catalog_file'),
    path('edit-general-catalog/<int:pk>/', views.edit_general_catalog, name='edit_general_catalog'),

    
    path('cutsheet-catalog/', views.cutsheet_list, name='cutsheet_list1'),
    path('upload-cutsheet/', views.upload_cutsheet, name='upload_cutsheet'),
    path('cutsheet/delete-items/', views.delete_cutsheet_items, name='delete_cutsheet_items'),
    path('view-cutsheet-file/<int:pk>/', views.view_cutsheet_file, name='view_cutsheet_file'),

] 
if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATICFILES_DIRS[0])
