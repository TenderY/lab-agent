const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || ''

export function resolveAvatarUrl(avatar) {
  if (!avatar) {
    return ''
  }
  return /^https?:\/\//.test(avatar) ? avatar : `${API_BASE_URL}${avatar}`
}
