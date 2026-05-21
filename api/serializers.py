from rest_framework import serializers
from .models import Department, Employee

class EmployeeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Employee
        fields = ['id', 'department', 'full_name', 'position', 'hired_at', 'created_at']
        read_only_fields = ['id', 'created_at']

class DepartmentSerializer(serializers.ModelSerializer):
    parent_id = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all(), 
        source='parent', 
        required=False, 
        allow_null=True
    )

    class Meta:
        model = Department
        fields = ['id', 'name', 'parent_id', 'created_at']
        read_only_fields = ['id', 'created_at']

class DepartmentDetailSerializer(serializers.ModelSerializer):
    employees = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = ['id', 'name', 'parent', 'created_at', 'employees', 'children']

    def get_employees(self, obj):
        employees = obj.employees.all().order_by('full_name')
        return EmployeeSerializer(employees, many=True).data

    def to_representation(self, instance):
        representation = super().to_representation(instance)
        include_employees = self.context.get('include_employees', True)
        if not include_employees:
            representation.pop('employees', None)
        return representation

    def get_children(self, obj):
        depth = self.context.get('depth', 1)
        if depth <= 0:
            return []
        new_context = self.context.copy()
        new_context['depth'] = depth - 1
        children = obj.children.all()
        return DepartmentDetailSerializer(children, many=True, context=new_context).data
