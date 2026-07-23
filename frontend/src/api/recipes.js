import { apiRequest } from './client'

export function fetchRecipes({ search, categoryId, favorite, ordering, page } = {}) {
  return apiRequest('GET', '/recipes/', {
    params: {
      search,
      category: categoryId,
      favorite: favorite ? 'true' : undefined,
      ordering,
      page,
    },
  })
}

export function fetchRecipe(id) {
  return apiRequest('GET', `/recipes/${id}/`)
}

export function createRecipe(formData) {
  return apiRequest('POST', '/recipes/', { body: formData })
}

export function updateRecipe(id, formData) {
  return apiRequest('PUT', `/recipes/${id}/`, { body: formData })
}

export function patchRecipe(id, formData) {
  return apiRequest('PATCH', `/recipes/${id}/`, { body: formData })
}

export function deleteRecipe(id) {
  return apiRequest('DELETE', `/recipes/${id}/`)
}

export function toggleRecipeFavorite(id, isFavorite) {
  const formData = new FormData()
  formData.append('is_favorite', isFavorite)
  return patchRecipe(id, formData)
}

// 材料・作り方などのテキストフィールドと、任意の画像ファイルを
// APIが要求するmultipart/form-data（ingredientsはJSON文字列化）に変換する。
export function buildRecipeFormData(form) {
  const formData = new FormData()
  formData.append('title', form.title)
  formData.append('category_id', form.category)
  formData.append('origin_type', form.originType)
  if (form.originType === 'url') {
    formData.append('source_url', form.sourceUrl || '')
  }
  // 空にした場合にAPI側で既存値をクリアできるよう、値が無くてもフィールド自体は送る
  // （送らないと「未指定」とみなされ、編集前の値が保持されてしまうため）。
  formData.append('description', form.description || '')
  formData.append('cooking_time', form.cookingTime === null ? '' : form.cookingTime)
  formData.append('servings', form.servings === null ? '' : form.servings)
  formData.append('steps', form.steps || '')
  if (form.imageClear) formData.append('image_clear', 'true')
  if (form.imageFile) formData.append('image', form.imageFile)

  const ingredients = form.ingredients.filter((i) => i.name.trim() !== '')
  formData.append('ingredients', JSON.stringify(ingredients))

  return formData
}
