import request from '@/utils/request'

export function getLabList(params) {
  return request({
    url: '/api/lab/list',
    method: 'get',
    params
  })
}

export function getLabDetail(labId) {
  return request({
    url: `/api/lab/${labId}`,
    method: 'get'
  })
}

export function createLab(data) {
  return request({
    url: '/api/lab/create',
    method: 'post',
    data
  })
}

export function updateLab(labId, data) {
  return request({
    url: `/api/lab/${labId}`,
    method: 'put',
    data
  })
}

export function deleteLab(labId) {
  return request({
    url: `/api/lab/${labId}`,
    method: 'delete'
  })
}
