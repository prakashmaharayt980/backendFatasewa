from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

from orders.models import Order
from orders.serializers import OrderCreateSerializer, OrderReadSerializer


class OrderCreateAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)
        if serializer.is_valid():
            order = serializer.save(
                user=request.user,
                status=Order.STATUS_PENDING
            )
            return Response(
                {
                    "message": "Order created",
                    "order_id": order.order_id
                },
                status=status.HTTP_201_CREATED
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


from rest_framework.permissions import IsAuthenticated, IsAdminUser


class OrderListAPIView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        status_filter = request.query_params.get("status")

        queryset = Order.objects.all()

        # normal users only see their orders
        if not request.user.is_staff:
            queryset = queryset.filter(user=request.user)

        if status_filter:
            queryset = queryset.filter(status=status_filter)

        serializer = OrderReadSerializer(queryset, many=True)
        return Response(serializer.data)


from django.shortcuts import get_object_or_404
from orders.serializers import OrderStatusUpdateSerializer


class OrderStatusUpdateAPIView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def put(self, request, order_id):
        order = get_object_or_404(Order, order_id=order_id)

        serializer = OrderStatusUpdateSerializer(
            data=request.data,
            context={"order": order}
        )

        if serializer.is_valid():
            order.status = serializer.validated_data["status"]
            order.save()
            return Response(
                {"message": "Order status updated"}
            )

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
