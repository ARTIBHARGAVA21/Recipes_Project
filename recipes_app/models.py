
from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    ROLE_CHOICES = (('creator','creator'), ('viewer','viewer'))
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='viewer')

    def __str__(self):
        return f"{self.user.username} - {self.role}"

class Ingredient(models.Model):
    name = models.CharField(max_length=200)
    image = models.ImageField(upload_to='ingredients/', null=True, blank=True)

    def __str__(self):
        return self.name

class Recipe(models.Model):
    creator = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recipes')
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    ingredients = models.ManyToManyField(Ingredient, through='RecipeIngredient', related_name='recipes')
    instructions = models.TextField(blank=True)
    prep_duration = models.PositiveIntegerField(default=0, help_text='Minutes')
    cook_duration = models.PositiveIntegerField(default=0, help_text='Minutes')
    thumbnail = models.ImageField(upload_to='recipes/thumbnails/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

class RecipeIngredient(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    ingredient = models.ForeignKey(Ingredient, on_delete=models.CASCADE)
    quantity = models.CharField(max_length=100, blank=True)

    class Meta:
        unique_together = ('recipe','ingredient')

class StepImage(models.Model):
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='step_images')
    step_number = models.PositiveIntegerField()
    image = models.ImageField(upload_to='recipes/steps/')
    caption = models.CharField(max_length=255, blank=True)

    class Meta:
        ordering = ['step_number']

class Favourite(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='favourites')
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE, related_name='favourited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user','recipe')
