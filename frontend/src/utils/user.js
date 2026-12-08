import {ref} from 'vue';
import {getUserInfo,setToken,setUserInfo} from '@/utils/auth';


const userInfo = ref(getUserInfo() || {});

export function useUser() {
  function saveLoginData(data) {
    setToken(data.token);
    setUserInfo(data.user);
    userInfo.value = data.user;
  }

  function updateUser(user) {
    setUserInfo(user);
    userInfo.value = user;
  }

  function reloadUser() {
    const user = getUserInfo();
    if (user) {
      userInfo.value = user;
    }else{
        userInfo.value = {};
    }
  }

  return {
    userInfo,
    saveLoginData,
    updateUser,
    reloadUser,
    };
}