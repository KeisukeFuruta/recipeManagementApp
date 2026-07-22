import { createRouter, createWebHistory } from 'vue-router'
import RecipeListView from '../views/RecipeListView.vue'
import RecipeDetailView from '../views/RecipeDetailView.vue'
import RecipeFormView from '../views/RecipeFormView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', name: 'recipe-list', component: RecipeListView },
    { path: '/recipes/new', name: 'recipe-new', component: RecipeFormView },
    { path: '/recipes/:id', name: 'recipe-detail', component: RecipeDetailView, props: true },
    { path: '/recipes/:id/edit', name: 'recipe-edit', component: RecipeFormView, props: true },
  ],
})

export default router
