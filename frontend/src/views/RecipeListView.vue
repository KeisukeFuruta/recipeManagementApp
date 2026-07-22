<script setup>
import { computed, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { mockCategories, mockRecipes } from '../data/mockRecipes'
import { getCategoryTheme } from '../utils/categoryTheme'
import BottomNav from '../components/BottomNav.vue'

const route = useRoute()
const router = useRouter()

const search = ref('')
const category = ref(null)
const tab = ref(route.query.favorite === 'true' ? 'favorite' : 'all')

watch(
  () => route.query.favorite,
  (value) => {
    tab.value = value === 'true' ? 'favorite' : 'all'
  },
)

watch(tab, (value) => {
  router.replace({ name: 'recipe-list', query: value === 'favorite' ? { favorite: 'true' } : {} })
})

const filteredRecipes = computed(() =>
  mockRecipes.filter((recipe) => {
    if (tab.value === 'favorite' && !recipe.isFavorite) return false
    if (category.value && recipe.category !== category.value) return false
    if (search.value && !recipe.title.includes(search.value)) return false
    return true
  }),
)

function toggleFavorite(recipe) {
  recipe.isFavorite = !recipe.isFavorite
}
</script>

<template>
  <v-app-bar flat color="primary">
    <v-app-bar-title>レシピ管理</v-app-bar-title>
  </v-app-bar>

  <v-main>
    <v-container>
      <v-text-field
        v-model="search"
        placeholder="レシピを検索"
        prepend-inner-icon="mdi-magnify"
        density="comfortable"
        variant="outlined"
        hide-details
        clearable
        class="mb-3"
      />
      <v-select
        v-model="category"
        :items="mockCategories"
        label="カテゴリ"
        density="comfortable"
        variant="outlined"
        hide-details
        clearable
        class="mb-3"
      />

      <v-tabs v-model="tab" grow class="mb-3">
        <v-tab value="all">すべて</v-tab>
        <v-tab value="favorite">お気に入り</v-tab>
      </v-tabs>

      <v-row v-if="filteredRecipes.length">
        <v-col v-for="recipe in filteredRecipes" :key="recipe.id" cols="6">
          <v-card :to="{ name: 'recipe-detail', params: { id: recipe.id } }">
            <v-img v-if="recipe.imageUrl" :src="recipe.imageUrl" height="120" cover />
            <div
              v-else
              class="d-flex align-center justify-center"
              :class="`bg-${getCategoryTheme(recipe.category).bg}`"
              style="height: 120px"
            >
              <v-icon :icon="getCategoryTheme(recipe.category).icon" :color="getCategoryTheme(recipe.category).iconColor" size="40" />
            </div>
            <v-card-item>
              <v-card-title class="text-body-1">{{ recipe.title }}</v-card-title>
              <v-card-subtitle class="d-flex align-center justify-space-between">
                {{ recipe.category }}
                <v-btn
                  :icon="recipe.isFavorite ? 'mdi-heart' : 'mdi-heart-outline'"
                  :color="recipe.isFavorite ? 'red' : 'grey'"
                  variant="text"
                  size="small"
                  @click.stop.prevent="toggleFavorite(recipe)"
                />
              </v-card-subtitle>
            </v-card-item>
          </v-card>
        </v-col>
      </v-row>
      <v-empty-state
        v-else
        icon="mdi-food-off"
        title="レシピが見つかりません"
        text="検索条件を変えてみてください"
      />
    </v-container>
  </v-main>

  <BottomNav />
</template>
