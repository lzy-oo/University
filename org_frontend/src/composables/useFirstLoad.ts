import { ref } from 'vue'

/** 首次加载用骨架屏，后续刷新仅用表格 loading */
export function useFirstLoad() {
  const isFirstLoad = ref(true)

  function markLoaded() {
    isFirstLoad.value = false
  }

  return { isFirstLoad, markLoaded }
}
