<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { fetchCategories } from '../api/categories'
import { buildRecipeFormData, createRecipe, fetchRecipe, updateRecipe } from '../api/recipes'
import { ApiError, resolveMediaUrl } from '../api/client'
import AppHeader from '../components/AppHeader.vue'
import BottomNav from '../components/BottomNav.vue'

const props = defineProps({ id: { type: String, default: null } })
const router = useRouter()

const isEdit = computed(() => props.id !== null)
const categories = ref([])
const saving = ref(false)
const errors = ref({})
const existingImageUrl = ref('')

const form = reactive({
  title: '',
  sourceUrl: '',
  category: null,
  cookingTime: null,
  servings: null,
  description: '',
  originType: 'own',
  ingredients: [{ name: '', quantity: '' }],
  steps: '',
  imageFile: null,
  imageClear: false,
})

onMounted(async () => {
  categories.value = await fetchCategories()

  if (isEdit.value) {
    const existing = await fetchRecipe(props.id)
    form.title = existing.title
    form.sourceUrl = existing.source_url
    form.category = existing.category.id
    form.cookingTime = existing.cooking_time
    form.servings = existing.servings
    form.description = existing.description
    form.originType = existing.origin_type
    form.ingredients = existing.ingredients.length
      ? existing.ingredients.map((i) => ({ name: i.name, quantity: i.quantity }))
      : [{ name: '', quantity: '' }]
    form.steps = existing.steps
    existingImageUrl.value = existing.image_url ? resolveMediaUrl(existing.image_url) : ''
  }
})

function addIngredient() {
  form.ingredients.push({ name: '', quantity: '' })
}

function removeIngredient(index) {
  form.ingredients.splice(index, 1)
}

function onImageChange(files) {
  form.imageFile = Array.isArray(files) ? files[0] : files
  if (form.imageFile) form.imageClear = false
}

function removeExistingImage() {
  form.imageClear = true
}

async function save() {
  saving.value = true
  errors.value = {}
  try {
    const formData = buildRecipeFormData(form)
    const saved = isEdit.value
      ? await updateRecipe(props.id, formData)
      : await createRecipe(formData)
    router.push({ name: 'recipe-detail', params: { id: saved.id } })
  } catch (e) {
    if (e instanceof ApiError && e.status === 400) {
      errors.value = e.data || {}
    } else {
      throw e
    }
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <AppHeader :title="isEdit ? 'レシピ編集' : '新規レシピ作成'">
    <template #leading>
      <v-btn icon="mdi-arrow-left" @click="router.back()" />
    </template>
  </AppHeader>

  <v-main>
    <v-container>
      <v-btn-toggle v-model="form.originType" mandatory divided class="mb-4" color="primary">
        <v-btn value="own">自作</v-btn>
        <v-btn value="url">URL保存</v-btn>
      </v-btn-toggle>

      <v-form @submit.prevent="save">
        <v-text-field
          v-model="form.title"
          label="タイトル"
          variant="outlined"
          density="comfortable"
          required
          :error-messages="errors.title"
          class="mb-2"
        />

        <v-text-field
          v-if="form.originType === 'url'"
          v-model="form.sourceUrl"
          label="参照元URL"
          variant="outlined"
          density="comfortable"
          required
          :error-messages="errors.source_url"
          class="mb-2"
        />

        <div v-if="existingImageUrl && !form.imageClear" class="mb-2">
          <v-img :src="existingImageUrl" height="140" cover rounded class="mb-1" />
          <v-btn
            size="small"
            variant="text"
            color="error"
            prepend-icon="mdi-image-remove"
            @click="removeExistingImage"
          >
            画像を削除
          </v-btn>
        </div>

        <v-file-input
          label="画像"
          variant="outlined"
          density="comfortable"
          prepend-icon="mdi-camera"
          accept="image/*"
          @update:model-value="onImageChange"
          class="mb-2"
        />

        <v-select
          v-model="form.category"
          :items="categories"
          item-title="name"
          item-value="id"
          label="カテゴリ"
          variant="outlined"
          density="comfortable"
          required
          :error-messages="errors.category_id"
          class="mb-2"
        />

        <div class="d-flex ga-2 mb-2">
          <v-text-field v-model.number="form.cookingTime" type="number" label="調理時間（分）" variant="outlined" density="comfortable" />
          <v-text-field v-model.number="form.servings" type="number" label="人数分" variant="outlined" density="comfortable" />
        </div>

        <v-textarea v-model="form.description" label="説明" variant="outlined" density="comfortable" rows="2" class="mb-2" />

        <div class="text-subtitle-1 font-weight-bold mb-1">
          材料<span v-if="form.originType === 'url'" class="text-caption text-medium-emphasis">（任意）</span>
        </div>
        <div v-for="(ingredient, i) in form.ingredients" :key="i" class="d-flex ga-2 mb-2 align-center">
          <v-text-field v-model="ingredient.name" label="材料名" variant="outlined" density="compact" hide-details />
          <v-text-field v-model="ingredient.quantity" label="分量" variant="outlined" density="compact" hide-details />
          <v-btn icon="mdi-close" variant="text" size="small" @click="removeIngredient(i)" />
        </div>
        <v-btn prepend-icon="mdi-plus" variant="text" class="mb-4" @click="addIngredient">材料を追加</v-btn>

        <div class="text-subtitle-1 font-weight-bold mb-1">
          作り方<span v-if="form.originType === 'url'" class="text-caption text-medium-emphasis">（任意・改行区切り）</span>
        </div>
        <v-textarea v-model="form.steps" variant="outlined" density="comfortable" rows="4" class="mb-4" />

        <v-btn type="submit" color="primary" block size="large" :loading="saving">保存する</v-btn>
      </v-form>
    </v-container>
  </v-main>

  <BottomNav />
</template>
