from rest_framework.views import APIView
from django.db import transaction
from rest_framework.response import Response
from tools.models import PaymentGateway
from rest_framework import status
import logging


logger = logging.getLogger(__name__)

class PaymentGatewayCreateAPIView(APIView):
    permission_classes = []

    @transaction.atomic
    def post(self, request):
        try:
            data = request.data

            gateway_name = data.get("gateway_name")
            gateway_type = data.get("type")
            is_active = data.get("is_active", True)
            logo = request.FILES.get("logo")

            if not gateway_name or not gateway_type:
                return Response(
                    {"message": "gateway_name and type are required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if PaymentGateway.objects.filter(gateway_name__iexact=gateway_name).exists():
                return Response(
                    {"message": "Payment gateway already exists"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            gateway = PaymentGateway.objects.create(
                gateway_name=gateway_name,
                type=gateway_type,
                logo=logo,
                is_active=is_active
            )

            return Response(
                {
                    "message": "Payment gateway created successfully",
                    "id": gateway.id,
                    "gateway_name": gateway.gateway_name
                },
                status=status.HTTP_201_CREATED
            )

        except Exception:
            logger.error("Payment gateway creation failed", exc_info=True)
            return Response(
                {"message": "Internal Server Error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class PaymentGatewayListAPIView(APIView):

    def get(self, request):
        is_active = request.query_params.get("is_active")

        qs = PaymentGateway.objects.all()

        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")

        data = [
            {
                "id": gateway.id,
                "gateway_name": gateway.gateway_name,
                "type": gateway.type,
                "logo": gateway.logo.url if gateway.logo else None,
                "is_active": gateway.is_active
            }
            for gateway in qs
        ]

        return Response(data, status=status.HTTP_200_OK)



class PaymentGatewayDetailAPIView(APIView):
    permission_classes = []

    def get(self, request, pk):
        try:
            gateway = PaymentGateway.objects.get(reference_id=pk)

            return Response(
                {
                    "id": gateway.reference_id,
                    "gateway_name": gateway.gateway_name,
                    "type": gateway.type,
                    "logo": gateway.logo.url if gateway.logo else None,
                    "is_active": gateway.is_active
                },
                status=status.HTTP_200_OK
            )

        except PaymentGateway.DoesNotExist as e:
            logger.error(str(e),exc_info=True)
            return Response(
                {"message": "Payment gateway not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        except Exception as e:
            logger.error(str(e),exc_info=True)
            error_msg = {
                "message": "Internal Server Error"
            }
            return Response(error_msg,status=status.HTTP_500_INTERNAL_SERVER_ERROR)



class PaymentGatewayUpdateAPIView(APIView):
    permission_classes = []

    @transaction.atomic
    def put(self, request, pk):
        try:
            gateway = PaymentGateway.objects.get(reference_id=pk)

            data = request.data

            gateway.gateway_name = data.get("gateway_name", gateway.gateway_name)
            gateway.type = data.get("type", gateway.type)
            gateway.is_active = data.get("is_active", gateway.is_active)

            if "logo" in request.FILES:
                gateway.logo = request.FILES.get("logo")

            gateway.save()

            return Response(
                {"message": "Payment gateway updated successfully"},
                status=status.HTTP_200_OK
            )

        except PaymentGateway.DoesNotExist as e:
            logger.error(str(e),exc_info=True)
            return Response(
                {"message": "Payment gateway not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception:
            logger.error("Payment gateway update failed", exc_info=True)
            return Response(
                {"message": "Internal Server Error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class PaymentGatewayDeleteAPIView(APIView):
    permission_classes = []

    def delete(self, request, pk):
        try:
            gateway = PaymentGateway.objects.get(reference_id=pk)
            gateway.is_active = False
            gateway.delete()
            gateway.save()

            return Response(
                {"message": "Payment gateway disabled successfully"},
                status=status.HTTP_200_OK
            )

        except PaymentGateway.DoesNotExist as e:
            logger.error(str(e),exc_info=True)
            return Response(
                {"message": "Payment gateway not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(str(e), exc_info=True)
            return Response(
                {"message": "Internal Server Error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

           