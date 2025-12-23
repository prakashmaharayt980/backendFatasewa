from products.exceptions import BaseAPIView
from rest_framework.response import Response
from products.serializers import VendorSerializer
from rest_framework import status
from products.models import Vendor
from django.shortcuts import get_object_or_404
from products.pagination import ProductsPagination

class CreateVendorAPIView(BaseAPIView):
    def post(self, request):
        serializer = VendorSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

class GetAllVendorAPIView(BaseAPIView):
    def get(self, request):
        vendors = Vendor.objects.all()
        
        # Filtering
        status_filter = request.query_params.get('status')
        if status_filter and status_filter != 'all':
            vendors = vendors.filter(status=status_filter)
            
        search_query = request.query_params.get('search')
        if search_query:
            vendors = vendors.filter(name__icontains=search_query)

        paginator = ProductsPagination()
        page = paginator.paginate_queryset(vendors, request)
        serializer = VendorSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)

class GetVendorByIdAPIView(BaseAPIView):
    def get(self, request, pk):
        vendor = get_object_or_404(Vendor, pk=pk)
        return Response(VendorSerializer(vendor).data)

class UpdateVendorAPIView(BaseAPIView):
    def put(self, request, pk):
        vendor = get_object_or_404(Vendor, pk=pk)
        serializer = VendorSerializer(vendor, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data)

class DeleteVendorAPIView(BaseAPIView):
    def delete(self, request, pk):
        vendor = get_object_or_404(Vendor, pk=pk)
        vendor.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)