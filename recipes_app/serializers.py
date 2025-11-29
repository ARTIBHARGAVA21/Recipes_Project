
from rest_framework import serializers
from .models import Recipe, Ingredient, StepImage, RecipeIngredient, Favourite
from django.contrib.auth.models import User

class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ('id','name','image')

class StepImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = StepImage
        fields = ('id','step_number','image','caption')

class RecipeListSerializer(serializers.ModelSerializer):
    creator = serializers.StringRelatedField()
    ingredients = IngredientSerializer(many=True, read_only=True)
    step_images = StepImageSerializer(many=True, read_only=True)
    is_favourite = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = ('id','title','description','creator','prep_duration','cook_duration','thumbnail','ingredients','step_images','is_favourite','created_at')

    def get_is_favourite(self, obj):
        user = self.context.get('request').user
        if user and user.is_authenticated:
            return obj.favourited_by.filter(user=user).exists()
        return False

class RecipeDetailSerializer(serializers.ModelSerializer):
    creator = serializers.StringRelatedField()
    ingredients = IngredientSerializer(many=True, read_only=True)
    step_images = StepImageSerializer(many=True, read_only=True)

    class Meta:
        model = Recipe
        fields = ('id','title','description','creator','instructions','prep_duration','cook_duration','thumbnail','ingredients','step_images','created_at','updated_at')

class RecipeCreateUpdateSerializer(serializers.ModelSerializer):
    ingredient_ids = serializers.ListField(child=serializers.IntegerField(), write_only=True, required=False)
    step_images = StepImageSerializer(many=True, required=False)

    class Meta:
        model = Recipe
        fields = ('title','description','instructions','prep_duration','cook_duration','thumbnail','ingredient_ids','step_images')
    read_only_fields = ('creator',)
    def create(self, validated_data):
        validated_data.pop('creator', None)

        ingredient_ids = validated_data.pop('ingredient_ids', [])
        step_images = validated_data.pop('step_images', [])
        user = self.context['request'].user
        recipe = Recipe.objects.create(creator=user, **validated_data)
        if ingredient_ids:
            recipe.ingredients.set(ingredient_ids)
        for si in step_images:
            StepImage.objects.create(recipe=recipe, **si)
        return recipe

    def update(self, instance, validated_data):
        ingredient_ids = validated_data.pop('ingredient_ids', None)
        step_images = validated_data.pop('step_images', None)
        for k, v in validated_data.items():
            setattr(instance, k, v)
        instance.save()
        if ingredient_ids is not None:
            instance.ingredients.set(ingredient_ids)
        if step_images is not None:
            instance.step_images.all().delete()
            for si in step_images:
                StepImage.objects.create(recipe=instance, **si)
        return instance

class FavouriteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Favourite
        fields = ('id','user','recipe','created_at')
        read_only_fields = ('user','created_at')
