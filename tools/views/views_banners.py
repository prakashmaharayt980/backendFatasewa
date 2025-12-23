from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny

from tools.models import Banner
from tools.serializers import BannerListSerializer,BannerCreateUpdateSerializer,BannerReadSerializer
from tools.pagination import BannerPagination
from rest_framework import status
from django.shortcuts import get_object_or_404


class BannerListAPIView(APIView):
    permission_classes = [AllowAny]
    pagination_class = BannerPagination

    def get(self, request):
        queryset = Banner.objects.filter(is_active=True)

        # position = request.query_params.get("position")
        # if position:
        #     queryset = queryset.filter(position__code=position)

        # queryset = queryset.order_by("position", "order")

        paginator = self.pagination_class()
        page = paginator.paginate_queryset(queryset, request)

        serializer = BannerListSerializer(page, many=True)
        return paginator.get_paginated_response(serializer.data)


class BannerCreateAPIView(APIView):
    # permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request):
        serializer = BannerCreateUpdateSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Banner created successfully"},
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
class BannerFindByIdAPIView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, pk):
        banner = get_object_or_404(Banner, pk=pk, status="active")
        serializer = BannerReadSerializer(banner)
        return Response(serializer.data)


class BannerUpdateAPIView(APIView):
    # permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, pk):
        banner = get_object_or_404(Banner, pk=pk)
        serializer = BannerCreateUpdateSerializer(banner, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {"message": "Banner updated successfully"}
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class BannerDeleteAPIView(APIView):
    # permission_classes = [IsAuthenticated, IsAdminUser]

    def post(self, request, pk):
        banner = get_object_or_404(Banner, pk=pk)
        banner.delete()
        return Response(
            {"message": "Banner deleted successfully"},
            status=status.HTTP_204_NO_CONTENT
        )
