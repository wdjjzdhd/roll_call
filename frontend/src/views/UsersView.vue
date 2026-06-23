<template>
  <div class="page-stack">
    <div class="page-toolbar">
      <div class="filter-row">
        <el-input v-model="query.keyword" clearable placeholder="搜索账号、姓名或班级" class="search-input" @keyup.enter="search"><template #prefix>⌕</template></el-input>
        <el-select v-model="query.role" placeholder="全部角色" clearable><el-option label="学生" value="student" /><el-option label="教师" value="teacher" /></el-select>
        <el-select v-model="query.is_active" placeholder="全部状态" clearable><el-option label="已启用" :value="true" /><el-option label="已停用" :value="false" /></el-select>
        <el-button @click="search">查询</el-button>
      </div>
      <el-button type="primary" @click="openCreate">＋ 新增用户</el-button>
    </div>
    <section class="content-card table-card">
      <div class="section-head"><div><span class="eyebrow">USER DIRECTORY</span><h3>学生与教师</h3></div><span class="record-count">共 {{ total }} 人</span></div>
      <el-table v-loading="loading" :data="items" stripe>
        <el-table-column label="用户" min-width="180"><template #default="{ row }"><div class="person-cell"><span>{{ row.real_name.slice(0, 1) }}</span><div><strong>{{ row.real_name }}</strong><small>@{{ row.username }}</small></div></div></template></el-table-column>
        <el-table-column label="角色" width="100"><template #default="{ row }"><el-tag :type="row.role === 'teacher' ? 'warning' : 'info'" effect="plain">{{ roleLabel(row) }}</el-tag></template></el-table-column>
        <el-table-column prop="class_name" label="班级" min-width="150" />
        <el-table-column label="状态" width="100"><template #default="{ row }"><span class="status-dot" :class="{ off: !row.is_active }">{{ row.is_active ? '已启用' : '已停用' }}</span></template></el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="150"><template #default="{ row }">{{ formatDateTime(row.created_at) }}</template></el-table-column>
        <el-table-column label="操作" width="220" fixed="right"><template #default="{ row }"><el-button link type="primary" @click="openEdit(row)">编辑</el-button><el-button link @click="resetPassword(row)">重置密码</el-button><el-button link :type="row.is_active ? 'danger' : 'success'" @click="toggleStatus(row)">{{ row.is_active ? '停用' : '启用' }}</el-button></template></el-table-column>
        <template #empty><div class="empty-table">暂无符合条件的用户</div></template>
      </el-table>
      <div class="pagination-row"><el-pagination v-model:current-page="query.page" :page-size="query.page_size" :total="total" layout="prev, pager, next" @current-change="load" /></div>
    </section>

    <el-dialog v-model="dialogVisible" :title="editingId ? '编辑用户' : '新增用户'" width="min(500px, 92vw)" destroy-on-close>
      <el-form label-position="top">
        <el-form-item v-if="!editingId" label="登录账号" required><el-input v-model.trim="form.username" maxlength="30" placeholder="字母、数字或下划线" /></el-form-item>
        <el-form-item v-if="!editingId" label="初始密码" required><el-input v-model="form.password" type="password" show-password placeholder="至少 6 位" /></el-form-item>
        <el-form-item label="真实姓名" required><el-input v-model.trim="form.real_name" maxlength="20" /></el-form-item>
        <div class="form-grid"><el-form-item label="角色" required><el-select v-model="form.role"><el-option label="学生" value="student" /><el-option label="教师" value="teacher" /></el-select></el-form-item><el-form-item label="班级" required><el-input v-model.trim="form.class_name" placeholder="如：计算机2201班" /></el-form-item></div>
      </el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" :loading="saving" @click="save">保存</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'
import type { MiniProgramRole, User, UserQuery } from '@/types'
import { ROLE_LABEL, formatDateTime } from '@/utils/checkin'
import { errorMessage } from '@/utils/error'

const loading = ref(false), saving = ref(false), dialogVisible = ref(false)
const items = ref<User[]>([]), total = ref(0), editingId = ref<number | null>(null)
const query = reactive<UserQuery>({ page: 1, page_size: 20, keyword: '', role: '', is_active: '' })
const form = reactive({ username: '', password: '', real_name: '', role: 'student' as MiniProgramRole, class_name: '' })
const roleLabel = (row: User) => ROLE_LABEL[row.role]

async function load() {
  loading.value = true
  try { const data = await adminApi.users(query); items.value = data.items; total.value = data.total }
  catch (error) { ElMessage.error(errorMessage(error)) }
  finally { loading.value = false }
}
function search() { query.page = 1; void load() }
function openCreate() { editingId.value = null; Object.assign(form, { username: '', password: '', real_name: '', role: 'student', class_name: '' }); dialogVisible.value = true }
function openEdit(row: User) { editingId.value = row.id; Object.assign(form, { username: row.username, password: '', real_name: row.real_name, role: row.role, class_name: row.class_name || '' }); dialogVisible.value = true }
async function save() {
  if (!form.real_name || !form.class_name || (!editingId.value && (!form.username || form.password.length < 6))) return ElMessage.warning('请完整填写信息，密码至少 6 位')
  saving.value = true
  try {
    const payload = { real_name: form.real_name, role: form.role, class_name: form.class_name }
    if (editingId.value) await adminApi.updateUser(editingId.value, payload)
    else await adminApi.createUser({ ...payload, username: form.username, password: form.password })
    ElMessage.success('保存成功'); dialogVisible.value = false; await load()
  } catch (error) { ElMessage.error(errorMessage(error)) }
  finally { saving.value = false }
}
async function toggleStatus(row: User) {
  try { await ElMessageBox.confirm(`确定${row.is_active ? '停用' : '启用'}“${row.real_name}”吗？`, '账号状态'); await adminApi.setUserStatus(row.id, !row.is_active); ElMessage.success('状态已更新'); await load() }
  catch (error) { if (error !== 'cancel') ElMessage.error(errorMessage(error)) }
}
async function resetPassword(row: User) {
  try { const { value } = await ElMessageBox.prompt(`为“${row.real_name}”设置新密码`, '重置密码', { inputType: 'password', inputPattern: /^.{6,}$/, inputErrorMessage: '密码至少 6 位' }); await adminApi.resetPassword(row.id, value); ElMessage.success('密码已重置') }
  catch (error) { if (error !== 'cancel') ElMessage.error(errorMessage(error)) }
}
onMounted(load)
</script>
