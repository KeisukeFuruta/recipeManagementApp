// バックエンド（Django REST Framework）への共通リクエスト処理。
// APIのエラーレスポンス（DRF標準形式）をApiErrorとして投げ、呼び出し側でフィールドエラーを扱えるようにする。
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api'
export const API_ORIGIN = new URL(API_BASE_URL).origin

export class ApiError extends Error {
  constructor(status, data) {
    super(typeof data?.detail === 'string' ? data.detail : 'APIエラーが発生しました')
    this.status = status
    this.data = data
  }
}

function buildUrl(path, params) {
  const url = new URL(`${API_BASE_URL}${path}`)
  if (params) {
    for (const [key, value] of Object.entries(params)) {
      if (value !== null && value !== undefined && value !== '') {
        url.searchParams.set(key, value)
      }
    }
  }
  return url.toString()
}

export async function apiRequest(method, path, { params, body } = {}) {
  const response = await fetch(buildUrl(path, params), {
    method,
    body,
  })

  if (response.status === 204) return null

  const data = await response.json().catch(() => null)

  if (!response.ok) {
    throw new ApiError(response.status, data)
  }

  return data
}

// レシピの画像パスはローカル環境では相対パス（/media/...）、S3利用時は絶対URLで返ってくる。
export function resolveMediaUrl(path) {
  if (!path) return ''
  if (/^https?:\/\//.test(path)) return path
  return `${API_ORIGIN}${path}`
}
