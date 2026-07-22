from django.contrib import admin

from .models import Category, Ingredient, Recipe


class IngredientInline(admin.TabularInline):
    model = Ingredient
    extra = 1


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("id", "name")


@admin.register(Recipe)
class RecipeAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "category", "is_favorite", "origin_type", "created_at")
    list_filter = ("category", "is_favorite", "origin_type")
    inlines = [IngredientInline]
