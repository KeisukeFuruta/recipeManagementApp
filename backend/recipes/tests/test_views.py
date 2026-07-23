import io
import json
import os
import tempfile
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import override_settings
from django.utils import timezone
from PIL import Image
from rest_framework import status
from rest_framework.test import APITestCase

from recipes.models import Category, Ingredient, Recipe


def make_image_file(name="test.jpg"):
    buffer = io.BytesIO()
    Image.new("RGB", (10, 10), color="red").save(buffer, format="JPEG")
    buffer.seek(0)
    return SimpleUploadedFile(name, buffer.read(), content_type="image/jpeg")


class RecipeListAPITests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="和食")
        self.other_category = Category.objects.create(name="洋食")

    def test_list_is_paginated_20_per_page(self):
        for i in range(25):
            Recipe.objects.create(title=f"レシピ{i}", category=self.category)

        response = self.client.get("/api/recipes/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 25)
        self.assertEqual(len(response.data["results"]), 20)
        self.assertIsNotNone(response.data["next"])

        response_page2 = self.client.get("/api/recipes/?page=2")
        self.assertEqual(len(response_page2.data["results"]), 5)

    def test_default_ordering_is_newest_first(self):
        older = Recipe.objects.create(title="古いレシピ", category=self.category)
        newer = Recipe.objects.create(title="新しいレシピ", category=self.category)
        now = timezone.now()
        Recipe.objects.filter(pk=older.pk).update(
            created_at=now - timedelta(days=1)
        )
        Recipe.objects.filter(pk=newer.pk).update(created_at=now)

        response = self.client.get("/api/recipes/")
        titles = [r["title"] for r in response.data["results"]]
        self.assertEqual(titles, ["新しいレシピ", "古いレシピ"])

    def test_search_filters_by_title(self):
        Recipe.objects.create(title="肉じゃが", category=self.category)
        Recipe.objects.create(title="カレー", category=self.category)

        response = self.client.get("/api/recipes/", {"search": "肉じゃが"})
        titles = [r["title"] for r in response.data["results"]]
        self.assertEqual(titles, ["肉じゃが"])

    def test_category_filter(self):
        Recipe.objects.create(title="肉じゃが", category=self.category)
        Recipe.objects.create(title="カルボナーラ", category=self.other_category)

        response = self.client.get(
            "/api/recipes/", {"category": self.other_category.id}
        )
        titles = [r["title"] for r in response.data["results"]]
        self.assertEqual(titles, ["カルボナーラ"])

    def test_favorite_filter(self):
        Recipe.objects.create(
            title="お気に入り", category=self.category, is_favorite=True
        )
        Recipe.objects.create(
            title="通常", category=self.category, is_favorite=False
        )

        response = self.client.get("/api/recipes/", {"favorite": "true"})
        titles = [r["title"] for r in response.data["results"]]
        self.assertEqual(titles, ["お気に入り"])


class RecipeCreateAPITests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="和食")

    def test_create_recipe_with_ingredients_and_image(self):
        data = {
            "title": "肉じゃが",
            "category_id": self.category.id,
            "origin_type": Recipe.OriginType.OWN,
            "cooking_time": 40,
            "servings": 2,
            "ingredients": json.dumps([
                {"name": "じゃがいも", "quantity": "3個"},
                {"name": "人参", "quantity": "1本"},
            ]),
            "image": make_image_file(),
        }
        response = self.client.post("/api/recipes/", data, format="multipart")

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        recipe = Recipe.objects.get(pk=response.data["id"])
        self.assertEqual(recipe.ingredients.count(), 2)
        self.assertTrue(recipe.image)

    def test_missing_required_fields_returns_400(self):
        response = self.client.post("/api/recipes/", {}, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        for field in ["title", "category_id", "origin_type"]:
            self.assertIn(field, response.data)

    def test_url_origin_without_source_url_returns_400(self):
        data = {
            "title": "カルボナーラ",
            "category_id": self.category.id,
            "origin_type": Recipe.OriginType.URL,
        }
        response = self.client.post("/api/recipes/", data, format="multipart")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("source_url", response.data)


class RecipeDetailAPITests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="和食")
        self.recipe = Recipe.objects.create(
            title="肉じゃが", category=self.category, is_favorite=True
        )

    def test_retrieve_recipe(self):
        response = self.client.get(f"/api/recipes/{self.recipe.id}/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "肉じゃが")

    def test_retrieve_missing_recipe_returns_404(self):
        response = self.client.get("/api/recipes/99999/")
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_full_update_without_is_favorite_preserves_existing_value(self):
        # 編集フォームはis_favoriteを送らない。multipartのPUTでこのキーを
        # 省略しても、既存のお気に入り状態（True）が維持されるべき
        # （DRFのBooleanFieldがHTMLフォーム入力を特別扱いし、キー無し＝false
        # と誤解釈してしまう回帰バグの再現テスト）。
        data = {
            "title": "肉じゃが（更新）",
            "category_id": self.category.id,
            "origin_type": Recipe.OriginType.OWN,
        }
        response = self.client.put(
            f"/api/recipes/{self.recipe.id}/", data, format="multipart"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["is_favorite"])
        self.recipe.refresh_from_db()
        self.assertTrue(self.recipe.is_favorite)

    def test_partial_update_can_toggle_is_favorite_off(self):
        response = self.client.patch(
            f"/api/recipes/{self.recipe.id}/",
            {"is_favorite": "false"},
            format="multipart",
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data["is_favorite"])

    def test_update_can_clear_optional_fields_and_ingredients(self):
        self.recipe.cooking_time = 30
        self.recipe.description = "説明あり"
        self.recipe.save()
        Ingredient.objects.create(
            recipe=self.recipe, name="じゃがいも", sort_order=0
        )

        data = {
            "title": "肉じゃが",
            "category_id": self.category.id,
            "origin_type": Recipe.OriginType.OWN,
            "cooking_time": "",
            "description": "",
            "ingredients": "[]",
        }
        response = self.client.put(
            f"/api/recipes/{self.recipe.id}/", data, format="multipart"
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data["cooking_time"])
        self.assertEqual(response.data["description"], "")
        self.assertEqual(self.recipe.ingredients.count(), 0)

    def test_delete_returns_204(self):
        response = self.client.delete(f"/api/recipes/{self.recipe.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Recipe.objects.filter(pk=self.recipe.id).exists())


@override_settings(MEDIA_ROOT=tempfile.mkdtemp())
class RecipeImageAPITests(APITestCase):
    def setUp(self):
        self.category = Category.objects.create(name="和食")
        self.recipe = Recipe.objects.create(
            title="肉じゃが", category=self.category, image=make_image_file()
        )

    def test_image_clear_removes_file_from_storage(self):
        image_path = self.recipe.image.path
        self.assertTrue(os.path.exists(image_path))

        response = self.client.patch(
            f"/api/recipes/{self.recipe.id}/",
            {"image_clear": "true"},
            format="multipart",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["image_url"], "")
        self.assertFalse(os.path.exists(image_path))

    def test_delete_recipe_removes_image_file_from_storage(self):
        image_path = self.recipe.image.path
        self.client.delete(f"/api/recipes/{self.recipe.id}/")
        self.assertFalse(os.path.exists(image_path))


class CategoryAPITests(APITestCase):
    def test_list_is_not_paginated(self):
        Category.objects.create(name="和食")
        Category.objects.create(name="洋食")

        response = self.client.get("/api/categories/")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsInstance(response.data, list)
        self.assertEqual(len(response.data), 2)

    def test_create_category(self):
        response = self.client.post("/api/categories/", {"name": "中華"})
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    def test_duplicate_name_returns_400(self):
        Category.objects.create(name="和食")
        response = self.client.post("/api/categories/", {"name": "和食"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_delete_category_in_use_returns_400(self):
        category = Category.objects.create(name="和食")
        Recipe.objects.create(title="肉じゃが", category=category)

        response = self.client.delete(f"/api/categories/{category.id}/")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("detail", response.data)
        self.assertTrue(Category.objects.filter(pk=category.id).exists())

    def test_delete_unused_category_returns_204(self):
        category = Category.objects.create(name="和食")
        response = self.client.delete(f"/api/categories/{category.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Category.objects.filter(pk=category.id).exists())
