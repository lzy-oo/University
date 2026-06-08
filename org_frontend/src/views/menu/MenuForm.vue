<template>
  <el-dialog :model-value="visible" :title="formData.id ? '编辑菜单' : '新增菜单'" width="560px" @update:model-value="$emit('update:visible', $event)">
    <el-form :model="form" ref="formRef" label-width="100px" :rules="rules">
      <el-form-item label="上级菜单">
        <el-tree-select v-model="form.parentId" :data="menuTree" :props="{ label: 'menuName', value: 'id', children: 'children' }" placeholder="顶级菜单" check-strictly clearable style="width:100%" />
      </el-form-item>
      <el-form-item label="菜单名称" prop="menuName">
        <el-input v-model="form.menuName" placeholder="请输入菜单名称" />
      </el-form-item>
      <el-form-item label="菜单类型" prop="menuType">
        <el-radio-group v-model="form.menuType">
          <el-radio :value="0">目录</el-radio>
          <el-radio :value="1">菜单</el-radio>
          <el-radio :value="2">按钮</el-radio>
        </el-radio-group>
        <div v-if="form.menuType === 0" class="form-tip block-tip">
          目录用于分组，侧栏会显示为可展开项；请在其下新增子菜单，或参考「仪表盘」改为「菜单」类型并填写组件路径。
        </div>
      </el-form-item>
      <el-form-item label="路由路径" v-if="form.menuType !== 2">
        <el-input v-model="form.path" placeholder="请输入路由路径" />
      </el-form-item>
      <el-form-item label="组件路径" v-if="form.menuType === 1">
        <el-input v-model="form.component" placeholder="请输入组件路径" />
      </el-form-item>
      <el-form-item label="图标" v-if="form.menuType !== 2">
        <MenuIconPicker v-model="form.icon" />
      </el-form-item>
      <el-form-item label="权限标识" v-if="form.menuType !== 0">
        <el-input v-model="form.permission" placeholder="请输入权限标识" />
      </el-form-item>
      <el-form-item label="是否可见">
        <el-radio-group v-model="form.visible">
          <el-radio :value="1">显示</el-radio>
          <el-radio :value="0">隐藏</el-radio>
        </el-radio-group>
      </el-form-item>
      <el-form-item label="状态">
        <el-radio-group v-model="form.status">
          <el-radio :value="1">启用</el-radio>
          <el-radio :value="0">禁用</el-radio>
        </el-radio-group>
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="$emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, reactive, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { menuApi } from '@/api/menu'
import MenuIconPicker from '@/components/MenuIconPicker.vue'
import type { Menu } from '@/types/menu'

const props = defineProps<{ visible: boolean; formData: Partial<Menu> }>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()
const formRef = ref()
const submitting = ref(false)
const menuTree = ref<Menu[]>([])
const form = reactive({ parentId: 0, menuName: '', menuType: 0, path: '', component: '', icon: '', permission: '', visible: 1, isFrame: 0, status: 1 })
const rules = { menuName: [{ required: true, message: '请输入菜单名称', trigger: 'blur' }] }

watch(() => props.visible, async (val) => {
  if (val) {
    const res = await menuApi.manageTree()
    menuTree.value = res.data
    if (props.formData.id) Object.assign(form, props.formData)
    else Object.assign(form, { parentId: props.formData.parentId || 0, menuName: '', menuType: 0, path: '', component: '', icon: '', permission: '', visible: 1, isFrame: 0, status: 1 })
  }
})

function buildPayload() {
  const parentId = form.parentId ? form.parentId : null
  const payload = { ...form, parentId }
  if (form.menuType === 0) {
    payload.component = ''
    payload.permission = ''
  }
  if (form.menuType === 2) {
    payload.path = ''
    payload.component = ''
    payload.icon = ''
  }
  return payload
}

async function handleSubmit() {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    const payload = buildPayload()
    if (props.formData.id) await menuApi.update(props.formData.id, payload)
    else await menuApi.create(payload)
    ElMessage.success('操作成功')
    emit('update:visible', false); emit('saved')
  } finally { submitting.value = false }
}
</script>

<style scoped>
.form-tip {
  margin-left: 8px;
  font-size: 12px;
  color: #909399;
}
.block-tip {
  display: block;
  margin-top: 6px;
  margin-left: 0;
  line-height: 1.5;
}
</style>
