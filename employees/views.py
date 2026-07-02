from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Count
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from .models import Employee
from .forms import EmployeeForm

def login_view(request):
    """
    Handles administrator authentication.
    Redirects to dashboard if already authenticated.
    """
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            auth_login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    
    # Apply Bootstrap form class to authentication fields
    for field in form.fields.values():
        field.widget.attrs.update({'class': 'form-control'})
        
    return render(request, 'login.html', {'form': form})

def logout_view(request):
    """
    Logs out the administrator and redirects to the login screen.
    """
    auth_logout(request)
    messages.info(request, "You have been successfully logged out.")
    return redirect('login')

@login_required
def dashboard_view(request):
    """
    Admin dashboard display containing metrics and list of recently added employees.
    """
    total_employees = Employee.objects.count()
    active_employees = Employee.objects.filter(status='Active').count()
    inactive_employees = Employee.objects.filter(status='Inactive').count()
    
    # Calculate total unique departments
    total_departments = Employee.objects.values('department').distinct().count()
    
    # Get last 5 recently added employees
    recent_employees = Employee.objects.all().order_by('-created_at')[:5]
    
    # Breakdown of departments for visualization
    dept_stats = Employee.objects.values('department').annotate(count=Count('id')).order_by('-count')
    
    context = {
        'total_employees': total_employees,
        'active_employees': active_employees,
        'inactive_employees': inactive_employees,
        'total_departments': total_departments,
        'recent_employees': recent_employees,
        'dept_stats': dept_stats,
    }
    return render(request, 'dashboard.html', context)

@login_required
def employee_list_view(request):
    """
    Displays a list of employees. Supports multi-field searching, sorting, and pagination.
    """
    query = request.GET.get('q', '')
    sort_by = request.GET.get('sort', '-created_at')
    
    # Restrict allowed sorting attributes to avoid SQL injection / invalid queries
    allowed_sort = ['employee_id', '-employee_id', 'full_name', '-full_name', 
                    'department', '-department', 'designation', '-designation', 
                    'salary', '-salary', 'status', '-status', 'date_of_joining', '-date_of_joining']
    if sort_by not in allowed_sort:
        sort_by = '-created_at'

    queryset = Employee.objects.all().order_by(sort_by)

    # Apply search filter if present
    if query:
        queryset = queryset.filter(
            Q(full_name__icontains=query) |
            Q(employee_id__icontains=query) |
            Q(department__icontains=query) |
            Q(designation__icontains=query)
        )

    # Implement pagination: 5 employees per page
    paginator = Paginator(queryset, 5)
    page_number = request.GET.get('page')
    try:
        page_obj = paginator.get_page(page_number)
    except PageNotAnInteger:
        page_obj = paginator.page(1)
    except EmptyPage:
        page_obj = paginator.page(paginator.num_pages)

    context = {
        'page_obj': page_obj,
        'query': query,
        'sort_by': sort_by,
        'total_count': queryset.count(),
    }
    return render(request, 'employees/list.html', context)

@login_required
def employee_detail_view(request, pk):
    """
    Detailed profile summary for an individual employee record.
    """
    employee = get_object_or_404(Employee, pk=pk)
    return render(request, 'employees/detail.html', {'employee': employee})

@login_required
def employee_add_view(request):
    """
    Inserts a new employee record. Handles file uploads for profile photos.
    """
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES)
        if form.is_valid():
            employee = form.save()
            messages.success(request, f"Employee {employee.full_name} Added Successfully!")
            return redirect('employee_list')
        else:
            messages.error(request, "Failed to add employee. Please correct the errors below.")
    else:
        form = EmployeeForm()
    return render(request, 'employees/add.html', {'form': form})

@login_required
def employee_edit_view(request, pk):
    """
    Modifies an existing employee record.
    """
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        form = EmployeeForm(request.POST, request.FILES, instance=employee)
        if form.is_valid():
            form.save()
            messages.success(request, f"Employee {employee.full_name} Updated Successfully!")
            return redirect('employee_detail', pk=employee.pk)
        else:
            messages.error(request, "Failed to update employee. Please check the fields.")
    else:
        form = EmployeeForm(instance=employee)
    return render(request, 'employees/edit.html', {'form': form, 'employee': employee})

@login_required
def employee_delete_view(request, pk):
    """
    Removes an employee record. Must be executed via POST command for safety.
    """
    employee = get_object_or_404(Employee, pk=pk)
    if request.method == 'POST':
        name = employee.full_name
        employee.delete()
        messages.success(request, f"Employee {name} Deleted Successfully!")
    return redirect('employee_list')

@login_required
def profile_view(request):
    """
    Renders details about the currently logged in administrator.
    """
    return render(request, 'profile.html')

def custom_404(request, exception=None):
    """
    Renders the custom 404 Error page.
    """
    return render(request, '404.html', status=404)
