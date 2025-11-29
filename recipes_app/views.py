
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from .models import Recipe, Ingredient, Favourite
from .serializers import RecipeListSerializer, RecipeDetailSerializer, RecipeCreateUpdateSerializer, IngredientSerializer
from .permissions import IsCreatorOrReadOnly
from .utils import handle_bulk_xlsx, render_recipe_pdf
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.http import FileResponse

class IngredientViewSet(viewsets.ModelViewSet):
    queryset = Ingredient.objects.all()
    serializer_class = IngredientSerializer
    permission_classes = [IsCreatorOrReadOnly]

class RecipeViewSet(viewsets.ModelViewSet):
    queryset = Recipe.objects.all().order_by('-created_at')
    permission_classes = [IsCreatorOrReadOnly]
    parser_classes = [JSONParser,MultiPartParser, FormParser]

    def get_serializer_class(self):
        if self.action in ('list',):
            return RecipeListSerializer
        if self.action in ('retrieve',):
            return RecipeDetailSerializer
        return RecipeCreateUpdateSerializer

    def perform_create(self, serializer):
        serializer.save(creator=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAuthenticated])
    def favourite(self, request, pk=None):
        recipe = self.get_object()
        fav, created = Favourite.objects.get_or_create(user=request.user, recipe=recipe)
        if created:
            return Response({'status':'added'}, status=status.HTTP_201_CREATED)
        return Response({'status':'exists'}, status=status.HTTP_200_OK)

    @favourite.mapping.delete
    def unfavourite(self, request, pk=None):
        recipe = self.get_object()
        Favourite.objects.filter(user=request.user, recipe=recipe).delete()
        return Response({'status':'removed'}, status=status.HTTP_200_OK)

    @action(detail=False, methods=['post'], permission_classes=[IsAuthenticated], url_path='bulk-upload', parser_classes=[MultiPartParser])
    def bulk_upload(self, request):
        file_obj = request.FILES.get('file')
        if not file_obj:
            return Response({'detail':'file required'}, status=status.HTTP_400_BAD_REQUEST)
        pks = handle_bulk_xlsx(file_obj, request.user)
        return Response({'created_recipe_pks': pks})

    @action(detail=True, methods=['get'], permission_classes=[IsAuthenticated], url_path='download')
    def download_pdf(self, request, pk=None):
        recipe = self.get_object()
        buf = render_recipe_pdf(recipe)
        return FileResponse(buf, as_attachment=True, filename=f"recipe_{recipe.pk}.pdf")





