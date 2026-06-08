import { createApp } from 'vue'
import { createPinia } from 'pinia'
import ElementPlus from 'element-plus'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import 'element-plus/theme-chalk/index.css'
import 'element-plus/theme-chalk/dark/css-vars.css'
import router from './router'
import App from './App.vue'
import { vPermission } from './directives/permission'
import { usePreferencesStore } from './store/preferences'
import { useSiteStore } from './store/site'
import './styles/index.scss'

async function bootstrap() {
  const app = createApp(App)
  const pinia = createPinia()

  app.use(pinia)
  usePreferencesStore().applyToDocument()
  await useSiteStore().loadBranding()
  app.use(router)
  app.use(ElementPlus, { locale: undefined })

  for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
    app.component(key, component)
  }

  app.directive('permission', vPermission)
  app.mount('#app')
}

bootstrap()
