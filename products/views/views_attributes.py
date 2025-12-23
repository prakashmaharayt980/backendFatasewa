from products.exceptions import BaseAPIView
from rest_framework.response import Response
from rest_framework import status
from products.serializers import AttributeSerializer, AttributeGroupSerializer
from products.models import Attribute, AttributeGroup
from django.shortcuts import get_object_or_404
from products.pagination import ProductsPagination

class CreateAttributeAPIView(BaseAPIView):
    def post(self, request):
        serializer = AttributeSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class GetAllAttributeAPIView(BaseAPIView):
    def get(self, request):
        attributes = Attribute.objects.all().order_by('-id')
        
        search = request.query_params.get('search')
        if search:
            attributes = attributes.filter(name__icontains=search)
            
        paginator = ProductsPagination()
        page = paginator.paginate_queryset(attributes, request)
        serializer = AttributeSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

class GetAttributeByIdAPIView(BaseAPIView):
    def get(self, request, pk):
        attribute = get_object_or_404(Attribute, pk=pk)
        return Response(AttributeSerializer(attribute).data)

class UpdateAttributeAPIView(BaseAPIView):
    def put(self, request, pk):
        attribute = get_object_or_404(Attribute, pk=pk)
        serializer = AttributeSerializer(attribute, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

class DeleteAttributeAPIView(BaseAPIView):
    def delete(self, request, pk):
        attribute = get_object_or_404(Attribute, pk=pk)
        attribute.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

# =====================
# ATTRIBUTE GROUPS
# =====================

class CreateAttributeGroupAPIView(BaseAPIView):
    def post(self, request):
        serializer = AttributeGroupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class GetAllAttributeGroupAPIView(BaseAPIView):
    def get(self, request):
        groups = AttributeGroup.objects.all().order_by('-id')
        
        category_id = request.query_params.get('category')
        if category_id:
            groups = groups.filter(categories__id=category_id)
            
        paginator = ProductsPagination()
        page = paginator.paginate_queryset(groups, request)
        serializer = AttributeGroupSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

class GetAttributeGroupByIdAPIView(BaseAPIView):
    def get(self, request, pk):
        group = get_object_or_404(AttributeGroup, pk=pk)
        return Response(AttributeGroupSerializer(group).data)

class UpdateAttributeGroupAPIView(BaseAPIView):
    def put(self, request, pk):
        group = get_object_or_404(AttributeGroup, pk=pk)
        serializer = AttributeGroupSerializer(group, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

class DeleteAttributeGroupAPIView(BaseAPIView):
    def delete(self, request, pk):
        group = get_object_or_404(AttributeGroup, pk=pk)
        group.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
