<script setup>
import { computed, onMounted, ref, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { fetchCategories } from '../api/categories'
import { fetchRecipes, toggleRecipeFavorite } from '../api/recipes'
import { resolveMediaUrl } from '../api/client'
import { getCategoryTheme } from '../utils/categoryTheme'
import AppHeader from '../components/AppHeader.vue'
import BottomNav from '../components/BottomNav.vue'

const route = useRoute()
const router = useRouter()

const search = ref('')
const category = ref(null)
const tab = ref(route.query.favorite === 'true' ? 'favorite' : 'all')
const ordering = ref('-created_at')
const orderingOptions = [
  { title: '登録日が新しい順', value: '-created_at' },
  { title: '登録日が古い順', value: 'created_at' },
]

const categories = ref([])
const recipes = ref([])
const loading = ref(false)
const page = ref(1)
const totalCount = ref(0)
const totalPages = computed(() => Math.max(1, Math.ceil(totalCount.value / 20)))

watch(
  () => route.query.favorite,
  (value) => {
    tab.value = value === 'true' ? 'favorite' : 'all'
  },
)

watch(tab, (value) => {
  router.replace({ name: 'recipe-list', query: value === 'favorite' ? { favorite: 'true' } : {} })
})

async function loadRecipes() {
  loading.value = true
  try {
    const data = await fetchRecipes({
      search: search.value,
      categoryId: category.value,
      favorite: tab.value === 'favorite',
      ordering: ordering.value,
      page: page.value,
    })
    recipes.value = data.results
    totalCount.value = data.count
  } finally {
    loading.value = false
  }
}

function resetPageAndLoad() {
  // pageが既に1なら代入してもwatch(page)が発火しないため、その場合だけ明示的にロードする
  if (page.value === 1) {
    loadRecipes()
  } else {
    page.value = 1
  }
}

let debounceTimer = null
watch(search, () => {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(resetPageAndLoad, 300)
})

watch([category, tab, ordering], resetPageAndLoad)
watch(page, loadRecipes)

onMounted(async () => {
  categories.value = await fetchCategories()
  await loadRecipes()
})

async function toggleFavorite(recipe) {
  const next = !recipe.is_favorite
  recipe.is_favorite = next
  try {
    await toggleRecipeFavorite(recipe.id, next)
  } catch (e) {
    recipe.is_favorite = !next
  }
}
</script>

<template>
  <AppHeader title="レシピ管理" />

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
      <div class="d-flex ga-2 mb-3">
        <v-select
          v-model="category"
          :items="categories"
          item-title="name"
          item-value="id"
          label="カテゴリ"
          density="comfortable"
          variant="outlined"
          hide-details
          clearable
          class="flex-grow-1"
        />
        <v-select
          v-model="ordering"
          :items="orderingOptions"
          label="並べ替え"
          density="comfortable"
          variant="outlined"
          hide-details
          class="flex-grow-1"
        />
      </div>

      <v-tabs v-model="tab" grow class="mb-3">
        <v-tab value="all">すべて</v-tab>
        <v-tab value="favorite">お気に入り</v-tab>
      </v-tabs>

      <v-row v-if="recipes.length">
        <v-col v-for="recipe in recipes" :key="recipe.id" cols="6">
          <v-card :to="{ name: 'recipe-detail', params: { id: recipe.id } }">
            <v-img v-if="recipe.image_url" :src="resolveMediaUrl(recipe.image_url)" height="120" cover />
            <div
              v-else
              class="d-flex align-center justify-center"
              :class="`bg-${getCategoryTheme(recipe.category.name).bg}`"
              style="height: 120px"
            >
              <v-icon :icon="getCategoryTheme(recipe.category.name).icon" :color="getCategoryTheme(recipe.category.name).iconColor" size="40" />
            </div>
            <v-card-item>
              <v-card-title class="text-body-1">{{ recipe.title }}</v-card-title>
              <v-card-subtitle class="d-flex align-center justify-space-between">
                {{ recipe.category.name }}
                <v-btn
                  :icon="recipe.is_favorite ? 'mdi-heart' : 'mdi-heart-outline'"
                  :color="recipe.is_favorite ? 'red' : 'grey'"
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
        v-else-if="!loading"
        icon="mdi-food-off"
        title="レシピが見つかりません"
        text="検索条件を変えてみてください"
      />

      <v-pagination
        v-if="totalPages > 1"
        v-model="page"
        :length="totalPages"
        class="mt-4"
      />
    </v-container>
  </v-main>

  <BottomNav />
</template>
