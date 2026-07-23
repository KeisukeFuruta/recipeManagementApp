// 画像未登録レシピのプレースホルダー用。カテゴリごとにアイコン・背景色を割り当てる。
const categoryThemes = {
  和食: { icon: 'mdi-rice', bg: 'orange-lighten-4', iconColor: 'orange-darken-2' },
  洋食: { icon: 'mdi-silverware-fork-knife', bg: 'blue-lighten-4', iconColor: 'blue-darken-2' },
  中華: { icon: 'mdi-pot-steam', bg: 'red-lighten-4', iconColor: 'red-darken-2' },
  麺類: { icon: 'mdi-noodles', bg: 'amber-lighten-4', iconColor: 'brown-darken-2' },
  デザート: { icon: 'mdi-cake-variant', bg: 'pink-lighten-4', iconColor: 'pink-darken-2' },
}

const defaultTheme = { icon: 'mdi-silverware-variant', bg: 'grey-lighten-3', iconColor: 'grey-darken-1' }

export function getCategoryTheme(category) {
  return categoryThemes[category] || defaultTheme
}
