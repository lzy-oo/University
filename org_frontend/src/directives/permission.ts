import type { Directive, DirectiveBinding } from 'vue'
import { usePermissionStore } from '@/store/permission'

function applyPermission(el: HTMLElement, binding: DirectiveBinding<string>) {
  const permissionCode = binding.value
  if (!permissionCode) return
  const store = usePermissionStore()
  const allowed = store.hasPermission(permissionCode)
  if (!allowed) {
    el.remove()
  }
}

export const vPermission: Directive = {
  mounted(el, binding) {
    applyPermission(el as HTMLElement, binding)
  },
  updated(el, binding) {
    applyPermission(el as HTMLElement, binding)
  },
}
