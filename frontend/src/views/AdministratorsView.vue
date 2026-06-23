<template>
  <div class="page-stack">
    <div class="permission-note"><span>盾</span><div><strong>超级管理员专属</strong><p>普通管理员可管理业务数据，但只有你能创建新的平台管理员。</p></div></div>
    <div class="page-toolbar"><el-input v-model="keyword" clearable placeholder="搜索管理员账号或姓名" class="search-input" @keyup.enter="load"><template #prefix>⌕</template></el-input><el-button type="primary" @click="dialogVisible = true">＋ 创建管理员</el-button></div>
    <section class="content-card table-card">
      <div class="section-head"><div><span class="eyebrow">ADMINISTRATORS</span><h3>平台管理员</h3></div><span class="record-count">共 {{ total }} 人</span></div>
      <el-table v-loading="loading" :data="items" stripe>
        <el-table-column label="管理员" min-width="220"><template #default="{ row }"><div class="person-cell admin-person"><span>{{ row.real_name.slice(0, 1) }}</span><div><strong>{{ row.real_name }}</strong><small>@{{ row.username }}</small></div></div></template></el-table-column>
        <el-table-column label="权限" min-width="160"><template #default><el-tag type="danger" effect="plain">平台管理员</el-tag></template></el-table-column>
        <el-table-column label="状态" width="120"><template #default="{ row }"><span class="status-dot" :class="{ off: !row.is_active }">{{ row.is_active ? '已启用' : '已停用' }}</span></template></el-table-column>
        <el-table-column label="创建时间" width="170"><template #default="{ row }">{{ formatDateTime(row.created_at) }}</template></el-table-column>
        <el-table-column label="操作" width="160"><template #default="{ row }"><el-button link @click="resetPassword(row)">重置密码</el-button><el-button link :type="row.is_active ? 'danger' : 'success'" @click="toggleStatus(row)">{{ row.is_active ? '停用' : '启用' }}</el-button></template></el-table-column>
      </el-table>
    </section>
    <el-dialog v-model="dialogVisible" title="创建平台管理员" width="min(460px, 92vw)">
      <el-form label-position="top"><el-form-item label="登录账号" required><el-input v-model.trim="form.username" /></el-form-item><el-form-item label="真实姓名" required><el-input v-model.trim="form.real_name" /></el-form-item><el-form-item label="初始密码" required><el-input v-model="form.password" type="password" show-password placeholder="至少 6 位" /></el-form-item></el-form>
      <template #footer><el-button @click="dialogVisible = false">取消</el-button><el-button type="primary" :loading="saving" @click="create">确认创建</el-button></template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/admin'
import type { User } from '@/types'
import { formatDateTime } from '@/utils/checkin'
import { errorMessage } from '@/utils/error'

const keyword = ref(''), loading = ref(false), saving = ref(false), dialogVisible = ref(false), total = ref(0)
const items = ref<User[]>([])
const form = reactive({ username: '', real_name: '', password: '' })
async function load() { loading.value = true; try { const data = await adminApi.admins({ page: 1, page_size: 50, keyword: keyword.value }); items.value = data.items; total.value = data.total } catch (e) { ElMessage.error(errorMessage(e)) } finally { loading.value = false } }
async function create() { if (!form.username || !form.real_name || form.password.length < 6) return ElMessage.warning('请完整填写信息，密码至少 6 位'); saving.value = true; try { await adminApi.createAdmin(form); ElMessage.success('管理员已创建'); dialogVisible.value = false; Object.assign(form, { username: '', real_name: '', password: '' }); await load() } catch (e) { ElMessage.error(errorMessage(e)) } finally { saving.value = false } }
async function toggleStatus(row: User) { try { await ElMessageBox.confirm(`确定${row.is_active ? '停用' : '启用'}该管理员吗？`, '权限确认'); await adminApi.setUserStatus(row.id, !row.is_active); ElMessage.success('状态已更新'); await load() } catch (e) { if (e !== 'cancel') ElMessage.error(errorMessage(e)) } }
async function resetPassword(row: User) { try { const { value } = await ElMessageBox.prompt(`为“${row.real_name}”设置新密码`, '重置密码', { inputType: 'password', inputPattern: /^.{6,}$/, inputErrorMessage: '密码至少 6 位' }); await adminApi.resetPassword(row.id, value); ElMessage.success('密码已重置') } catch (e) { if (e !== 'cancel') ElMessage.error(errorMessage(e)) } }
onMounted(load)
</script>
