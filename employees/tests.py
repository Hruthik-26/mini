from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from .models import Employee
from .forms import EmployeeForm
import datetime

class EmployeeModelTest(TestCase):
    def test_employee_id_generation(self):
        """
        Verifies that custom employee IDs are auto-generated sequentially
        starting from EMP-1001.
        """
        emp1 = Employee.objects.create(
            full_name="John Doe",
            email="john@example.com",
            phone="+1234567890",
            department="IT",
            designation="Software Engineer",
            salary=85000.00,
            gender="Male",
            date_of_joining=datetime.date(2026, 1, 15),
            address="123 tech park",
            status="Active"
        )
        self.assertEqual(emp1.employee_id, "EMP-1001")

        emp2 = Employee.objects.create(
            full_name="Jane Smith",
            email="jane@example.com",
            phone="+1987654321",
            department="HR",
            designation="HR Manager",
            salary=75000.00,
            gender="Female",
            date_of_joining=datetime.date(2026, 2, 10),
            address="456 corporate street",
            status="Active"
        )
        self.assertEqual(emp2.employee_id, "EMP-1002")


class EmployeeFormTest(TestCase):
    def test_phone_validation_valid(self):
        """
        Form should validate correctly when phone number format is valid.
        """
        form_data = {
            'full_name': 'John Doe',
            'email': 'john@example.com',
            'phone': '+1234567890',
            'department': 'IT',
            'designation': 'Developer',
            'salary': 60000.00,
            'gender': 'Male',
            'date_of_joining': '2026-01-01',
            'address': 'Address description',
            'status': 'Active'
        }
        form = EmployeeForm(data=form_data)
        self.assertTrue(form.is_valid(), form.errors)

    def test_phone_validation_invalid(self):
        """
        Form should be invalid if the phone number contains alphabetical characters or is too short.
        """
        form_data = {
            'full_name': 'John Doe',
            'email': 'john@example.com',
            'phone': '123-abc-7890',  # contains letters
            'department': 'IT',
            'designation': 'Developer',
            'salary': 60000.00,
            'gender': 'Male',
            'date_of_joining': '2026-01-01',
            'address': 'Address description',
            'status': 'Active'
        }
        form = EmployeeForm(data=form_data)
        self.assertFalse(form.is_valid())
        self.assertIn('phone', form.errors)


class AccessControlTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_superuser(
            username='adminuser', 
            email='admin@test.com', 
            password='password123'
        )

    def test_anonymous_redirect(self):
        """
        Ensure unauthenticated requests are redirected to the login page.
        """
        routes = [
            reverse('dashboard'),
            reverse('employee_list'),
            reverse('employee_add'),
            reverse('employee_detail', args=[1]),
            reverse('profile')
        ]
        for route in routes:
            response = self.client.get(route)
            self.assertEqual(response.status_code, 302)
            self.assertIn('/login/', response.url)

    def test_authenticated_access(self):
        """
        Verify that logged-in administrators can access routes.
        """
        self.client.login(username='adminuser', password='password123')
        routes = [
            reverse('dashboard'),
            reverse('employee_list'),
            reverse('employee_add'),
            reverse('profile')
        ]
        for route in routes:
            response = self.client.get(route)
            self.assertEqual(response.status_code, 200)


class CRUDOperationsTest(TestCase):
    def setUp(self):
        self.client = Client()
        self.admin_user = User.objects.create_superuser(
            username='adminuser', 
            email='admin@test.com', 
            password='password123'
        )
        self.client.login(username='adminuser', password='password123')
        
        # Seed an employee
        self.employee = Employee.objects.create(
            full_name="Existing Employee",
            email="exist@example.com",
            phone="1234567890",
            department="Sales",
            designation="Sales Exec",
            salary=45000.00,
            gender="Other",
            date_of_joining=datetime.date(2026, 3, 1),
            address="Sales Head Office",
            status="Active"
        )

    def test_employee_creation(self):
        """
        Verify employee registration via POST request works.
        """
        post_data = {
            'full_name': 'New Joiner',
            'email': 'newjoiner@example.com',
            'phone': '9876543210',
            'department': 'Marketing',
            'designation': 'Content Creator',
            'salary': '50000.00',
            'gender': 'Female',
            'date_of_joining': '2026-06-01',
            'address': 'Marketing Dept Office',
            'status': 'Active'
        }
        response = self.client.post(reverse('employee_add'), data=post_data)
        self.assertEqual(response.status_code, 302)  # Redirects to list on success
        self.assertTrue(Employee.objects.filter(email='newjoiner@example.com').exists())

    def test_employee_update(self):
        """
        Verify editing an existing record.
        """
        edit_data = {
            'full_name': 'Updated Name',
            'email': 'exist@example.com',
            'phone': '9999999999',
            'department': 'Sales Development',  # modified
            'designation': 'Sales Manager',     # modified
            'salary': '55000.00',                # modified
            'gender': 'Other',
            'date_of_joining': '2026-03-01',
            'address': 'Sales Head Office',
            'status': 'Inactive'                # modified
        }
        response = self.client.post(reverse('employee_edit', args=[self.employee.pk]), data=edit_data)
        self.assertEqual(response.status_code, 302)
        
        self.employee.refresh_from_db()
        self.assertEqual(self.employee.full_name, "Updated Name")
        self.assertEqual(self.employee.department, "Sales Development")
        self.assertEqual(self.employee.status, "Inactive")

    def test_employee_deletion(self):
        """
        Verify employee deletion occurs when triggered via POST request.
        """
        # GET should redirect or not delete (here it redirects back to list)
        response = self.client.get(reverse('employee_delete', args=[self.employee.pk]))
        self.assertTrue(Employee.objects.filter(pk=self.employee.pk).exists())
        
        # POST deletes
        response = self.client.post(reverse('employee_delete', args=[self.employee.pk]))
        self.assertEqual(response.status_code, 302)
        self.assertFalse(Employee.objects.filter(pk=self.employee.pk).exists())


class ErrorPageTest(TestCase):
    def test_custom_404_view(self):
        """
        Verify that hitting a non-existent URL renders our custom 404 page.
        """
        response = self.client.get('/this-path-does-not-exist/')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')
