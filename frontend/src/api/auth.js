import request from '@/utils/request'

export function loginApi(data) {
  return request({
    url: '/api/auth/login',
    method: 'post',
    data: {
      username: data.username,
      password: data.password
    }
  })
}

export function registerApi(data) {
  return request({
    url: '/api/auth/register',
    method: 'post',
    data: {
      username: data.username,
      password: data.password,
      realname: data.realname || data.username
    }
  })
}
