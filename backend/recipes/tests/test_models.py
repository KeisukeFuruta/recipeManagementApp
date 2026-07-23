from django.db import IntegrityError, transaction
from django.db.models import ProtectedError
from django.test import TestCase

from recipes.models import Category, Ingredient, Recipe


class CategoryModelTests(TestCase):
    def test_str_returns_name(self):
        category = Category.objects.create(name="和食")
        self.assertEqual(str(category), "和食")

    def test_name_must_be_unique(self):
        Category.objects.create(name="和食")
        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Category.objects.create(name="和食")


class RecipeModelTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="和食")

    def test_str_returns_title(self):
        recipe = Recipe.objects.create(title="肉じゃが", category=self.category)
        self.assertEqual(str(recipe), "肉じゃが")

    def test_defaults(self):
        recipe = Recipe.objects.create(title="肉じゃが", category=self.category)
        self.assertFalse(recipe.is_favorite)
        self.assertEqual(recipe.origin_type, Recipe.OriginType.OWN)

    def test_category_cannot_be_deleted_while_in_use(self):
        Recipe.objects.create(title="肉じゃが", category=self.category)
        with self.assertRaises(ProtectedError):
            self.category.delete()


class IngredientModelTests(TestCase):
    def test_ordered_by_sort_order(self):
        category = Category.objects.create(name="和食")
        recipe = Recipe.objects.create(title="肉じゃが", category=category)
        Ingredient.objects.create(
            recipe=recipe, name="玉ねぎ", quantity="1個", sort_order=1
        )
        Ingredient.objects.create(
            recipe=recipe, name="じゃがいも", quantity="3個", sort_order=0
        )

        names = list(recipe.ingredients.values_list("name", flat=True))
        self.assertEqual(names, ["じゃがいも", "玉ねぎ"])
