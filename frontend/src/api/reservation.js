import request from '@/utils/request'

export function createReservation(data) {
  return request({
    url: '/api/reservation/create',
    method: 'post',
    data
  })
}

export function getMyReservations(params) {
  return request({
    url: '/api/reservation/my',
    method: 'get',
    params
  })
}

export function getReservationList(params) {
  return request({
    url: '/api/reservation/list',
    method: 'get',
    params
  })
}

export function getOccupiedSlots(params) {
  return request({
    url: '/api/reservation/occupied',
    method: 'get',
    params
  })
}

export function updateReservationStatus(reservationId, status) {
  return request({
    url: `/api/reservation/${reservationId}/status`,
    method: 'put',
    data: { status }
  })
}

export function cancelReservation(reservationId) {
  return request({
    url: `/api/reservation/${reservationId}/cancel`,
    method: 'put'
  })
}

export function deleteReservation(reservationId) {
  return request({
    url: `/api/reservation/${reservationId}`,
    method: 'delete'
  })
}
