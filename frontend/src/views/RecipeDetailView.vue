<script setup>
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { mockRecipes } from '../data/mockRecipes'
import { getCategoryTheme } from '../utils/categoryTheme'
import BottomNav from '../components/BottomNav.vue'

const props = defineProps({ id: { type: String, required: true } })
const router = useRouter()

const recipe = computed(() => mockRecipes.find((r) => String(r.id) === props.id))

function toggleFavorite() {
  if (recipe.value) recipe.value.isFavorite = !recipe.value.isFavorite
}

function remove() {
  if (confirm(`「${recipe.value.title}」を削除しますか？`)) {
    router.push({ name: 'recipe-list' })
  }
}
</script>

<template>
  <template v-if="recipe">
    <v-app-bar flat color="primary">
      <v-btn icon="mdi-arrow-left" @click="router.push({ name: 'recipe-list' })" />
      <v-app-bar-title>{{ recipe.title }}</v-app-bar-title>
      <v-btn :icon="recipe.isFavorite ? 'mdi-heart' : 'mdi-heart-outline'" @click="toggleFavorite" />
    </v-app-bar>

    <v-main>
      <v-img v-if="recipe.imageUrl" :src="recipe.imageUrl" height="200" cover />
      <div
        v-else
        class="d-flex align-center justify-center"
        :class="`bg-${getCategoryTheme(recipe.category).bg}`"
        style="height: 200px"
      >
        <v-icon :icon="getCategoryTheme(recipe.category).icon" :color="getCategoryTheme(recipe.category).iconColor" size="64" />
      </div>

      <v-container>
        <div class="d-flex align-center ga-2 mb-2">
          <v-chip color="primary" size="small">{{ recipe.category }}</v-chip>
          <span v-if="recipe.cookingTime" class="text-body-2">調理時間: {{ recipe.cookingTime }}分</span>
          <span v-if="recipe.servings" class="text-body-2">{{ recipe.servings }}人分</span>
        </div>

        <v-alert v-if="recipe.originType === 'url'" type="info" variant="tonal" density="compact" class="mb-4">
          SNS等で見つけたレシピです。
          <a :href="recipe.sourceUrl" target="_blank" rel="noopener">{{ recipe.sourceUrl }}</a>
        </v-alert>

        <template v-if="recipe.description">
          <div class="text-subtitle-1 font-weight-bold mb-1">説明</div>
          <p class="mb-4">{{ recipe.description }}</p>
        </template>

        <div class="text-subtitle-1 font-weight-bold mb-1">材料</div>
        <v-list v-if="recipe.ingredients.length" density="compact" class="mb-4">
          <v-list-item v-for="(ingredient, i) in recipe.ingredients" :key="i">
            {{ ingredient.name }}　{{ ingredient.quantity }}
          </v-list-item>
        </v-list>
        <p v-else class="text-medium-emphasis mb-4">材料は登録されていません</p>

        <div class="text-subtitle-1 font-weight-bold mb-1">作り方</div>
        <p v-if="recipe.steps" class="mb-4" style="white-space: pre-line">{{ recipe.steps }}</p>
        <p v-else class="text-medium-emphasis mb-4">作り方は登録されていません</p>
      </v-container>

      <v-container class="d-flex ga-2">
        <v-btn
          variant="outlined"
          prepend-icon="mdi-pencil"
          :to="{ name: 'recipe-edit', params: { id: recipe.id } }"
        >
          編集
        </v-btn>
        <v-btn variant="outlined" color="error" prepend-icon="mdi-delete" @click="remove">削除</v-btn>
      </v-container>
    </v-main>

    <BottomNav />
  </template>

  <v-empty-state v-else icon="mdi-alert" title="レシピが見つかりません" />
</template>
