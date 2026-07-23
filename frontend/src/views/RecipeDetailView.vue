<script setup>
import { onMounted, ref, watch } from 'vue'
import { useRouter } from 'vue-router'
import { deleteRecipe, fetchRecipe, toggleRecipeFavorite } from '../api/recipes'
import { resolveMediaUrl } from '../api/client'
import { getCategoryTheme } from '../utils/categoryTheme'
import AppHeader from '../components/AppHeader.vue'
import BottomNav from '../components/BottomNav.vue'

const props = defineProps({ id: { type: String, required: true } })
const router = useRouter()

const recipe = ref(null)
const notFound = ref(false)

async function load() {
  notFound.value = false
  recipe.value = null
  try {
    recipe.value = await fetchRecipe(props.id)
  } catch (e) {
    notFound.value = true
  }
}

onMounted(load)
watch(() => props.id, load)

async function toggleFavorite() {
  const next = !recipe.value.is_favorite
  recipe.value.is_favorite = next
  try {
    await toggleRecipeFavorite(recipe.value.id, next)
  } catch (e) {
    recipe.value.is_favorite = !next
  }
}

async function remove() {
  if (confirm(`「${recipe.value.title}」を削除しますか？`)) {
    await deleteRecipe(recipe.value.id)
    router.push({ name: 'recipe-list' })
  }
}
</script>

<template>
  <template v-if="recipe">
    <AppHeader :title="recipe.title">
      <template #leading>
        <v-btn icon="mdi-arrow-left" @click="router.push({ name: 'recipe-list' })" />
      </template>
      <template #trailing>
        <v-btn :icon="recipe.is_favorite ? 'mdi-heart' : 'mdi-heart-outline'" @click="toggleFavorite" />
      </template>
    </AppHeader>

    <v-main>
      <v-img v-if="recipe.image_url" :src="resolveMediaUrl(recipe.image_url)" height="200" cover />
      <div
        v-else
        class="d-flex align-center justify-center"
        :class="`bg-${getCategoryTheme(recipe.category.name).bg}`"
        style="height: 200px"
      >
        <v-icon :icon="getCategoryTheme(recipe.category.name).icon" :color="getCategoryTheme(recipe.category.name).iconColor" size="64" />
      </div>

      <v-container>
        <div class="d-flex align-center ga-2 mb-2">
          <v-chip color="primary" size="small">{{ recipe.category.name }}</v-chip>
          <span v-if="recipe.cooking_time" class="text-body-2">調理時間: {{ recipe.cooking_time }}分</span>
          <span v-if="recipe.servings" class="text-body-2">{{ recipe.servings }}人分</span>
        </div>

        <v-alert v-if="recipe.origin_type === 'url'" type="info" variant="tonal" density="compact" class="mb-4">
          SNS等で見つけたレシピです。
          <a :href="recipe.source_url" target="_blank" rel="noopener">{{ recipe.source_url }}</a>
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

  <v-empty-state v-else-if="notFound" icon="mdi-alert" title="レシピが見つかりません" />
</template>
