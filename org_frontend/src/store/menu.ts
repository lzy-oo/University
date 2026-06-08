import { defineStore } from 'pinia'
import { ref } from 'vue'
import { menuApi } from '@/api/menu'
import type { Menu } from '@/types/menu'

export const useMenuStore = defineStore('menu', () => {
  const menuTree = ref<Menu[]>([])

  async function fetchMenuTree() {
    const res = await menuApi.tree()
    menuTree.value = res.data
  }

  function clear() {
    menuTree.value = []
  }

  return { menuTree, fetchMenuTree, clear }
})
