<template>

  <el-dialog

    :model-value="visible"

    :title="isEdit ? '编辑用户' : '新增用户'"

    width="620px"

    destroy-on-close

    @update:model-value="$emit('update:visible', $event)"

    @closed="resetForm"

  >

    <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">

      <el-row :gutter="16">

        <el-col :span="12">

          <el-form-item label="用户名" prop="username">

            <el-input v-model="form.username" :disabled="isEdit" placeholder="登录用户名" />

          </el-form-item>

        </el-col>

        <el-col :span="12">

          <el-form-item label="昵称" prop="nickname">

            <el-input v-model="form.nickname" placeholder="显示昵称" />

          </el-form-item>

        </el-col>

        <el-col :span="12">

          <el-form-item label="真实姓名">

            <el-input v-model="form.realName" placeholder="真实姓名" />

          </el-form-item>

        </el-col>

        <el-col :span="12">

          <el-form-item label="性别">

            <el-select v-model="form.gender" style="width: 100%;">

              <el-option label="未知" :value="0" />

              <el-option label="男" :value="1" />

              <el-option label="女" :value="2" />

            </el-select>

          </el-form-item>

        </el-col>

        <el-col :span="12">

          <el-form-item label="邮箱" prop="email">

            <el-input v-model="form.email" placeholder="邮箱" />

          </el-form-item>

        </el-col>

        <el-col :span="12">

          <el-form-item label="手机号" prop="telephone">

            <el-input v-model="form.telephone" placeholder="11 位手机号" maxlength="11" />

          </el-form-item>

        </el-col>

        <el-col :span="12">

          <el-form-item label="所属部门">
            <DeptTreeSelect
              v-model="form.departmentId"
              :data="deptTree"
              placeholder="请选择部门"
              clearable
            />
          </el-form-item>

        </el-col>

        <el-col :span="12">

          <el-form-item label="状态">

            <el-radio-group v-model="form.status">

              <el-radio :value="1">启用</el-radio>

              <el-radio :value="0">禁用</el-radio>

            </el-radio-group>

          </el-form-item>

        </el-col>

        <el-col v-if="showRoleField" :span="24">

          <el-form-item label="角色" prop="roleIds">

            <el-select v-model="form.roleIds" multiple placeholder="请选择角色" style="width: 100%;">

              <el-option v-for="r in roleList" :key="r.id" :label="r.roleName" :value="r.id">

                <span>{{ r.roleName }}</span>

                <span style="color: #909399; font-size: 12px; margin-left: 8px;">{{ r.roleCode }}</span>

              </el-option>

            </el-select>

          </el-form-item>

        </el-col>

        <el-col v-if="!isEdit" :span="12">

          <el-form-item label="初始密码" prop="password">

            <el-input
              v-model="form.password"
              type="password"
              show-password
              :placeholder="passwordPlaceholder"
            />
            <div class="password-hint">{{ passwordHint }}</div>

          </el-form-item>

        </el-col>

      </el-row>

    </el-form>

    <template #footer>

      <el-button @click="$emit('update:visible', false)">取消</el-button>

      <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>

    </template>

  </el-dialog>

</template>



<script setup lang="ts">

import { ref, reactive, watch, computed } from 'vue'
import { usePermission } from '@/composables/usePermission'

import { ElMessage } from 'element-plus'

import { userApi } from '@/api/user'

import { roleApi } from '@/api/role'

import { departmentApi } from '@/api/department'

import { configApi } from '@/api/config'
import DeptTreeSelect from '@/components/DeptTreeSelect.vue'

import { validateEmail } from '@/utils/validate'

import type { User } from '@/types/user'

import type { Role } from '@/types/role'

import type { Department } from '@/types/department'



const props = defineProps<{ visible: boolean; formData: Partial<User>; isEdit: boolean }>()

const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()

const { canUserAdd, canRoleAssign } = usePermission()
const showRoleField = computed(() =>
  props.isEdit ? canRoleAssign.value : (canUserAdd.value || canRoleAssign.value),
)



const formRef = ref()

const submitting = ref(false)

const roleList = ref<Role[]>([])

const deptTree = ref<Department[]>([])



const defaultForm = () => ({

  username: '',

  nickname: '',

  realName: '',

  gender: 0,

  email: '',

  telephone: '',

  departmentId: null as number | null,

  roleIds: [] as number[],

  status: 1,

  password: '',

})



const form = reactive(defaultForm())

const passwordPlaceholder = ref('留空则按系统配置生成')
const passwordHint = ref('与批量导入相同：启用 default_password 时按模板并强制首次登录改密')

async function loadPasswordPolicyHint() {
  try {
    const res = await configApi.getByKey('default_password')
    const tpl = res.data?.configValue?.trim()
    if (tpl) {
      passwordPlaceholder.value = '留空则按模板生成，可手动指定'
      passwordHint.value = `当前模板：${tpl}；留空时与导入一致，启用配置则须首次登录改密`
    } else {
      passwordPlaceholder.value = '留空则使用 123456'
      passwordHint.value = '配置未设置有效模板，留空使用 123456，不强制改密'
    }
  } catch {
    passwordPlaceholder.value = '留空则使用 123456'
    passwordHint.value = 'default_password 未启用，留空使用 123456'
  }
}

const rules = {

  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],

  nickname: [{ required: true, message: '请输入昵称', trigger: 'blur' }],

  email: [{

    validator: (_r: unknown, v: string, cb: (e?: Error) => void) => {

      if (v && !validateEmail(v)) cb(new Error('邮箱格式不正确'))

      else cb()

    },

    trigger: 'blur',

  }],

  telephone: [{

    validator: (_r: unknown, v: string, cb: (e?: Error) => void) => {

      if (v && !/^1\d{10}$/.test(v)) cb(new Error('手机号格式不正确'))

      else cb()

    },

    trigger: 'blur',

  }],

}



watch(() => props.visible, async (val) => {

  if (!val) return

  const [rolesRes, deptsRes] = await Promise.allSettled([
    showRoleField.value ? roleApi.all() : Promise.resolve(null),
    departmentApi.options(),
  ])

  roleList.value = rolesRes.status === 'fulfilled' && rolesRes.value ? rolesRes.value.data : []

  if (deptsRes.status === 'fulfilled') {
    deptTree.value = deptsRes.value.data
  }

  resetForm()

  if (!props.isEdit) {
    await loadPasswordPolicyHint()
  }

  if (props.isEdit && props.formData?.id) {

    const detail = await userApi.detail(props.formData.id)

    const d = detail.data

    Object.assign(form, {

      username: d.username,

      nickname: d.nickname,

      realName: d.realName || '',

      gender: d.gender ?? 0,

      email: d.email || '',

      telephone: d.telephone || '',

      departmentId: d.departmentId ?? null,

      roleIds: d.roles?.map((r) => r.id) || [],

      status: d.status ?? 1,

      password: '',

    })

  }

})



async function handleSubmit() {

  const valid = await formRef.value?.validate().catch(() => false)

  if (!valid) return

  submitting.value = true

  try {

    const payload = { ...form }

    if (props.isEdit) {

      delete (payload as { password?: string }).password
      if (!canRoleAssign.value) {
        delete (payload as { roleIds?: number[] }).roleIds
      }

      await userApi.update(props.formData.id!, payload)

    } else {

      const pwd = (payload.password || '').trim()
      if (pwd) {
        payload.password = pwd
      } else {
        delete (payload as { password?: string }).password
      }

      await userApi.create(payload)

    }

    ElMessage.success(props.isEdit ? '更新成功' : '新增成功')

    emit('update:visible', false)

    emit('saved')

  } finally {

    submitting.value = false

  }

}



function resetForm() {

  Object.assign(form, defaultForm())

  formRef.value?.clearValidate()

}

</script>

<style scoped lang="scss">
.password-hint {
  margin-top: 4px;
  font-size: 12px;
  color: #909399;
  line-height: 1.4;
}
</style>
