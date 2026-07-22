from rest_framework import filters, status, viewsets
from rest_framework.response import Response

from .models import Category, Recipe
from .serializers import CategorySerializer, RecipeSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all().order_by("id")
    serializer_class = CategorySerializer
    pagination_class = None

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.recipes.exists():
            return Response(
                {"detail": "このカテゴリを使用しているレシピが存在するため削除できません。"},
                status=status.HTTP_400_BAD_REQUEST,
            )
        return super().destroy(request, *args, **kwargs)


class RecipeViewSet(viewsets.ModelViewSet):
    serializer_class = RecipeSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title"]
    ordering_fields = ["created_at", "title"]
    ordering = ["-created_at"]

    def get_queryset(self):
        queryset = Recipe.objects.select_related("category").prefetch_related(
            "ingredients"
        )

        category = self.request.query_params.get("category")
        if category:
            queryset = queryset.filter(category_id=category)

        favorite = self.request.query_params.get("favorite")
        if favorite is not None and favorite.lower() == "true":
            queryset = queryset.filter(is_favorite=True)

        return queryset

    def perform_destroy(self, instance):
        if instance.image:
            instance.image.delete(save=False)
        instance.delete()
