<template>
  <div class="profile-page">
    <div class="profile-hero">
      <div class="hero-avatar-wrap" @click="triggerAvatarPick">
        <el-avatar :size="88" :src="displayAvatar">
          {{ avatarLetter }}
        </el-avatar>
        <span class="avatar-edit-mask">
          <el-icon v-if="!avatarUploading"><Camera /></el-icon>
          <span>{{ avatarUploading ? '上传中' : '更换头像' }}</span>
        </span>
        <span class="online-dot" :class="{ on: profile.online }" :title="profile.online ? '在线' : '离线'" />
        <input
          ref="avatarInputRef"
          type="file"
          class="avatar-file-input"
          accept="image/jpeg,image/png,image/gif,image/webp"
          @change="onAvatarFileChange"
        />
      </div>
      <div class="hero-info">
        <h2 class="hero-name">{{ profile.nickname || profile.username || '—' }}</h2>
        <p class="hero-sub">
          {{ profile.username }}
          <span v-if="profile.position"> · {{ profile.position }}</span>
          <span v-else> · 未设置岗位</span>
        </p>
        <div class="hero-tags">
          <el-tag v-for="r in profile.roleNames" :key="r" size="small" type="info">{{ r }}</el-tag>
          <el-tag v-if="profile.online" size="small" type="success" effect="dark">在线</el-tag>
          <el-tag v-else size="small" type="info">离线</el-tag>
        </div>
      </div>
      <div class="hero-actions">
        <el-button type="primary" @click="editVisible = true">编辑资料</el-button>
        <el-button v-if="displayAvatar" plain class="hero-btn-plain" @click.stop="handleRemoveAvatar">
          恢复默认头像
        </el-button>
      </div>
    </div>

    <div class="page-header">
      <h2 class="page-title">个人中心</h2>
      <p class="page-desc">管理个人资料、安全设置与界面偏好</p>
    </div>

    <el-row :gutter="16">
      <!-- 左列 -->
      <el-col :xs="24" :lg="12">
        <el-card shadow="never" class="profile-card">
          <template #header>
            <div class="card-head">
              <span class="card-title"><el-icon><User /></el-icon> 个人信息</span>
              <el-button link type="primary" @click="editVisible = true">编辑资料</el-button>
            </div>
          </template>
          <div class="info-grid">
            <div class="info-item">
              <el-icon class="info-icon"><User /></el-icon>
              <div>
                <div class="info-label">用户名</div>
                <div class="info-value">{{ profile.username || '—' }}</div>
              </div>
            </div>
            <div class="info-item">
              <el-icon class="info-icon"><Briefcase /></el-icon>
              <div>
                <div class="info-label">岗位</div>
                <div class="info-value">{{ profile.position || '—' }}</div>
              </div>
            </div>
            <div class="info-item">
              <el-icon class="info-icon"><OfficeBuilding /></el-icon>
              <div>
                <div class="info-label">部门</div>
                <div class="info-value">
                  {{ profile.departmentName || '暂无部门' }}
                  <el-button
                    v-if="canShowJoinApply"
                    link
                    type="primary"
                    class="dept-apply-link"
                    @click="joinVisible = true"
                  >
                    申请加入
                  </el-button>
                </div>
              </div>
            </div>
            <div class="info-item">
              <el-icon class="info-icon"><Iphone /></el-icon>
              <div>
                <div class="info-label">手机号</div>
                <div class="info-value">{{ profile.telephone || '—' }}</div>
              </div>
            </div>
            <div class="info-item">
              <el-icon class="info-icon"><Calendar /></el-icon>
              <div>
                <div class="info-label">入职日期</div>
                <div class="info-value">{{ formatDate(profile.createTime) }}</div>
              </div>
            </div>
            <div class="info-item full">
              <el-icon class="info-icon"><Medal /></el-icon>
              <div>
                <div class="info-label">角色</div>
                <div class="info-value">
                  <el-tag v-for="r in profile.roleNames" :key="r" size="small" style="margin-right: 6px;">
                    {{ r }}
                  </el-tag>
                  <span v-if="!profile.roleNames?.length">—</span>
                </div>
              </div>
            </div>
          </div>
        </el-card>

        <el-card v-if="canShowJoinApply" shadow="never" class="profile-card">
          <template #header>
            <span class="card-title"><el-icon><OfficeBuilding /></el-icon> 申请加入部门</span>
          </template>
          <p class="dept-apply-desc">
            您当前未分配部门。可选择已开放申请的部门提交加入请求，由部门管理员审批；若部门开启自动审批，提交后将立即加入。
          </p>
          <el-button type="primary" @click="joinVisible = true">选择部门并申请</el-button>
          <el-table
            v-if="myJoinRequests.length"
            :data="myJoinRequests"
            size="small"
            stripe
            class="dept-apply-table"
          >
            <el-table-column prop="deptName" label="目标部门" min-width="100" />
            <el-table-column prop="reason" label="申请理由" min-width="120" show-overflow-tooltip />
            <el-table-column prop="status" label="状态" width="90" align="center">
              <template #default="{ row }">
                <el-tag :type="joinStatusType(row.status)" size="small">{{ joinStatusLabel(row.status) }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="createTime" label="申请时间" width="160">
              <template #default="{ row }">{{ formatDateTime(row.createTime) }}</template>
            </el-table-column>
          </el-table>
        </el-card>

        <el-card shadow="never" class="profile-card">
          <template #header>
            <span class="card-title"><el-icon><Setting /></el-icon> 个人偏好</span>
          </template>
          <div class="pref-section">
            <div class="pref-subtitle">界面设置</div>
            <div class="pref-row">
              <span>字体大小</span>
              <el-select v-model="prefStore.fontSize" style="width: 160px;" @change="prefStore.savePrefs">
                <el-option label="默认 (14px)" value="default" />
                <el-option label="较大 (16px)" value="large" />
                <el-option label="更大 (18px)" value="xlarge" />
              </el-select>
            </div>
            <div class="pref-row">
              <span>主题颜色</span>
              <el-select v-model="prefStore.themeColor" style="width: 160px;" @change="prefStore.savePrefs">
                <el-option label="海蓝" value="blue" />
                <el-option label="翠绿" value="green" />
                <el-option label="暖橙" value="orange" />
                <el-option label="紫韵" value="purple" />
              </el-select>
            </div>
            <div class="pref-row">
              <span>明暗模式</span>
              <el-radio-group v-model="prefStore.colorMode" @change="prefStore.savePrefs">
                <el-radio-button value="light">浅色</el-radio-button>
                <el-radio-button value="dark">深色</el-radio-button>
              </el-radio-group>
            </div>
          </div>
          <div class="pref-section">
            <div class="pref-subtitle">通知设置</div>
            <div class="pref-row">
              <span>消息提醒</span>
              <el-switch v-model="prefStore.messageNotify" @change="prefStore.savePrefs" />
            </div>
            <div class="pref-row">
              <span>邮件摘要</span>
              <el-switch v-model="prefStore.emailDigest" @change="prefStore.savePrefs" />
            </div>
          </div>
        </el-card>
      </el-col>

      <!-- 右列 -->
      <el-col :xs="24" :lg="12">
        <el-card shadow="never" class="profile-card">
          <template #header>
            <span class="card-title"><el-icon><Lock /></el-icon> 账号安全</span>
          </template>
          <div class="security-list">
            <div class="security-item" @click="pwdVisible = true">
              <div>
                <div class="security-title">登录密码</div>
                <div class="security-desc">定期更换密码，保障账号安全</div>
              </div>
              <el-icon><ArrowRight /></el-icon>
            </div>
            <div class="security-item" @click="loginLogVisible = true">
              <div>
                <div class="security-title">登录记录</div>
                <div class="security-desc">
                  最近登录：{{ formatDateTime(profile.lastLoginTime) }}
                </div>
              </div>
              <el-icon><ArrowRight /></el-icon>
            </div>
            <div class="security-item" @click="opLogVisible = true">
              <div>
                <div class="security-title">操作日志</div>
                <div class="security-desc">查看本人在系统中的操作记录</div>
              </div>
              <el-icon><ArrowRight /></el-icon>
            </div>
          </div>
          <el-alert
            type="info"
            :closable="false"
            show-icon
            title="建议定期更换密码，并避免在多个系统中复用相同密码。"
            class="security-tip"
          />
        </el-card>

        <el-card shadow="never" class="profile-card">
          <template #header>
            <span class="card-title"><el-icon><Message /></el-icon> 邮箱绑定</span>
          </template>
          <div v-if="profile.email" class="email-bound">
            <el-icon class="email-ok" color="#67c23a"><CircleCheckFilled /></el-icon>
            <div>
              <div class="email-status">已绑定邮箱</div>
              <div class="email-addr">{{ profile.email }}</div>
            </div>
          </div>
          <el-empty v-else description="尚未绑定邮箱" :image-size="64" />
          <div class="email-actions">
            <el-button type="primary" @click="emailEditVisible = true">
              {{ profile.email ? '更换邮箱' : '绑定邮箱' }}
            </el-button>
            <el-button v-if="profile.email" @click="handleUnbindEmail">解绑</el-button>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 编辑资料 -->
    <el-dialog v-model="editVisible" title="编辑个人资料" width="480px" destroy-on-close>
      <el-form ref="editFormRef" :model="editForm" label-width="90px" :rules="editRules">
        <el-form-item label="昵称" prop="nickname">
          <el-input v-model="editForm.nickname" />
        </el-form-item>
        <el-form-item label="真实姓名">
          <el-input v-model="editForm.realName" />
        </el-form-item>
        <el-form-item label="手机号" prop="telephone">
          <el-input v-model="editForm.telephone" />
        </el-form-item>
        <el-form-item label="岗位">
          <el-input v-model="editForm.position" placeholder="如：系统管理员" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveProfile">保存</el-button>
      </template>
    </el-dialog>

    <!-- 邮箱 -->
    <el-dialog v-model="emailEditVisible" :title="profile.email ? '更换邮箱' : '绑定邮箱'" width="440px">
      <el-form ref="emailFormRef" :model="emailForm" :rules="emailRules" label-width="80px">
        <el-form-item label="邮箱" prop="email">
          <el-input v-model="emailForm.email" placeholder="请输入邮箱地址" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="emailEditVisible = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="saveEmail">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="joinVisible" title="申请加入部门" width="480px" destroy-on-close @open="loadJoinData">
      <el-form label-width="88px">
        <el-form-item label="目标部门" required>
          <el-select
            v-model="joinForm.departmentId"
            placeholder="请选择开放申请的部门"
            filterable
            style="width: 100%;"
            :loading="joinOptionsLoading"
          >
            <el-option
              v-for="d in joinOptions"
              :key="d.id"
              :label="joinOptionLabel(d)"
              :value="d.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="申请理由">
          <el-input
            v-model="joinForm.reason"
            type="textarea"
            :rows="3"
            maxlength="500"
            show-word-limit
            placeholder="简要说明申请原因（可选）"
          />
        </el-form-item>
      </el-form>
      <el-empty v-if="!joinOptionsLoading && !joinOptions.length" description="暂无开放申请的部门，请联系管理员分配" />
      <template #footer>
        <el-button @click="joinVisible = false">取消</el-button>
        <el-button type="primary" :loading="joinSubmitting" :disabled="!joinOptions.length" @click="submitJoin">
          提交申请
        </el-button>
      </template>
    </el-dialog>

    <ChangePasswordDialog v-model:visible="pwdVisible" />
    <ProfileLogsDialog v-model:visible="loginLogVisible" title="登录记录" filter="login" />
    <ProfileLogsDialog v-model:visible="opLogVisible" title="操作日志" filter="all" />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Camera } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import { userApi } from '@/api/user'
import { departmentApi } from '@/api/department'
import { useAuthStore } from '@/store/auth'
import { usePermission } from '@/composables/usePermission'
import { usePreferencesStore } from '@/store/preferences'
import { validateEmail, validatePhone } from '@/utils/validate'
import { resolveMediaUrl } from '@/utils/media'
import ChangePasswordDialog from '@/components/profile/ChangePasswordDialog.vue'
import ProfileLogsDialog from '@/components/profile/ProfileLogsDialog.vue'
import type { UserProfile } from '@/types/user'
import type { DeptJoinOption, DeptJoinRequest } from '@/types/department'

const authStore = useAuthStore()
const prefStore = usePreferencesStore()
const { canDeptJoinApply } = usePermission()

const profile = ref<Partial<UserProfile>>({})
const editVisible = ref(false)
const emailEditVisible = ref(false)
const pwdVisible = ref(false)
const loginLogVisible = ref(false)
const opLogVisible = ref(false)
const saving = ref(false)
const avatarUploading = ref(false)
const avatarInputRef = ref<HTMLInputElement>()
const joinVisible = ref(false)
const joinSubmitting = ref(false)
const joinOptionsLoading = ref(false)
const joinOptions = ref<DeptJoinOption[]>([])
const myJoinRequests = ref<DeptJoinRequest[]>([])
const joinForm = reactive({ departmentId: undefined as number | undefined, reason: '' })

const hasDepartment = computed(() => !!(profile.value.departmentId || profile.value.departmentName))
const canShowJoinApply = computed(() => !hasDepartment.value && canDeptJoinApply.value)

const editFormRef = ref()
const emailFormRef = ref()
const editForm = reactive({ nickname: '', realName: '', telephone: '', position: '' })

const displayAvatar = computed(() =>
  resolveMediaUrl(profile.value.avatar || authStore.userInfo?.avatar),
)

const avatarLetter = computed(() => {
  const n = profile.value.nickname || profile.value.username || '用'
  return n.charAt(0)
})

function triggerAvatarPick() {
  if (avatarUploading.value) return
  avatarInputRef.value?.click()
}

async function onAvatarFileChange(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  if (!/^image\/(jpeg|png|gif|webp)$/i.test(file.type)) {
    ElMessage.warning('请选择 jpg、png、gif 或 webp 图片')
    return
  }
  avatarUploading.value = true
  try {
    const res = await userApi.uploadAvatar(file)
    const url = res.data?.url || ''
    profile.value.avatar = url
    if (authStore.userInfo) {
      authStore.userInfo.avatar = url
    }
    await authStore.fetchUserInfo()
    ElMessage.success('头像已更新')
  } finally {
    avatarUploading.value = false
  }
}

async function handleRemoveAvatar() {
  await ElMessageBox.confirm('确定恢复为默认头像？', '提示', { type: 'warning' })
  await userApi.removeAvatar()
  profile.value.avatar = ''
  if (authStore.userInfo) {
    authStore.userInfo.avatar = ''
  }
  await authStore.fetchUserInfo()
  ElMessage.success('已恢复默认头像')
}
const emailForm = reactive({ email: '' })

const editRules = {
  nickname: [{ required: true, message: '请输入昵称', trigger: 'blur' }],
  telephone: [{
    validator: (_: unknown, val: string, cb: (e?: Error) => void) => {
      if (!val || validatePhone(val)) cb()
      else cb(new Error('手机号格式不正确'))
    },
    trigger: 'blur',
  }],
}
const emailRules = {
  email: [{
    required: true,
    validator: (_: unknown, val: string, cb: (e?: Error) => void) => {
      if (validateEmail(val)) cb()
      else cb(new Error('邮箱格式不正确'))
    },
    trigger: 'blur',
  }],
}

function formatDate(v?: string) {
  return v ? dayjs(v).format('YYYY/MM/DD') : '—'
}
function formatDateTime(v?: string | null) {
  return v ? dayjs(v).format('YYYY-MM-DD HH:mm') : '暂无记录'
}

function joinStatusLabel(s: number) {
  return ({ 0: '待审批', 1: '已通过', 2: '已拒绝' } as Record<number, string>)[s] ?? '—'
}

function joinStatusType(s: number) {
  return ({ 0: 'warning', 1: 'success', 2: 'danger' } as Record<number, string>)[s] ?? 'info'
}

function joinOptionLabel(d: DeptJoinOption) {
  const parent = d.parentName ? `（${d.parentName}）` : ''
  const auto = d.autoApprove ? ' · 自动审批' : ''
  return `${d.deptName}${parent}${auto}`
}

async function loadJoinData() {
  joinOptionsLoading.value = true
  joinForm.departmentId = undefined
  joinForm.reason = ''
  try {
    const [optRes, reqRes] = await Promise.all([
      departmentApi.joinOptions(),
      departmentApi.myJoinRequests(),
    ])
    joinOptions.value = optRes.data
    myJoinRequests.value = reqRes.data
  } finally {
    joinOptionsLoading.value = false
  }
}

async function loadMyJoinRequests() {
  if (!canDeptJoinApply.value || hasDepartment.value) return
  try {
    const res = await departmentApi.myJoinRequests()
    myJoinRequests.value = res.data
  } catch {
    /* ignore */
  }
}

async function submitJoin() {
  if (!joinForm.departmentId) {
    ElMessage.warning('请选择部门')
    return
  }
  joinSubmitting.value = true
  try {
    const res = await departmentApi.applyJoin(joinForm.departmentId, joinForm.reason)
    ElMessage.success(res.message || '申请已提交')
    joinVisible.value = false
    await authStore.fetchUserInfo()
    await loadProfile()
    await loadMyJoinRequests()
  } finally {
    joinSubmitting.value = false
  }
}

async function loadProfile() {
  const res = await userApi.getProfile()
  profile.value = res.data
  Object.assign(editForm, {
    nickname: res.data.nickname || '',
    realName: res.data.realName || '',
    telephone: res.data.telephone || '',
    position: res.data.position || '',
  })
  emailForm.email = res.data.email || ''
}

async function saveProfile() {
  const valid = await editFormRef.value?.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    await userApi.updateProfile(editForm)
    await authStore.fetchUserInfo()
    await loadProfile()
    editVisible.value = false
    ElMessage.success('资料已更新')
  } finally {
    saving.value = false
  }
}

async function saveEmail() {
  const valid = await emailFormRef.value?.validate().catch(() => false)
  if (!valid) return
  saving.value = true
  try {
    await userApi.updateProfile({ email: emailForm.email })
    await loadProfile()
    emailEditVisible.value = false
    ElMessage.success('邮箱已更新')
  } finally {
    saving.value = false
  }
}

async function handleUnbindEmail() {
  await ElMessageBox.confirm('确定解绑当前邮箱？', '提示', { type: 'warning' })
  await userApi.updateProfile({ email: '' })
  await loadProfile()
  ElMessage.success('已解绑邮箱')
}

onMounted(async () => {
  await loadProfile()
  await loadMyJoinRequests()
})
</script>

<style scoped lang="scss">
.profile-page {
  max-width: 1200px;
}

.dept-apply-link {
  margin-left: 8px;
  vertical-align: baseline;
}

.dept-apply-desc {
  margin: 0 0 16px;
  font-size: 13px;
  color: var(--el-text-color-secondary);
  line-height: 1.6;
}

.dept-apply-table {
  margin-top: 16px;
}
.profile-hero {
  display: flex;
  align-items: center;
  gap: 20px;
  padding: 24px;
  margin-bottom: 20px;
  border-radius: 12px;
  background: linear-gradient(135deg, #1677ff 0%, #4096ff 55%, #69b1ff 100%);
  color: #fff;
  box-shadow: 0 8px 24px rgba(22, 119, 255, 0.25);
}
.hero-avatar-wrap {
  position: relative;
  flex-shrink: 0;
  cursor: pointer;
  :deep(.el-avatar) {
    border: 3px solid rgba(255, 255, 255, 0.85);
    font-size: 28px;
    font-weight: 600;
  }
  &:hover .avatar-edit-mask {
    opacity: 1;
  }
}
.avatar-file-input {
  display: none;
}
.avatar-edit-mask {
  position: absolute;
  inset: 0;
  border-radius: 50%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 2px;
  font-size: 12px;
  color: #fff;
  background: rgba(0, 0, 0, 0.45);
  opacity: 0;
  transition: opacity 0.2s;
  pointer-events: none;
}
.hero-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-left: auto;
}
.hero-btn-plain {
  color: #fff !important;
  border-color: rgba(255, 255, 255, 0.65) !important;
  background: transparent !important;
  &:hover {
    background: rgba(255, 255, 255, 0.15) !important;
  }
}
.online-dot {
  position: absolute;
  right: 4px;
  bottom: 4px;
  width: 14px;
  height: 14px;
  border-radius: 50%;
  background: #bfbfbf;
  border: 2px solid #fff;
  &.on {
    background: #52c41a;
    box-shadow: 0 0 8px rgba(82, 196, 26, 0.8);
  }
}
.hero-info {
  flex: 1;
  min-width: 0;
}
.hero-name {
  margin: 0 0 6px;
  font-size: 22px;
  font-weight: 600;
}
.hero-sub {
  margin: 0 0 10px;
  font-size: 14px;
  opacity: 0.9;
}
.hero-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.page-header {
  margin-bottom: 20px;
  .page-title {
    margin: 0 0 6px;
    font-size: 22px;
    font-weight: 600;
    color: #303133;
  }
  .page-desc {
    margin: 0;
    font-size: 14px;
    color: #909399;
  }
}
.profile-card {
  margin-bottom: 16px;
  border-radius: 8px;
  :deep(.el-card__header) {
    padding: 14px 18px;
    border-bottom: 1px solid #f0f2f5;
  }
}
.card-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.card-title {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-weight: 600;
  font-size: 15px;
}
.info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px 16px;
}
.info-item {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  &.full {
    grid-column: 1 / -1;
  }
}
.info-icon {
  color: var(--el-color-primary, #409eff);
  font-size: 18px;
  margin-top: 2px;
}
.info-label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}
.info-value {
  font-size: 14px;
  color: #303133;
  font-weight: 500;
}
.pref-section {
  margin-bottom: 16px;
  &:last-child {
    margin-bottom: 0;
  }
}
.pref-subtitle {
  font-size: 13px;
  color: #606266;
  font-weight: 600;
  margin-bottom: 12px;
}
.pref-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
  font-size: 14px;
  color: #606266;
}
.security-list {
  margin-bottom: 12px;
}
.security-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: background 0.2s;
  &:hover {
    background: #f5f7fa;
  }
}
.security-title {
  font-size: 14px;
  font-weight: 500;
  color: #303133;
}
.security-desc {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
.security-tip {
  margin-top: 8px;
}
.email-bound {
  display: flex;
  gap: 12px;
  align-items: center;
  padding: 12px 0 16px;
}
.email-ok {
  font-size: 36px;
}
.email-status {
  font-size: 14px;
  color: #67c23a;
  font-weight: 500;
}
.email-addr {
  font-size: 15px;
  color: #303133;
  margin-top: 4px;
}
.email-actions {
  display: flex;
  gap: 10px;
}
</style>
