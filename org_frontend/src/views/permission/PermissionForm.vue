<template>
  <el-dialog
    :model-value="visible"
    :title="formData.id ? '编辑权限' : '新增权限'"
    width="560px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
  >
    <el-form :model="form" ref="formRef" label-width="100px" :rules="rules">
      <el-form-item label="上级权限">
        <el-tree-select
          v-model="form.parentId"
          :data="parentOptions"
          :props="{ label: 'permissionName', value: 'id', children: 'children' }"
          placeholder="顶级模块（留空）"
          check-strictly
          clearable
          style="width: 100%;"
          :disabled="!!formData.id && formData.permissionType === 0 && !formData.parentId"
        />
      </el-form-item>
      <el-form-item label="权限名称" prop="permissionName">
        <el-input v-model="form.permissionName" placeholder="如：用户新增" />
      </el-form-item>
      <el-form-item label="权限编码" prop="permissionCode">
        <el-input
          v-model="form.permissionCode"
          placeholder="如 user:add"
          :disabled="!!formData.id"
        />
      </el-form-item>
      <el-form-item label="权限类型" prop="permissionType">
        <el-radio-group v-model="form.permissionType" :disabled="isModuleNode">
          <el-radio :value="0">菜单</el-radio>
          <el-radio :value="1">接口</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="关联菜单">
        <el-tree-select
          v-model="form.menuId"
          :data="menuTree"
          :props="{ label: 'menuName', value: 'id', children: 'children' }"
          placeholder="选择关联菜单"
          check-strictly
          clearable
          style="width: 100%;"
        />
      </el-form-item>
      <el-form-item label="API路径" v-if="form.permissionType === 1">
        <el-input v-model="form.apiPath" placeholder="如 POST /api/user/" />
      </el-form-item>
      <el-form-item label="排序">
        <el-input-number v-model="form.sortOrder" :min="0" :max="9999" />
      </el-form-item>
      <el-form-item label="状态">
        <el-radio-group v-model="form.status">
          <el-radio :value="1">启用</el-radio>
          <el-radio :value="0">禁用</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" placeholder="可选" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { permissionApi } from '@/api/permission'
import { menuApi } from '@/api/menu'
import type { Permission } from '@/types/permission'
import type { Menu } from '@/types/menu'

const props = defineProps<{
  visible: boolean
  formData: Partial<Permission>
  permTree: Permission[]
}>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()

const formRef = ref()
const submitting = ref(false)
const menuTree = ref<Menu[]>([])

const form = reactive({
  parentId: null as number | null,
  permissionName: '',
  permissionCode: '',
  permissionType: 1,
  menuId: null as number | null,
  apiPath: '',
  description: '',
  sortOrder: 0,
  status: 1,
})

const rules = {
  permissionName: [{ required: true, message: '请输入权限名称', trigger: 'blur' }],
  permissionCode: [{ required: true, message: '请输入权限编码', trigger: 'blur' }],
}

const isModuleNode = computed(
  () => !props.formData.parentId && props.formData.permissionType === 0 && !!props.formData.id
)

/** 上级仅可选模块节点（菜单类型且无 parent） */
const parentOptions = computed(() => {
  const onlyModules = (nodes: Permission[]): Permission[] =>
    nodes
      .filter((n) => n.permissionType === 0 && !n.parentId)
      .map((n) => ({
        ...n,
        children: n.children?.length ? onlyModules(n.children) : [],
      }))
  return onlyModules(props.permTree)
})

watch(
  () => props.visible,
  async (val) => {
    if (!val) return
    const menuRes = await menuApi.manageTree()
    menuTree.value = menuRes.data
    if (props.formData.id) {
      Object.assign(form, {
        parentId: props.formData.parentId ?? props.formData.parent ?? null,
        permissionName: props.formData.permissionName || '',
        permissionCode: props.formData.permissionCode || '',
        permissionType: props.formData.permissionType ?? 1,
        menuId: props.formData.menu ?? null,
        apiPath: props.formData.apiPath || '',
        description: props.formData.description || '',
        sortOrder: props.formData.sortOrder ?? 0,
        status: props.formData.status ?? 1,
      })
    } else {
      Object.assign(form, {
        parentId: props.formData.parentId ?? null,
        permissionName: '',
        permissionCode: '',
        permissionType: props.formData.permissionType ?? (props.formData.parentId ? 1 : 0),
        menuId: props.formData.menuId ?? null,
        apiPath: '',
        description: '',
        sortOrder: 0,
        status: 1,
      })
    }
  }
)

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    const payload = {
      parentId: form.parentId || null,
      permissionName: form.permissionName,
      permissionCode: form.permissionCode,
      permissionType: form.permissionType,
      menuId: form.menuId || null,
      apiPath: form.apiPath,
      description: form.description,
      sortOrder: form.sortOrder,
      status: form.status,
    }
    if (props.formData.id) {
      await permissionApi.update(props.formData.id, payload)
    } else {
      await permissionApi.create(payload)
    }
    ElMessage.success('操作成功')
    emit('update:visible', false)
    emit('saved')
  } finally {
    submitting.value = false
  }
}
</script>
