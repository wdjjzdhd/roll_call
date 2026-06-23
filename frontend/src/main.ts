import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import App from './App.vue'
import router from './router'
import './styles/index.css'

async function bootstrap() {
  if (import.meta.env.DEV && import.meta.env.VITE_USE_MOCK === 'true') {
    const { installMock } = await import('./mock')
    installMock()
  }

  createApp(App).use(createPinia()).use(router).use(ElementPlus).mount('#app')
}

void bootstrap()
