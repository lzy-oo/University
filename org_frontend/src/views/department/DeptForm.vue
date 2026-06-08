<template>
  <el-dialog
    :model-value="visible"
    :title="formData.id ? '编辑部门' : '新增部门'"
    width="560px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
  >
    <el-form :model="form" ref="formRef" label-width="100px" :rules="rules">
      <el-form-item label="上级部门">
        <el-input
          v-if="parentReadonly"
          :model-value="parentReadonlyLabel"
          disabled
        />
        <DeptTreeSelect
          v-else
          v-model="form.parentId"
          :data="deptTreeOptions"
          placeholder="不选则为顶级部门"
          :exclude-subtree-of="formData.id ?? null"
          show-status
          :clearable="!isEdit"
        />
        <div v-if="parentReadonly" class="form-tip block-tip">
          上级部门不在您的可管理范围内，仅展示不可修改。
        </div>
      </el-form-item>
      <el-form-item label="部门名称" prop="deptName">
        <el-input v-model="form.deptName" placeholder="请输入部门名称" maxlength="64" show-word-limit />
      </el-form-item>
      <el-form-item label="部门编码" prop="deptCode">
        <el-input v-model="form.deptCode" placeholder="如 RD、HQ（同级唯一，可选）" maxlength="32" />
      </el-form-item>
      <el-form-item label="部门描述">
        <el-input v-model="form.description" type="textarea" :rows="2" maxlength="500" show-word-limit placeholder="部门职责说明" />
      </el-form-item>
      <el-form-item label="负责人">
        <DeptLeaderSelect
          v-model="form.leaderId"
          :dept-id="formData.id ?? null"
          :parent-id="formData.id ? null : (form.parentId || null)"
          :disabled="!formData.id && !form.parentId"
          placeholder="从本部门或上级部门成员中选择"
        />
        <div v-if="!formData.id && !form.parentId" class="form-tip block-tip">
          新建顶级部门请先保存；新建子部门请先选择上级部门后再指定负责人。
        </div>
      </el-form-item>
      <el-form-item label="联系电话" prop="phone">
        <el-input v-model="form.phone" placeholder="手机或座机" maxlength="20" />
      </el-form-item>
      <el-form-item label="邮箱" prop="email">
        <el-input v-model="form.email" placeholder="请输入邮箱" maxlength="128" />
      </el-form-item>
      <el-form-item label="允许申请加入">
        <el-switch v-model="form.allowJoin" :active-value="1" :inactive-value="0" />
      </el-form-item>
      <el-form-item label="自动审批">
        <el-switch v-model="form.autoApprove" :active-value="1" :inactive-value="0" :disabled="!form.allowJoin" />
        <span class="form-tip">须先开启「允许申请加入」</span>
      </el-form-item>
      <el-form-item label="排序">
        <el-input-number v-model="form.sortOrder" :min="0" :max="9999" />
        <span class="form-tip">数字越小越靠前</span>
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
import { ref, reactive, watch, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { departmentApi } from '@/api/department'
import DeptTreeSelect from '@/components/DeptTreeSelect.vue'
import DeptLeaderSelect from '@/components/DeptLeaderSelect.vue'
import { validateEmail, validatePhone } from '@/utils/validate'
import type { Department } from '@/types/department'

const props = defineProps<{ visible: boolean; formData: Partial<Department> }>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()

const formRef = ref()
const submitting = ref(false)
const deptTree = ref<Department[]>([])
const isEdit = computed(() => !!props.formData.id)
const lockedParentId = ref<number | null>(null)
const lockedParentName = ref('')
const form = reactive({
  deptName: '',
  deptCode: '',
  description: '',
  allowJoin: 0,
  autoApprove: 0,
  parentId: null as number | null,
  leaderId: null as number | null,
  phone: '',
  email: '',
  sortOrder: 0,
  status: 1,
})

const rules = {
  deptName: [{ required: true, message: '请输入部门名称', trigger: 'blur' }],
  phone: [{
    validator: (_: unknown, val: string, cb: (e?: Error) => void) => {
      if (!val || validatePhone(val) || /^[\d\-()+\s]{7,20}$/.test(val)) cb()
      else cb(new Error('请输入正确的电话格式'))
    },
    trigger: 'blur',
  }],
  email: [{
    validator: (_: unknown, val: string, cb: (e?: Error) => void) => {
      if (!val || validateEmail(val)) cb()
      else cb(new Error('邮箱格式不正确'))
    },
    trigger: 'blur',
  }],
}

function findDeptNode(nodes: Department[], id: number): Department | null {
  for (const n of nodes) {
    if (n.id === id) return n
    const sub = findDeptNode(n.children || [], id)
    if (sub) return sub
  }
  return null
}

function flattenDeptIds(nodes: Department[]): Set<number> {
  const ids = new Set<number>()
  const walk = (list: Department[]) => {
    for (const n of list) {
      ids.add(n.id)
      if (n.children?.length) walk(n.children)
    }
  }
  walk(nodes)
  return ids
}

/** 编辑时排除自身及子节点，避免循环引用 */
const deptTreeOptions = computed(() => {
  if (!props.formData.id) return deptTree.value
  const excludeIds = new Set<number>()
  const collect = (node: Department) => {
    excludeIds.add(node.id)
    node.children?.forEach(collect)
  }
  const self = findDeptNode(deptTree.value, props.formData.id)
  if (self) collect(self)

  const filterNodes = (nodes: Department[]): Department[] =>
    nodes
      .filter((n) => !excludeIds.has(n.id))
      .map((n) => ({ ...n, children: filterNodes(n.children || []) }))

  return filterNodes(deptTree.value)
})

/** 上级部门不在可选树内时只读展示（范围外上级 / 可选列表为空） */
const parentReadonly = computed(() => {
  if (!isEdit.value || lockedParentId.value == null) return false
  const pickerIds = flattenDeptIds(deptTreeOptions.value)
  return !pickerIds.has(lockedParentId.value)
})

const parentReadonlyLabel = computed(() => lockedParentName.value || '—')

watch(
  () => props.visible,
  async (val) => {
    if (!val) return
    lockedParentId.value = null
    lockedParentName.value = ''
    const [treeRes, detailRes] = await Promise.all([
      departmentApi.tree({ all: 1 }),
      props.formData.id ? departmentApi.detail(props.formData.id) : Promise.resolve(null),
    ])
    deptTree.value = treeRes.data
    const detail = detailRes?.data
    const source = detail || props.formData
    if (props.formData.id) {
      const parentId = source.parentId ?? source.parent ?? null
      lockedParentId.value = parentId
      lockedParentName.value = source.parentName || ''
      Object.assign(form, {
        deptName: source.deptName || '',
        deptCode: source.deptCode || '',
        description: source.description || '',
        allowJoin: source.allowJoin ?? 0,
        autoApprove: source.autoApprove ?? 0,
        parentId,
        leaderId: source.leaderId ?? null,
        phone: source.phone || '',
        email: source.email || '',
        sortOrder: source.sortOrder ?? 0,
        status: source.status ?? 1,
      })
    } else {
      Object.assign(form, {
        deptName: '',
        deptCode: '',
        description: '',
        allowJoin: 0,
        autoApprove: 0,
        parentId: props.formData.parentId || null,
        leaderId: null,
        phone: '',
        email: '',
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
    const parentId = parentReadonly.value ? lockedParentId.value : (form.parentId || null)
    const payload = { ...form, parentId, leaderId: form.leaderId || null }
    if (props.formData.id) await departmentApi.update(props.formData.id, payload)
    else await departmentApi.create(payload)
    ElMessage.success('操作成功')
    emit('update:visible', false)
    emit('saved')
  } finally {
    submitting.value = false
  }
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
}
</style>
