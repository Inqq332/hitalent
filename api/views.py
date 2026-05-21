from rest_framework import viewsets, status, response
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
from .models import Department, Employee
from .serializers import DepartmentSerializer, EmployeeSerializer, DepartmentDetailSerializer
from django.db import transaction

from drf_spectacular.utils import extend_schema, OpenApiParameter
from drf_spectacular.types import OpenApiTypes

@api_view(['GET'])
def health_check(request):
    return Response({"status": "ok", "message": "Django REST Framework is working!"})

class DepartmentViewSet(viewsets.ModelViewSet):
    queryset = Department.objects.all()
    serializer_class = DepartmentSerializer

    def get_serializer_class(self):
        if self.action in ['retrieve', 'list']:
            return DepartmentDetailSerializer
        return DepartmentSerializer

    def get_serializer_context(self):
        context = super().get_serializer_context()
        if not self.request:
            return context
            
        try:
            depth = int(self.request.query_params.get('depth', 1))
            depth = min(max(depth, 0), 5)
        except (ValueError, TypeError):
            depth = 1
        
        include_employees = self.request.query_params.get('include_employees', 'true').lower() == 'true'
        
        context.update({
            'depth': depth,
            'include_employees': include_employees
        })
        return context

    @extend_schema(
        parameters=[
            OpenApiParameter("depth", OpenApiTypes.INT, description="Глубина вложенности (0-5)", default=1),
            OpenApiParameter("include_employees", OpenApiTypes.BOOL, description="Включить сотрудников", default=True),
        ]
    )
    def list(self, request, *args, **kwargs):
        # Если запрашивается глубина, обычно хотят видеть дерево от корня
        depth_param = request.query_params.get('depth')
        queryset = self.get_queryset()
        
        if depth_param is not None:
            queryset = queryset.filter(parent__isnull=True)
            
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)

    @extend_schema(
        parameters=[
            OpenApiParameter("depth", OpenApiTypes.INT, description="Глубина вложенности (0-5)", default=1),
            OpenApiParameter("include_employees", OpenApiTypes.BOOL, description="Включить сотрудников", default=True),
        ]
    )
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    @action(detail=True, methods=['post'], url_path='employees')
    def create_employee(self, request, pk=None):
        department = self.get_object()
        data = request.data.copy()
        data['department'] = department.id
        
        serializer = EmployeeSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        mode = request.query_params.get('mode', 'cascade')
        
        if mode == 'reassign':
            reassign_to_id = request.query_params.get('reassign_to_department_id')
            if not reassign_to_id:
                return Response(
                    {"error": "reassign_to_department_id is required when mode is 'reassign'"},
                    status=status.HTTP_400_BAD_REQUEST
                )         
            reassign_to_dept = get_object_or_404(Department, id=reassign_to_id)
            if reassign_to_dept.id == instance.id:
                 return Response(
                    {"error": "Cannot reassign employees to the department being deleted"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            with transaction.atomic():
                instance.employees.all().update(department=reassign_to_dept)
                instance.delete()
        else:
            instance.delete()
            
        return Response(status=status.HTTP_204_NO_CONTENT)
