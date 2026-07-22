// バックエンド未実装のため、画面イメージ確認用のダミーデータ。
// フィールドは docs/er-diagram.md の recipes / ingredients に対応。
// reactive() で包むことで、お気に入りトグルなどの変更がVue側に伝わるようにしている。
import { reactive } from 'vue'

export const mockCategories = ['和食', '洋食', '中華', 'デザート']

export const mockRecipes = reactive([
  {
    id: 1,
    title: '肉じゃが',
    description: '定番の家庭料理です。',
    steps: '1. じゃがいもと人参を乱切りにする\n2. 玉ねぎを串切りにする\n3. 鍋で肉を炒め、野菜を加えて煮る',
    cookingTime: 40,
    servings: 2,
    category: '和食',
    isFavorite: true,
    imageUrl: '',
    originType: 'own',
    sourceUrl: '',
    createdAt: '2026-07-01T10:00:00',
    ingredients: [
      { name: 'じゃがいも', quantity: '3個' },
      { name: '人参', quantity: '1本' },
      { name: '玉ねぎ', quantity: '1個' },
      { name: '牛肉', quantity: '200g' },
    ],
  },
  {
    id: 2,
    title: 'カルボナーラ',
    description: '',
    steps: '',
    cookingTime: null,
    servings: null,
    category: '洋食',
    isFavorite: false,
    imageUrl: '',
    originType: 'url',
    sourceUrl: 'https://example.com/carbonara',
    createdAt: '2026-07-10T09:00:00',
    ingredients: [],
  },
  {
    id: 3,
    title: '麻婆豆腐',
    description: '辛さ控えめの麻婆豆腐。',
    steps: '1. 豆腐を切る\n2. ひき肉を炒める\n3. 調味料と豆腐を加えて煮る',
    cookingTime: 25,
    servings: 3,
    category: '中華',
    isFavorite: true,
    imageUrl: '',
    originType: 'own',
    sourceUrl: '',
    createdAt: '2026-07-15T18:30:00',
    ingredients: [
      { name: '豆腐', quantity: '1丁' },
      { name: '豚ひき肉', quantity: '100g' },
      { name: '豆板醤', quantity: '少々' },
    ],
  },
  {
    id: 4,
    title: 'プリン',
    description: 'なめらかな固めプリン。',
    steps: '1. 牛乳と卵、砂糖を混ぜる\n2. 型に流し入れる\n3. 蒸し焼きにする',
    cookingTime: 30,
    servings: 4,
    category: 'デザート',
    isFavorite: false,
    imageUrl: '',
    originType: 'own',
    sourceUrl: '',
    createdAt: '2026-07-20T14:00:00',
    ingredients: [
      { name: '卵', quantity: '3個' },
      { name: '牛乳', quantity: '400ml' },
      { name: '砂糖', quantity: '大さじ4' },
    ],
  },
])
