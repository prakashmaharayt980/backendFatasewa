from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction
import logging

from tools.models import EMIBank

logger = logging.getLogger(__name__)


class EMIBankCreateAPIView(APIView):
    permission_classes = []

    @transaction.atomic
    def post(self, request):
        try:
            data = request.data

            name = data.get("name")
            interest_rate = data.get("interest_rate")
            tenure = data.get("tenure")
            is_active = data.get("is_active", True)
            logo = request.FILES.get("logo")

            if not all([name, interest_rate, tenure]):
                return Response(
                    {"message": "name, interest_rate and tenure are required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if EMIBank.objects.filter(name__iexact=name).exists():
                return Response(
                    {"message": "EMI Bank already exists"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            emi_bank = EMIBank.objects.create(
                name=name,
                interest_rate=interest_rate,
                tenure=tenure,
                is_active=is_active,
                logo=logo
            )

            return Response(
                {
                    "message": "EMI Bank created successfully",
                    "id": emi_bank.reference_id,
                    "name": emi_bank.name
                },
                status=status.HTTP_201_CREATED
            )

        except Exception:
            logger.error("EMI Bank creation failed", exc_info=True)
            return Response(
                {"message": "Internal Server Error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class EMIBankListAPIView(APIView):

    def get(self, request):
        is_active = request.query_params.get("is_active")

        qs = EMIBank.objects.all()

        if is_active is not None:
            qs = qs.filter(is_active=is_active.lower() == "true")

        data = [
            {
                "id": bank.reference_id,
                "name": bank.name,
                "interest_rate": bank.interest_rate,
                "tenure": bank.tenure,
                "logo": bank.logo.url if bank.logo else None,
                "is_active": bank.is_active
            }
            for bank in qs
        ]

        return Response(data, status=status.HTTP_200_OK)


class EMIBankDetailAPIView(APIView):
    permission_classes = []

    def get(self, request, pk):
        try:
            bank = EMIBank.objects.get(reference_id=pk)

            return Response(
                {
                    "id": bank.reference_id,
                    "name": bank.name,
                    "interest_rate": bank.interest_rate,
                    "tenure": bank.tenure,
                    "logo": bank.logo.url if bank.logo else None,
                    "is_active": bank.is_active
                },
                status=status.HTTP_200_OK
            )

        except EMIBank.DoesNotExist:
            return Response(
                {"message": "EMI Bank not found"},
                status=status.HTTP_404_NOT_FOUND
            )

class EMIBankUpdateAPIView(APIView):
    permission_classes = []

    @transaction.atomic
    def put(self, request, pk):
        try:
            bank = EMIBank.objects.get(reference_id=pk)

            data = request.data

            bank.name = data.get("name", bank.name)
            bank.interest_rate = data.get("interest_rate", bank.interest_rate)
            bank.tenure = data.get("tenure", bank.tenure)
            bank.is_active = data.get("is_active", bank.is_active)

            if "logo" in request.FILES:
                bank.logo = request.FILES.get("logo")

            bank.save()

            return Response(
                {"message": "EMI Bank updated successfully"},
                status=status.HTTP_200_OK
            )

        except EMIBank.DoesNotExist:
            return Response(
                {"message": "EMI Bank not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception:
            logger.error("EMI Bank update failed", exc_info=True)
            return Response(
                {"message": "Internal Server Error"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class EMIBankDeleteAPIView(APIView):
    permission_classes = []

    def delete(self, request, pk):
        try:
            bank = EMIBank.objects.get(reference_id=pk)
            bank.is_active = False
            bank.delete()
            bank.save()

            return Response(
                {"message": "EMI Bank disabled successfully"},
                status=status.HTTP_200_OK
            )

        except EMIBank.DoesNotExist:
            return Response(
                {"message": "EMI Bank not found"},
                status=status.HTTP_404_NOT_FOUND
            )
