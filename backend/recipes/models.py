from django.db import models


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        db_table = "categories"

    def __str__(self):
        return self.name


class Recipe(models.Model):
    class OriginType(models.TextChoices):
        OWN = "own", "自作"
        URL = "url", "URL保存"

    title = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    steps = models.TextField(null=True, blank=True)
    cooking_time = models.IntegerField(null=True, blank=True)
    servings = models.IntegerField(null=True, blank=True)
    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="recipes"
    )
    is_favorite = models.BooleanField(default=False)
    image = models.ImageField(upload_to="recipes/", null=True, blank=True)
    origin_type = models.CharField(
        max_length=10, choices=OriginType.choices, default=OriginType.OWN
    )
    source_url = models.URLField(max_length=2048, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "recipes"

    def __str__(self):
        return self.title


class Ingredient(models.Model):
    recipe = models.ForeignKey(
        Recipe, on_delete=models.CASCADE, related_name="ingredients"
    )
    name = models.CharField(max_length=100)
    quantity = models.CharField(max_length=50, null=True, blank=True)
    sort_order = models.IntegerField(default=0)

    class Meta:
        db_table = "ingredients"
        ordering = ["sort_order"]

    def __str__(self):
        return self.name
