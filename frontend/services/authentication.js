import axios from 'axios';
import { useAuthStore } from '../stores/auth';

export default {
  login(payload) {
    const url = 'users/login/';
    return new Promise((resolve, reject) => {
      axios.post(url, payload).then((response) => {
        const authStore = useAuthStore();
        
        // ✅ Guardar token inmediatamente
        const token = response.data.token;
        authStore.storeToken(token);
        
        // ✅ Configurar axios para futuras peticiones
        axios.defaults.headers.common['Authorization'] = `Token ${token}`;
        
        resolve(true);
      }).catch((err) => {
        reject(err);
      });
    });
  },
  
  getUserInfo() {
    const url = 'users/view/';
    return new Promise((resolve, reject) => {
      axios.get(url).then((response) => {
        const authStore = useAuthStore();
        authStore.storeUser(response.data);
        resolve(response.data);
      }).catch((err) => {
        reject(err);
      });
    });
  },
  
  logout() {
    const authStore = useAuthStore();
    authStore.forgetToken();
  }
};
