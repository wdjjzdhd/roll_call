<template>
  <div class="page-stack">
    <div class="page-toolbar filter-wrap">
      <el-input v-model="query.keyword" clearable placeholder="搜索学生或打卡内容" class="search-input" />
      <el-input v-model="query.class_name" clearable placeholder="班级" class="small-filter" />
      <el-date-picker v-model="query.date" type="date" value-format="YYYY-MM-DD" placeholder="选择日期" clearable />
      <el-select v-model="query.checkin_type" clearable placeholder="全部类型"><el-option v-for="(meta, key) in CHECKIN_META" :key="key" :label="meta.short" :value="key" /></el-select>
      <el-select v-model="query.status" clearable placeholder="全部状态"><el-option v-for="(meta, key) in STATUS_META" :key="key" :label="meta.label" :value="key" /></el-select>
      <el-button type="primary" @click="search">查询</el-button>
    </div>
    <section class="content-card table-card">
      <div class="section-head"><div><span class="eyebrow">CHECK-IN RECORDS</span><h3>全量打卡记录</h3></div><span class="record-count">共 {{ total }} 条</span></div>
      <el-table v-loading="loading" :data="items" stripe>
        <el-table-column label="学生" min-width="150"><template #default="{ row }"><div class="person-cell compact"><span>{{ row.real_name.slice(0, 1) }}</span><div><strong>{{ row.real_name }}</strong><small>{{ row.class_name }}</small></div></div></template></el-table-column>
        <el-table-column label="类型" width="90"><template #default="{ row }"><span class="type-badge">{{ typeMeta(row).short }}</span></template></el-table-column>
        <el-table-column prop="task_title" label="教师任务" min-width="190" show-overflow-tooltip />
        <el-table-column prop="content" label="实践内容" min-width="300" show-overflow-tooltip />
        <el-table-column label="状态" width="110"><template #default="{ row }"><el-tag :type="statusMeta(row).type" effect="light">{{ statusMeta(row).label }}</el-tag></template></el-table-column>
        <el-table-column label="审核教师" width="120"><template #default="{ row }">{{ row.reviewer_name || '—' }}</template></el-table-column>
        <el-table-column label="提交时间" width="150"><template #default="{ row }">{{ formatDateTime(row.created_at) }}</template></el-table-column>
        <template #empty><div class="empty-table">暂无打卡记录</div></template>
      </el-table>
      <div class="pagination-row"><el-pagination v-model:current-page="query.page" :page-size="query.page_size" :total="total" layout="prev, pager, next" @current-change="load" /></div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '@/api/admin'
import type { AdminCheckin, AdminCheckinQuery } from '@/types'
import { CHECKIN_META, STATUS_META, formatDateTime } from '@/utils/checkin'
import { errorMessage } from '@/utils/error'

const loading = ref(false), total = ref(0), items = ref<AdminCheckin[]>([])
const query = reactive<AdminCheckinQuery>({ page: 1, page_size: 20, keyword: '', class_name: '', date: '', checkin_type: '', status: '' })
const typeMeta = (row: AdminCheckin) => CHECKIN_META[row.checkin_type]
const statusMeta = (row: AdminCheckin) => STATUS_META[row.status]
async function load() { loading.value = true; try { const data = await adminApi.checkins(query); items.value = data.items; total.value = data.total } catch (e) { ElMessage.error(errorMessage(e)) } finally { loading.value = false } }
function search() { query.page = 1; void load() }
onMounted(load)
</script>
