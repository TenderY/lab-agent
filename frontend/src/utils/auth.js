//存储token、用户信息、获取token、用户信息、删除token、用户信息

const TOKEN_KEY = 'token';
const USER_KEY = 'userInfo';

export function getToken() {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token) {
  localStorage.setItem(TOKEN_KEY, token);
}

export function removeToken() {
  localStorage.removeItem(TOKEN_KEY);
}

export function getUserInfo() {
  const userInfo = localStorage.getItem(USER_KEY);
  return userInfo ? JSON.parse(userInfo) : null;
}

export function setUserInfo(userInfo) {
  localStorage.setItem(USER_KEY, JSON.stringify(userInfo));
}
export function removeUserInfo() {
  localStorage.removeItem(USER_KEY);
}

export function logout() {
    removeToken();
    removeUserInfo();
}
