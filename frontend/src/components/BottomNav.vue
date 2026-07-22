<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'

const route = useRoute()
const router = useRouter()

const active = computed(() => {
  if (route.name === 'recipe-new') return 'new'
  if (route.name === 'recipe-list' && route.query.favorite === 'true') return 'favorite'
  if (route.name === 'recipe-list') return 'list'
  return null
})

function go(value) {
  if (value === 'list') router.push({ name: 'recipe-list' })
  if (value === 'favorite') router.push({ name: 'recipe-list', query: { favorite: 'true' } })
  if (value === 'new') router.push({ name: 'recipe-new' })
}
</script>

<template>
  <v-bottom-navigation :model-value="active" grow color="primary" @update:model-value="go">
    <v-btn value="list">
      <v-icon>mdi-format-list-bulleted</v-icon>
      一覧
    </v-btn>
    <v-btn value="favorite">
      <v-icon>mdi-heart</v-icon>
      お気に入り
    </v-btn>
    <v-btn value="new">
      <v-icon>mdi-plus</v-icon>
      新規作成
    </v-btn>
  </v-bottom-navigation>
</template>
