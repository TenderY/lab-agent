import request from '@/utils/request'
import { getToken, logout } from '@/utils/auth'
import router from '@/router'

export function chatApi(data) {
  return request({
    url: '/api/ai/chat',
    method: 'post',
    data,
    timeout: 30000
  })
}

export async function streamChatApi(data, onEvent) {
  const headers = {
    'Content-Type': 'application/json',
    Accept: 'text/event-stream'
  }
  const token = getToken()
  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  const response = await fetch(
    `${import.meta.env.VITE_API_BASE_URL || ''}/api/ai/chat/stream`,
    {
      method: 'POST',
      headers,
      body: JSON.stringify(data)
    }
  )

  if (!response.ok) {
    if (response.status === 401) {
      logout()
      router.push('/login')
    }
    let message = '流式请求失败'
    try {
      const body = await response.json()
      message = body.message || body.detail || message
    } catch {
      // The response may not contain JSON.
    }
    throw new Error(message)
  }
  if (!response.body) {
    throw new Error('浏览器不支持读取流式响应')
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''
  let receivedDone = false

  const dispatch = (block) => {
    const dataLines = block
      .split(/\r?\n/)
      .filter((line) => line.startsWith('data:'))
      .map((line) => line.slice(5).trimStart())
    if (dataLines.length === 0) return

    const event = JSON.parse(dataLines.join('\n'))
    if (event.type === 'error') {
      throw new Error(event.message || '流式请求失败')
    }
    if (event.type === 'done') {
      receivedDone = true
    }
    onEvent(event)
  }

  try {
    while (true) {
      const { value, done } = await reader.read()
      buffer += decoder.decode(value, { stream: !done })
      const blocks = buffer.split(/\r?\n\r?\n/)
      buffer = blocks.pop() || ''
      for (const block of blocks) {
        dispatch(block)
      }
      if (done) break
    }
    if (buffer.trim()) {
      dispatch(buffer)
    }
  } finally {
    reader.releaseLock()
  }

  if (!receivedDone) {
    throw new Error('流式响应意外结束')
  }
}