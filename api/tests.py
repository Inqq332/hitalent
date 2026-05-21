import pytest
from rest_framework.test import APIClient
from api.models import Department, Employee

@pytest.fixture
def api_client():
    return APIClient()

@pytest.mark.django_db
def test_create_department(api_client):
    response = api_client.post('/api/departments/', {'name': 'Test Dept'})
    assert response.status_code == 201
    assert response.data['name'] == 'Test Dept'

@pytest.mark.django_db
def test_create_employee(api_client):
    dept = Department.objects.create(name='Test Dept')
    response = api_client.post(f'/api/departments/{dept.id}/employees/', {
        'full_name': 'John Doe',
        'position': 'Manager'
    })
    assert response.status_code == 201
    assert response.data['full_name'] == 'John Doe'
    assert response.data['department'] == dept.id

@pytest.mark.django_db
def test_department_hierarchy(api_client):
    root = Department.objects.create(name='Root')
    child = Department.objects.create(name='Child', parent=root)
    Employee.objects.create(full_name='Emp', position='Dev', department=child)
    
    response = api_client.get(f'/api/departments/{root.id}/?depth=1')
    assert response.status_code == 200
    assert len(response.data['children']) == 1
    assert response.data['children'][0]['name'] == 'Child'
    assert len(response.data['children'][0]['employees']) == 1
