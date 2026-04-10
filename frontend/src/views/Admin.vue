<template>
  <div class="admin-page">
    <!-- 功能标签 -->
    <a-tabs v-model:active-key="activeTab" type="rounded">
      <!-- 软件管理 -->
      <a-tab-pane key="software" title="软件管理">
        <div class="tab-toolbar">
          <div></div>
          <a-button type="primary" size="small" @click="showSoftwareModal()">
            <template #icon><Plus theme="outline" size="14" /></template>
            添加软件
          </a-button>
        </div>

        <div class="lark-card" style="padding: 0; overflow: hidden;">
          <table class="lark-table">
            <thead>
              <tr>
                <th>软件</th>
                <th>描述</th>
                <th>单次时长</th>
                <th>状态</th>
                <th style="width: 140px;">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in softwareList" :key="item.id">
                <td>
                  <div class="software-cell">
                    <span class="software-cell__icon">{{ item.icon }}</span>
                    <span class="software-cell__name">{{ item.name }}</span>
                  </div>
                </td>
                <td class="cell-muted cell-ellipsis">{{ item.description }}</td>
                <td>{{ item.max_use_minutes }}分钟</td>
                <td>
                  <span :class="['lark-badge', item.status === 1 ? 'lark-badge--success' : 'lark-badge--default']">
                    {{ item.status === 1 ? '启用' : '禁用' }}
                  </span>
                </td>
                <td>
                  <a-button type="text" size="mini" @click="showSoftwareModal(item)">编辑</a-button>
                  <a-popconfirm content="确定删除?" @ok="deleteSoftware(item.id)">
                    <a-button type="text" size="mini" status="danger">删除</a-button>
                  </a-popconfirm>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </a-tab-pane>

      <!-- 账号管理 -->
      <a-tab-pane key="accounts" title="账号管理">
        <div class="tab-toolbar">
          <a-select v-model="accountFilter" placeholder="筛选软件" style="width: 200px" allow-clear size="small">
            <a-option v-for="sw in softwareList" :key="sw.id" :value="sw.id">
              {{ sw.name }}
            </a-option>
          </a-select>
          <a-button type="primary" size="small" @click="showAccountModal()">
            <template #icon><Plus theme="outline" size="14" /></template>
            添加账号
          </a-button>
        </div>

        <div class="lark-card" style="padding: 0; overflow: hidden;">
          <table class="lark-table">
            <thead>
              <tr>
                <th>手机号</th>
                <th>别名</th>
                <th>状态</th>
                <th style="width: 180px;">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in filteredAccounts" :key="item.id">
                <td>
                  <div class="phone-cell">
                    <Phone theme="outline" size="14" fill="#646A73" />
                    <span>{{ item.phone }}</span>
                  </div>
                </td>
                <td>{{ item.nickname }}</td>
                <td>
                  <span :class="['lark-badge', getAccountBadge(item.status)]">
                    {{ item.status_text }}
                  </span>
                </td>
                <td>
                  <a-button
                    v-if="item.status === 1"
                    type="text"
                    size="mini"
                    status="warning"
                    @click="forceReleaseAccount(item.id)"
                  >
                    强制释放
                  </a-button>
                  <a-button type="text" size="mini" @click="showAccountModal(item)">编辑</a-button>
                  <a-popconfirm content="确定删除?" @ok="deleteAccount(item.id)">
                    <a-button type="text" size="mini" status="danger">删除</a-button>
                  </a-popconfirm>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </a-tab-pane>

      <!-- 用户管理 -->
      <a-tab-pane key="users" title="用户管理">
        <div class="tab-toolbar">
          <div></div>
          <a-button type="primary" size="small" @click="showUserModal()">
            <template #icon><Plus theme="outline" size="14" /></template>
            添加用户
          </a-button>
        </div>

        <div class="lark-card" style="padding: 0; overflow: hidden;">
          <table class="lark-table">
            <thead>
              <tr>
                <th>用户</th>
                <th>部门</th>
                <th>手机号</th>
                <th>角色</th>
                <th style="width: 140px;">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in userList" :key="item.id">
                <td>
                  <div class="user-cell">
                    <a-avatar :size="28" :style="{ backgroundColor: '#3370FF', fontSize: '12px' }">
                      {{ item.name?.charAt(0) }}
                    </a-avatar>
                    <span>{{ item.name }}</span>
                  </div>
                </td>
                <td class="cell-muted">{{ item.department }}</td>
                <td class="cell-muted">{{ item.phone }}</td>
                <td>
                  <span :class="['lark-badge', item.role === 1 ? 'lark-badge--primary' : 'lark-badge--default']">
                    {{ item.role === 1 ? '管理员' : '普通用户' }}
                  </span>
                </td>
                <td>
                  <a-button type="text" size="mini" @click="showUserModal(item)">编辑</a-button>
                  <a-popconfirm content="确定删除?" @ok="deleteUser(item.id)">
                    <a-button type="text" size="mini" status="danger">删除</a-button>
                  </a-popconfirm>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </a-tab-pane>
    </a-tabs>

    <!-- 软件编辑弹窗 -->
    <a-modal
      v-model:visible="softwareModalVisible"
      :title="editingSoftware?.id ? '编辑软件' : '添加软件'"
      @ok="saveSoftware"
    >
      <a-form :model="softwareForm" layout="vertical">
        <a-form-item label="软件名称" required>
          <a-input v-model="softwareForm.name" placeholder="请输入软件名称" />
        </a-form-item>
        <a-form-item label="软件描述">
          <a-textarea v-model="softwareForm.description" placeholder="请输入软件描述" />
        </a-form-item>
        <a-form-item label="图标">
          <a-input v-model="softwareForm.icon" placeholder="如：🎨" />
        </a-form-item>
        <a-form-item label="单次最大使用时长(分钟)">
          <a-input-number v-model="softwareForm.max_use_minutes" :min="5" :max="120" />
        </a-form-item>
        <a-form-item label="状态">
          <a-switch v-model="softwareForm.status" :checked-value="1" :unchecked-value="0" />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 账号编辑弹窗 -->
    <a-modal
      v-model:visible="accountModalVisible"
      :title="editingAccount?.id ? '编辑账号' : '添加账号'"
      @ok="saveAccount"
    >
      <a-form :model="accountForm" layout="vertical">
        <a-form-item label="所属软件" required>
          <a-select v-model="accountForm.software_id" placeholder="请选择软件">
            <a-option v-for="sw in softwareList" :key="sw.id" :value="sw.id">
              {{ sw.name }}
            </a-option>
          </a-select>
        </a-form-item>
        <a-form-item label="手机号" required>
          <a-input v-model="accountForm.phone" placeholder="请输入手机号" />
        </a-form-item>
        <a-form-item label="账号别名">
          <a-input v-model="accountForm.nickname" placeholder="请输入别名" />
        </a-form-item>
        <a-form-item label="优先级">
          <a-input-number v-model="accountForm.priority" :min="0" :max="10" />
        </a-form-item>
      </a-form>
    </a-modal>

    <!-- 用户编辑弹窗 -->
    <a-modal
      v-model:visible="userModalVisible"
      :title="editingUser?.id ? '编辑用户' : '添加用户'"
      @ok="saveUser"
    >
      <a-form :model="userForm" layout="vertical">
        <a-form-item label="姓名" required>
          <a-input v-model="userForm.name" placeholder="请输入姓名" />
        </a-form-item>
        <a-form-item label="部门">
          <a-input v-model="userForm.department" placeholder="请输入部门" />
        </a-form-item>
        <a-form-item label="手机号">
          <a-input v-model="userForm.phone" placeholder="请输入手机号" />
        </a-form-item>
        <a-form-item label="角色">
          <a-radio-group v-model="userForm.role">
            <a-radio :value="0">普通用户</a-radio>
            <a-radio :value="1">管理员</a-radio>
          </a-radio-group>
        </a-form-item>
      </a-form>
    </a-modal>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Message } from '@arco-design/web-vue'
import { Plus, Phone } from '@icon-park/vue-next'
import api from '@/api'

const activeTab = ref('software')
const softwareList = ref([])
const accountList = ref([])
const userList = ref([])
const accountFilter = ref(null)

// 弹窗状态
const softwareModalVisible = ref(false)
const accountModalVisible = ref(false)
const userModalVisible = ref(false)

const editingSoftware = ref(null)
const editingAccount = ref(null)
const editingUser = ref(null)

// 表单数据
const softwareForm = ref({
  name: '',
  description: '',
  icon: '',
  max_use_minutes: 30,
  status: 1
})

const accountForm = ref({
  software_id: null,
  phone: '',
  nickname: '',
  priority: 0
})

const userForm = ref({
  name: '',
  department: '',
  phone: '',
  role: 0
})

const filteredAccounts = computed(() => {
  if (!accountFilter.value) return accountList.value
  return accountList.value.filter(a => a.software_id === accountFilter.value)
})

const getAccountBadge = (status) => {
  const map = ['lark-badge--success', 'lark-badge--warning', 'lark-badge--default']
  return map[status] || 'lark-badge--default'
}

// 获取数据
const fetchSoftware = async () => {
  try {
    const res = await api.getSoftwareListAdmin()
    if (res.code === 0) {
      softwareList.value = res.data
    }
  } catch (error) {
    console.error('Failed to fetch software:', error)
  }
}

const fetchAccounts = async () => {
  try {
    const res = await api.getAccounts()
    if (res.code === 0) {
      accountList.value = res.data
    }
  } catch (error) {
    console.error('Failed to fetch accounts:', error)
  }
}

const fetchUsers = async () => {
  try {
    const res = await api.getUsers()
    if (res.code === 0) {
      userList.value = res.data
    }
  } catch (error) {
    console.error('Failed to fetch users:', error)
  }
}

// 软件操作
const showSoftwareModal = (item = null) => {
  editingSoftware.value = item
  if (item) {
    softwareForm.value = { ...item }
  } else {
    softwareForm.value = {
      name: '',
      description: '',
      icon: '',
      max_use_minutes: 30,
      status: 1
    }
  }
  softwareModalVisible.value = true
}

const saveSoftware = async () => {
  try {
    let res
    if (editingSoftware.value?.id) {
      res = await api.updateSoftware(editingSoftware.value.id, softwareForm.value)
    } else {
      res = await api.createSoftware(softwareForm.value)
    }

    if (res.code === 0) {
      Message.success('保存成功')
      softwareModalVisible.value = false
      fetchSoftware()
    } else {
      Message.error(res.message)
    }
  } catch (error) {
    Message.error('保存失败')
  }
}

const deleteSoftware = async (id) => {
  try {
    const res = await api.deleteSoftware(id)
    if (res.code === 0) {
      Message.success('删除成功')
      fetchSoftware()
    }
  } catch (error) {
    Message.error('删除失败')
  }
}

// 账号操作
const showAccountModal = (item = null) => {
  editingAccount.value = item
  if (item) {
    accountForm.value = { ...item }
  } else {
    accountForm.value = {
      software_id: null,
      phone: '',
      nickname: '',
      priority: 0
    }
  }
  accountModalVisible.value = true
}

const saveAccount = async () => {
  try {
    let res
    if (editingAccount.value?.id) {
      res = await api.updateAccount(editingAccount.value.id, accountForm.value)
    } else {
      res = await api.createAccount(accountForm.value)
    }

    if (res.code === 0) {
      Message.success('保存成功')
      accountModalVisible.value = false
      fetchAccounts()
    } else {
      Message.error(res.message)
    }
  } catch (error) {
    Message.error('保存失败')
  }
}

const deleteAccount = async (id) => {
  try {
    const res = await api.deleteAccount(id)
    if (res.code === 0) {
      Message.success('删除成功')
      fetchAccounts()
    }
  } catch (error) {
    Message.error('删除失败')
  }
}

const forceReleaseAccount = async (id) => {
  try {
    const res = await api.forceReleaseAccount(id)
    if (res.code === 0) {
      Message.success('已强制释放')
      fetchAccounts()
    }
  } catch (error) {
    Message.error('操作失败')
  }
}

// 用户操作
const showUserModal = (item = null) => {
  editingUser.value = item
  if (item) {
    userForm.value = { ...item }
  } else {
    userForm.value = {
      name: '',
      department: '',
      phone: '',
      role: 0
    }
  }
  userModalVisible.value = true
}

const saveUser = async () => {
  try {
    let res
    if (editingUser.value?.id) {
      res = await api.updateUser(editingUser.value.id, userForm.value)
    } else {
      res = await api.createUser(userForm.value)
    }

    if (res.code === 0) {
      Message.success('保存成功')
      userModalVisible.value = false
      fetchUsers()
    } else {
      Message.error(res.message)
    }
  } catch (error) {
    Message.error('保存失败')
  }
}

const deleteUser = async (id) => {
  try {
    const res = await api.deleteUser(id)
    if (res.code === 0) {
      Message.success('删除成功')
      fetchUsers()
    }
  } catch (error) {
    Message.error('删除失败')
  }
}

onMounted(() => {
  fetchSoftware()
  fetchAccounts()
  fetchUsers()
})
</script>

<style scoped>
.admin-page {
  padding-bottom: 24px;
}

.tab-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

/* 飞书风格表格 */
.lark-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.lark-table th {
  background: #F5F6F7;
  color: #8F959E;
  font-weight: 500;
  padding: 10px 16px;
  text-align: left;
  border-bottom: 1px solid #DEE0E3;
  font-size: 12px;
  white-space: nowrap;
}

.lark-table td {
  padding: 12px 16px;
  border-bottom: 1px solid #F0F1F2;
  color: #1F2329;
}

.lark-table tr:last-child td {
  border-bottom: none;
}

.lark-table tr:hover td {
  background: #F5F6F7;
}

.software-cell {
  display: flex;
  align-items: center;
  gap: 10px;
}

.software-cell__icon {
  font-size: 20px;
}

.software-cell__name {
  font-weight: 500;
}

.phone-cell {
  display: flex;
  align-items: center;
  gap: 6px;
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.cell-muted {
  color: #8F959E;
}

.cell-ellipsis {
  max-width: 200px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
</style>
