import json

from rest_framework import serializers

from .models import Category, Ingredient, Recipe


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ["id", "name"]


class IngredientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ingredient
        fields = ["name", "quantity", "sort_order"]


class RecipeSerializer(serializers.ModelSerializer):
    category = CategorySerializer(read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        source="category", queryset=Category.objects.all(), write_only=True
    )
    is_favorite = serializers.BooleanField(required=False)
    # モデル側のdefault=OWNを引き継ぐと必須項目でなくなり、PUTで省略した際に
    # 既存値が意図せずownへ上書きされてしまうため、defaultなしで明示的に必須宣言する。
    origin_type = serializers.ChoiceField(choices=Recipe.OriginType.choices)
    image = serializers.ImageField(
        write_only=True, required=False, allow_null=True
    )
    image_clear = serializers.BooleanField(
        write_only=True, required=False, default=False
    )
    image_url = serializers.SerializerMethodField()
    ingredients = IngredientSerializer(many=True, read_only=True)

    class Meta:
        model = Recipe
        fields = [
            "id",
            "title",
            "description",
            "steps",
            "cooking_time",
            "servings",
            "category",
            "category_id",
            "is_favorite",
            "image",
            "image_clear",
            "image_url",
            "origin_type",
            "source_url",
            "created_at",
            "updated_at",
            "ingredients",
        ]

    def get_image_url(self, obj):
        return obj.image.url if obj.image else ""

    def to_representation(self, instance):
        data = super().to_representation(instance)
        if data.get("source_url") is None:
            data["source_url"] = ""
        return data

    def validate(self, attrs):
        origin_type = attrs.get(
            "origin_type", getattr(self.instance, "origin_type", None)
        )
        source_url = attrs.get(
            "source_url", getattr(self.instance, "source_url", None)
        )
        if origin_type == Recipe.OriginType.URL and not source_url:
            raise serializers.ValidationError(
                {"source_url": ["この項目は必須です。"]}
            )
        return attrs

    def _parse_ingredients(self, raw):
        try:
            data = json.loads(raw)
        except (TypeError, ValueError):
            raise serializers.ValidationError(
                {"ingredients": ["有効なJSON形式で指定してください。"]}
            )
        serializer = IngredientSerializer(data=data, many=True)
        serializer.is_valid(raise_exception=True)
        return serializer.validated_data

    def _sync_ingredients(self, recipe, ingredients_data):
        recipe.ingredients.all().delete()
        Ingredient.objects.bulk_create(
            [
                Ingredient(
                    recipe=recipe,
                    name=item["name"],
                    quantity=item.get("quantity"),
                    sort_order=index,
                )
                for index, item in enumerate(ingredients_data)
            ]
        )

    def create(self, validated_data):
        validated_data.pop("image_clear", None)
        ingredients_raw = self.initial_data.get("ingredients")
        recipe = Recipe.objects.create(**validated_data)
        if ingredients_raw:
            ingredients_data = self._parse_ingredients(ingredients_raw)
            self._sync_ingredients(recipe, ingredients_data)
        return recipe

    def update(self, instance, validated_data):
        image_clear = validated_data.pop("image_clear", False)
        if image_clear and "image" not in validated_data:
            instance.image.delete(save=False)

        # DRFのBooleanFieldはHTMLフォーム入力（multipart）を特別扱いし、
        # キー自体が無い場合を「チェックボックス未選択」とみなしてFalseを補完する。
        # そのため、お気に入りトグル以外の更新（編集フォームの保存等）でis_favorite
        # を送らなかった場合、意図せずお気に入りが解除されてしまう。
        # 実際に送信されたか（initial_data）を見て、送られていなければ既存値を保持する。
        if "is_favorite" not in self.initial_data:
            validated_data.pop("is_favorite", None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        ingredients_raw = self.initial_data.get("ingredients")
        if ingredients_raw:
            ingredients_data = self._parse_ingredients(ingredients_raw)
            self._sync_ingredients(instance, ingredients_data)
        return instance
