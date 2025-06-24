// src/store.js
import { ref, computed } from 'vue';

// ref()는 반응형 변수를 만듭니다.
export const token = ref(localStorage.getItem('access_token') || null);

export function setToken(newToken) {
  token.value = newToken;
  if (newToken) {
    localStorage.setItem('access_token', newToken);
  } else {
    localStorage.removeItem('access_token');
  }
}

export const isLoggedIn = computed(() => !!token.value);

export function logout() {
  setToken(null);
}
