from django.contrib import admin
from .models import *
# Register your models here.

class SelectedHardwareAdmin(admin.ModelAdmin):
    list_display = ('name', 'part_type')
    fieldsets = (
        (None, {
            'fields': ('name', 'part_type', 'model_url')
        }),
        ('Dimensions (mm)', {
            'fields': (
                ('length', 'height', 'width'),
                ('j_dimension', 'radius', 'diameter'),
                ('b_dimension', 'f_dimension', 'pd_dimension'),
                ('d_dimension', 'c_dimension', 'bd_dimension'),
                ('t_diameter', 't_dimension', 's_dimension'),
                ('s_diameter', 'bd_diameter')
            ),
            'classes': ('collapse',)
        })
    )


admin.site.register(MaterialOrder1)
admin.site.register(StuNo)
admin.site.register(SelectedHardware,SelectedHardwareAdmin)
admin.site.register(AssemblyData)
admin.site.register(DeletedMaterialOrder)
admin.site.register(Catalog)
admin.site.register(Hardware)
admin.site.register(MaterialOrder2)
admin.site.register(Coversheet)
admin.site.register(Assembly)
admin.site.register(AssemblyPart)
admin.site.register(CreateHardware)
admin.site.register(Company)  
admin.site.register(Import_Assembly)
admin.site.register(GLBModel)
admin.site.register(PartCatalog)
admin.site.register(GeneralCatalog)
admin.site.register(CutsheetCatalog)
admin.site.register(Assembly3DModel)
