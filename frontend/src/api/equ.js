import request from '@/utils/request'

export function getEquipmentList(params) {
  return request({
    url: '/api/equ/list',
    method: 'get',
    params
  })
}

export function getEquipmentDetail(equipmentId) {
  return request({
    url: `/api/equ/${equipmentId}`,
    method: 'get'
  })
}

export function createEquipment(data) {
  return request({
    url: '/api/equ/create',
    method: 'post',
    data
  })
}

export function updateEquipment(equipmentId, data) {
  return request({
    url: `/api/equ/${equipmentId}`,
    method: 'put',
    data
  })
}

export function deleteEquipment(equipmentId) {
  return request({
    url: `/api/equ/${equipmentId}`,
    method: 'delete'
  })
}
