<template>
  <div class="page-stack">
    <div class="page-intro"><div><span class="eyebrow">CHECK-IN POLICY</span><h2>打卡时段设置</h2><p>规则按北京时间执行。每种类型每天仅开放一个时段，关闭后小程序端将禁止提交。</p></div></div>
    <div v-loading="loading" class="rule-grid">
      <article v-for="rule in rules" :key="rule.checkin_type" class="content-card rule-card">
        <div class="rule-head"><span class="rule-icon">{{ CHECKIN_META[rule.checkin_type].icon }}</span><div><h3>{{ CHECKIN_META[rule.checkin_type].label }}</h3><p>{{ rule.enabled ? '当前已开放' : '当前已停用' }}</p></div><el-switch v-model="rule.enabled" inline-prompt active-text="开" inactive-text="关" /></div>
        <div class="time-range"><label>每日开放时间</label><div><el-time-select v-model="rule.start_time" start="00:00" step="00:10" end="23:50" placeholder="开始时间" /><span>至</span><el-time-select v-model="rule.end_time" start="00:10" step="00:10" end="23:59" placeholder="结束时间" /></div></div>
        <div class="rule-foot"><small>最后更新 {{ formatDateTime(rule.updated_at) }}</small><el-button type="primary" :loading="saving === rule.checkin_type" @click="save(rule)">保存设置</el-button></div>
      </article>
    </div>
    <div class="policy-tip"><strong>时段规则说明</strong><p>学生在开放时段外无法提交对应类型；已经提交的记录不会因规则修改而改变。MVP 暂不支持跨日或按班级设置。</p></div>
  </div>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { ElMessage } from 'element-plus'
import { adminApi } from '@/api/admin'
import type { CheckinRule, CheckinType } from '@/types'
import { CHECKIN_META, formatDateTime } from '@/utils/checkin'
import { errorMessage } from '@/utils/error'

const loading = ref(false), saving = ref<CheckinType | null>(null), rules = ref<CheckinRule[]>([])
async function load() { loading.value = true; try { rules.value = await adminApi.rules() } catch (e) { ElMessage.error(errorMessage(e)) } finally { loading.value = false } }
async function save(rule: CheckinRule) { if (!rule.start_time || !rule.end_time || rule.start_time >= rule.end_time) return ElMessage.warning('结束时间必须晚于开始时间'); saving.value = rule.checkin_type; try { const updated = await adminApi.updateRule(rule.checkin_type, rule); Object.assign(rule, updated); ElMessage.success(`${CHECKIN_META[rule.checkin_type].short}规则已保存`) } catch (e) { ElMessage.error(errorMessage(e)) } finally { saving.value = null } }
onMounted(load)
</script>
