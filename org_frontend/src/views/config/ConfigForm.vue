<template>
  <el-dialog
    :model-value="visible"
    :title="isEdit ? '编辑配置' : '新增配置'"
    width="640px"
    destroy-on-close
    @update:model-value="$emit('update:visible', $event)"
    @closed="resetForm"
  >
    <el-form :model="form" ref="formRef" label-width="100px" :rules="rules">
      <el-form-item v-if="!isEdit" label="快捷模板">
        <el-select
          placeholder="选择常用配置项（可选）"
          clearable
          style="width: 100%;"
          @change="applyPreset"
        >
          <el-option
            v-for="p in CONFIG_KEY_PRESETS"
            :key="p.key"
            :label="`${p.label} (${p.key})`"
            :value="p.key"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="配置键" prop="configKey">
        <el-input
          v-model="form.configKey"
          placeholder="如 site_name，小写字母与下划线"
          :disabled="isEdit"
        />
      </el-form-item>
      <el-form-item label="配置类型" prop="configType">
        <el-select v-model="form.configType" style="width: 100%;" @change="onTypeChange">
          <el-option
            v-for="t in CONFIG_TYPE_OPTIONS"
            :key="t.value"
            :label="t.label"
            :value="t.value"
          />
        </el-select>
      </el-form-item>
      <el-form-item label="配置值" prop="configValue">
        <el-switch
          v-if="form.configType === 2"
          v-model="boolValue"
          active-text="true"
          inactive-text="false"
        />
        <el-input-number
          v-else-if="form.configType === 1"
          v-model="numValue"
          style="width: 100%;"
          controls-position="right"
        />
        <el-input
          v-else-if="form.configType === 3"
          v-model="form.configValue"
          type="textarea"
          :rows="6"
          placeholder='{"key": "value"}'
          style="font-family: ui-monospace, monospace;"
        />
        <div v-else-if="form.configKey === 'site_logo'" class="logo-upload-block">
          <div class="logo-preview-row">
            <div class="logo-preview">
              <img v-if="logoPreviewUrl" :src="logoPreviewUrl" alt="Logo 预览" />
              <span v-else class="logo-preview-empty">暂无 Logo</span>
            </div>
            <div class="logo-actions">
              <el-button type="primary" :loading="logoUploading" @click="triggerLogoPick">
                上传 Logo
              </el-button>
              <input
                ref="logoInputRef"
                type="file"
                accept="image/jpeg,image/png,image/gif,image/webp"
                class="logo-file-input"
                @change="onLogoFileChange"
              />
              <el-button
                v-if="form.configValue"
                :loading="logoUploading"
                @click="handleLogoRemove"
              >
                清除
              </el-button>
            </div>
          </div>
          <el-input
            v-model="form.configValue"
            placeholder="上传后自动填入，也可粘贴图片 URL"
          />
          <p class="logo-hint">支持 jpg / png / gif / webp，建议 64×64 或 128×128 透明底</p>
        </div>
        <el-input
          v-else
          v-model="form.configValue"
          :type="form.configValue.length > 80 ? 'textarea' : 'text'"
          :rows="3"
          :placeholder="configValuePlaceholder"
        />
      </el-form-item>
      <el-form-item label="描述">
        <el-input v-model="form.description" type="textarea" :rows="2" placeholder="配置用途说明" />
      </el-form-item>
      <el-row :gutter="16">
        <el-col :span="12">
          <el-form-item label="排序">
            <el-input-number v-model="form.sortOrder" :min="0" :max="9999" style="width: 100%;" />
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
import { ElMessage } from 'element-plus'
import { configApi } from '@/api/config'
import { resolveMediaUrl } from '@/utils/media'
import { CONFIG_TYPE_OPTIONS, CONFIG_KEY_PRESETS } from '@/types/config'
import type { SysConfig } from '@/types/config'

const props = defineProps<{ visible: boolean; formData: Partial<SysConfig>; isEdit: boolean }>()
const emit = defineEmits<{ 'update:visible': [v: boolean]; saved: [] }>()

const formRef = ref()
const logoInputRef = ref<HTMLInputElement>()
const submitting = ref(false)
const logoUploading = ref(false)
const logoPreviewVersion = ref(0)

const defaultForm = () => ({
  configKey: '',
  configValue: '',
  configType: 0,
  description: '',
  sortOrder: 0,
  status: 1,
})

const form = reactive(defaultForm())

const logoPreviewUrl = computed(() => {
  const url = resolveMediaUrl(form.configValue)
  if (!url) return ''
  return `${url}${url.includes('?') ? '&' : '?'}v=${logoPreviewVersion.value}`
})

const boolValue = computed({
  get: () => ['true', '1', 'yes'].includes(String(form.configValue).toLowerCase()),
  set: (v: boolean) => { form.configValue = v ? 'true' : 'false' },
})

const numValue = computed({
  get: () => Number(form.configValue) || 0,
  set: (v: number | undefined) => { form.configValue = String(v ?? 0) },
})

const configValuePlaceholder = computed(() => {
  if (form.configKey === 'default_password') {
    return '模板示例：{username}@Org26（占位符：username、nickname、phone_last4）'
  }
  return '请输入配置值'
})

const rules = {
  configKey: [
    { required: true, message: '请输入配置键', trigger: 'blur' },
    {
      pattern: /^[a-z][a-z0-9_]*$/,
      message: '须以小写字母开头，仅含小写字母、数字、下划线',
      trigger: 'blur',
    },
  ],
  configValue: [{
    validator: (_: unknown, value: string, cb: (e?: Error) => void) => {
      if (form.configKey === 'site_logo') return cb()
      if (!value?.trim()) return cb(new Error('请输入配置值'))
      cb()
    },
    trigger: 'blur',
  }],
  configType: [{ required: true, message: '请选择类型', trigger: 'change' }],
}

async function refreshBranding() {
  const { useSiteStore } = await import('@/store/site')
  await useSiteStore().loadBranding()
}

function triggerLogoPick() {
  if (logoUploading.value) return
  logoInputRef.value?.click()
}

async function onLogoFileChange(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  if (!/^image\/(jpeg|png|gif|webp)$/i.test(file.type)) {
    ElMessage.warning('请选择 jpg、png、gif 或 webp 图片')
    return
  }
  logoUploading.value = true
  try {
    const res = await configApi.uploadLogo(file)
    form.configValue = res.data?.url || ''
    logoPreviewVersion.value += 1
    ElMessage.success('Logo 上传成功')
    await refreshBranding()
  } finally {
    logoUploading.value = false
  }
}

async function handleLogoRemove() {
  logoUploading.value = true
  try {
    await configApi.removeLogo()
    form.configValue = ''
    logoPreviewVersion.value += 1
    if (logoInputRef.value) logoInputRef.value.value = ''
    ElMessage.success('Logo 已清除')
    await refreshBranding()
  } finally {
    logoUploading.value = false
  }
}

function applyPreset(key: string) {
  const p = CONFIG_KEY_PRESETS.find((x) => x.key === key)
  if (!p) return
  form.configKey = p.key
  form.configType = p.type
  form.description = p.desc
  if (p.type === 2) form.configValue = 'false'
  else if (p.type === 1) form.configValue = '0'
  else if (p.type === 3) form.configValue = '{}'
  else if (p.key === 'default_password') form.configValue = '{username}@Org26'
  else form.configValue = ''
}

function onTypeChange() {
  if (form.configType === 2) form.configValue = 'false'
  else if (form.configType === 1) form.configValue = '0'
  else if (form.configType === 3 && !form.configValue.startsWith('{')) form.configValue = '{}'
}

watch(() => props.visible, (val) => {
  if (!val) return
  resetForm()
  if (props.isEdit && props.formData) {
    Object.assign(form, {
      configKey: props.formData.configKey || '',
      configValue: props.formData.configValue || '',
      configType: props.formData.configType ?? 0,
      description: props.formData.description || '',
      sortOrder: props.formData.sortOrder ?? 0,
      status: props.formData.status ?? 1,
    })
  }
})

async function handleSubmit() {
  if (form.configType === 3) {
    try {
      JSON.parse(form.configValue)
    } catch {
      ElMessage.error('JSON 格式不正确')
      return
    }
  }
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return
  submitting.value = true
  try {
    if (props.isEdit) {
      await configApi.update(props.formData.id!, { ...form })
    } else {
      await configApi.create({ ...form })
    }
    ElMessage.success(props.isEdit ? '更新成功' : '新增成功')
    if (['site_name', 'site_logo', 'footer_text'].includes(form.configKey)) {
      await refreshBranding()
    }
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
.logo-upload-block {
  width: 100%;
}
.logo-preview-row {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 12px;
}
.logo-preview {
  width: 72px;
  height: 72px;
  border: 1px dashed var(--el-border-color);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: var(--el-fill-color-light);
  img {
    max-width: 100%;
    max-height: 100%;
    object-fit: contain;
  }
}
.logo-preview-empty {
  font-size: 12px;
  color: var(--el-text-color-secondary);
}
.logo-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.logo-file-input {
  display: none;
}
.logo-hint {
  margin: 8px 0 0;
  font-size: 12px;
  color: var(--el-text-color-secondary);
}
</style>
