<script setup>
defineProps({
  title: { type: String, required: true },
})
</script>

<template>
  <v-app-bar flat color="primary" class="app-header">
    <slot name="leading" />
    <v-app-bar-title>{{ title }}</v-app-bar-title>
    <slot name="trailing" />
  </v-app-bar>
</template>

<style scoped>
/*
 * VuetifyのCSSが`.v-app-bar.v-toolbar { background: ... }`をショートハンドで
 * 適用しており、同じ詳細度だと読み込み順次第でこちらのbackground-imageが
 * 上書きされてしまう。クラスを重ねて詳細度を上げることで確実に勝たせる。
 */
.v-app-bar.v-toolbar.app-header {
  background-image: url('../assets/header-pattern.svg');
  background-repeat: repeat;
  background-size: 72px 72px;
}
</style>
