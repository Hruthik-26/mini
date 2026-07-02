from django.contrib import admin
from .models import Employee

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = (
        'employee_id', 
        'full_name', 
        'email', 
        'phone', 
        'department', 
        'designation', 
        'status', 
        'date_of_joining'
    )
    
    list_filter = (
        'status', 
        'department', 
        'gender', 
        'date_of_joining'
    )
    
    search_fields = (
        'full_name', 
        'employee_id', 
        'email', 
        'department', 
        'designation'
    )
    
    ordering = ('-created_at',)
    
    readonly_fields = ('employee_id', 'created_at', 'updated_at')
    
    fieldsets = (
        ('System Identifiers', {
            'fields': ('employee_id',)
        }),
        ('Personal Information', {
            'fields': ('full_name', 'gender', 'profile_photo', 'address')
        }),
        ('Contact Information', {
            'fields': ('email', 'phone')
        }),
        ('Professional Details', {
            'fields': ('department', 'designation', 'salary', 'date_of_joining', 'status')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
