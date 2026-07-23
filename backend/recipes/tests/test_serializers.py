import io
import json
import tempfile

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from PIL import Image
from rest_framework.exceptions import ValidationError as DRFValidationError

from recipes.models import Category, Ingredient, Recipe
from recipes.serializers import RecipeSerializer


def make_image_file(name="test.jpg"):
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10), color="red").save(buffer, format="JPEG")
    buffer.seek(0)
    return SimpleUploadedFile(name, buffer.read(), content_type="image/jpeg")


class RecipeSerializerValidationTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="和食")

    def test_requires_title_category_and_origin_type(self):
        serializer = RecipeSerializer(data={})
        self.assertFalse(serializer.is_valid())
        for field in ["title", "category_id", "origin_type"]:
            self.assertIn(field, serializer.errors)

    def test_url_origin_requires_source_url(self):
        data = {
            "title": "カルボナーラ",
            "category_id": self.category.id,
            "origin_type": Recipe.OriginType.URL,
        }
        serializer = RecipeSerializer(data=data)
        self.assertFalse(serializer.is_valid())
        self.assertIn("source_url", serializer.errors)

    def test_own_origin_does_not_require_source_url(self):
        data = {
            "title": "肉じゃが",
            "category_id": self.category.id,
            "origin_type": Recipe.OriginType.OWN,
        }
        serializer = RecipeSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)


class RecipeSerializerIngredientsTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="和食")

    def _base_data(self):
        return {
            "title": "肉じゃが",
            "category_id": self.category.id,
            "origin_type": Recipe.OriginType.OWN,
        }

    def test_create_parses_ingredients_json_and_preserves_order(self):
        data = {
            **self._base_data(),
            "ingredients": json.dumps([
                {"name": "玉ねぎ", "quantity": "1個"},
                {"name": "じゃがいも", "quantity": "3個"},
            ]),
        }
        serializer = RecipeSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        recipe = serializer.save()

        names = list(recipe.ingredients.values_list("name", flat=True))
        self.assertEqual(names, ["玉ねぎ", "じゃがいも"])

    def test_create_with_invalid_ingredients_json_raises_error(self):
        data = {**self._base_data(), "ingredients": "not-json"}
        serializer = RecipeSerializer(data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        with self.assertRaises(DRFValidationError):
            serializer.save()

    def test_update_replaces_existing_ingredients(self):
        recipe = Recipe.objects.create(title="肉じゃが", category=self.category)
        Ingredient.objects.create(recipe=recipe, name="古い材料", sort_order=0)

        data = {
            **self._base_data(),
            "ingredients": json.dumps([{"name": "新しい材料", "quantity": "1個"}]),
        }
        serializer = RecipeSerializer(recipe, data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()

        names = list(recipe.ingredients.values_list("name", flat=True))
        self.assertEqual(names, ["新しい材料"])

    def test_update_without_ingredients_key_keeps_existing(self):
        recipe = Recipe.objects.create(title="肉じゃが", category=self.category)
        Ingredient.objects.create(recipe=recipe, name="じゃがいも", sort_order=0)

        serializer = RecipeSerializer(recipe, data=self._base_data())
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()

        self.assertEqual(recipe.ingredients.count(), 1)

    def test_update_with_empty_ingredients_array_clears_all(self):
        recipe = Recipe.objects.create(title="肉じゃが", category=self.category)
        Ingredient.objects.create(recipe=recipe, name="じゃがいも", sort_order=0)

        data = {**self._base_data(), "ingredients": "[]"}
        serializer = RecipeSerializer(recipe, data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()

        self.assertEqual(recipe.ingredients.count(), 0)


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class RecipeSerializerImageClearTests(TestCase):
    def setUp(self):
        self.category = Category.objects.create(name="和食")

    def _base_data(self):
        return {
            "title": "肉じゃが",
            "category_id": self.category.id,
            "origin_type": Recipe.OriginType.OWN,
        }

    def test_image_clear_true_removes_existing_image(self):
        recipe = Recipe.objects.create(
            title="肉じゃが", category=self.category, image=make_image_file()
        )
        self.assertTrue(recipe.image)

        data = {**self._base_data(), "image_clear": "true"}
        serializer = RecipeSerializer(recipe, data=data)
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()

        recipe.refresh_from_db()
        self.assertFalse(recipe.image)

    def test_image_clear_false_keeps_existing_image(self):
        recipe = Recipe.objects.create(
            title="肉じゃが", category=self.category, image=make_image_file()
        )

        serializer = RecipeSerializer(recipe, data=self._base_data())
        self.assertTrue(serializer.is_valid(), serializer.errors)
        serializer.save()

        recipe.refresh_from_db()
        self.assertTrue(recipe.image)
