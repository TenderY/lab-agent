import request from '@/utils/request'

export function uploadFileApi(file) {
  const data = new FormData()
  data.append('file', file)
  return request({
    url: '/api/file/upload',
    method: 'post',
    data: data,
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  })
}
