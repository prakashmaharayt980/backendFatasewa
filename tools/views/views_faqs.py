from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from products.models import Category,Brand
from tools.models import FAQ


class FAQCreateAPIView(APIView):
    permission_classes = []

    def post(self, request):
        try:
            data = request.data

            question = data.get("question")
            answer = data.get("answer")
            faq_link = data.get("faqlink")


            faq_type = faq_link.get("type")
            # category_ref = data.get("category")
            # brand_ref = data.get("brand")
            reference_id = faq_link.get("id")

            if not all([question, answer, faq_type]):
                return Response(
                    {"message": "question, answer and faq_type are required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            category = None
            brand = None

            if not reference_id:
                return Response(
                    {"message": " required"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if faq_type == "categories":
                category = Category.objects.get(reference_id=reference_id)

            if faq_type == "brands":
                brand = Brand.objects.get(reference_id=reference_id)

            faq = FAQ.objects.create(
                question=question,
                answer=answer,
                faq_type=faq_type,
                category=category,
                brand=brand
            )

            return Response(
                {"message": "FAQ created successfully", "faq_id": faq.reference_id},
                status=status.HTTP_201_CREATED
            )

        except Category.DoesNotExist:
            return Response({"message": "Invalid category"}, status=400)
        except Brand.DoesNotExist:
            return Response({"message": "Invalid brand"}, status=400)
        except Exception:
            return Response({"message": "Internal Server Error"}, status=500)



class FAQListAPIView(APIView):

    def get(self, request):
        faq_type = request.query_params.get("faq_type")
        category_ref = request.query_params.get("category")
        brand_ref = request.query_params.get("brand")

        qs = FAQ.objects.filter(is_active=True)

        if faq_type:
            qs = qs.filter(faq_type=faq_type)

        if category_ref:
            qs = qs.filter(category__reference_id=category_ref)

        if brand_ref:
            qs = qs.filter(brand__reference_id=brand_ref)

        data = [
            {
                "id": faq.reference_id,
                "question": faq.question,
                "answer": faq.answer,
                "faq_type": faq.faq_type,
                "category": faq.category.name if faq.category else None,
                "brand": faq.brand.name if faq.brand else None
            }
            for faq in qs
        ]

        return Response(data, status=200)


class FAQUpdateAPIView(APIView):
    permission_classes = []

    def put(self, request, pk):
        try:
            faq = FAQ.objects.get(reference_id=pk)

            data = request.data

            question = data.get("question",faq.question)
            answer = data.get("answer",faq.answer)
            is_active = data.get("is_active",faq.is_active)
            faq_type = data.get("faq_type",faq.faq_type)
            category_id = data.get("category_id",faq.category_id)
            brand_id = data.get("brand_id",faq.brand_id)

            faq.question = question
            faq.answer = answer
            faq.is_active = is_active
            faq.faq_type = faq_type

            category = None
            brand = None

            if faq_type == "CATEGORY":
                category = Category.objects.get(reference_id=category_id)
            elif faq_type == "BRAND":
                brand = Brand.objects.get(reference_id=brand_id)
            
            faq.brand = brand
            faq.category = category
            faq.save()


            return Response({"message": "FAQ updated"}, status=status.HTTP_200_OK)

        except FAQ.DoesNotExist:
            return Response({"message": "FAQ not found"}, status=status.HTTP_404_NOT_FOUND)
        
        except Exception as e:
            return Response({'message': 'Internal Server Error'},status=status.HTTP_500_INTERNAL_SERVER_ERROR)




class FAQDeleteAPIView(APIView):
    permission_classes = []


    def delete(self, request, pk):
        try:
            faq = FAQ.objects.get(reference_id=pk)
            faq.is_active = False
            faq.delete()
            faq.save()
            return Response({"message": "FAQ deleted"}, status=200)

        except FAQ.DoesNotExist:
            return Response({"message": "FAQ not found"}, status=404)
