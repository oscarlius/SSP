<template>
  <div class="admin-page">
    <div class="page-title">⚙️ 管理后台</div>

    <!-- 功能标签 -->
    <a-tabs v-model:active-key="activeTab" type="rounded">
      <!-- 软件管理 -->
      <a-tab-pane key="software" title="软件管理">
        <div class="tab-header">
          <a-button type="primary" @click="showSoftwareModal()">
            <icon-plus theme="outline" size="16" />
            添加软件
          </a-button>
        </div>
        <div class="data-list">
          <div v-for="item in softwareList" :key="item.id" class="data-item card">
            <div class="item-main">
              <span class="item-icon">{{ item.icon }}</span>
              <div class="item-info">
                <div class="item-name">{{ item.name }}</div>
                <div class="item-desc">{{ item.description }}</div>
              </div>
            </div>
            <div class="item-actions">
              <a-tag :color="item.status === 1 ? 'green' : 'gray'">
                {{ item.status === 1 ? '启用' : '禁用' }}
              </a-tag>
              <a-button type="text" size="small" @click="showSoftwareModal(item)">编辑</a-button>
              <a-popconfirm content="确定删除?" @ok="deleteSoftware(item.id)">
                <a-button type="text" size="small" status="danger">删除</a-button>
              </a-popconfirm>
            </div>
          </div>
        </div>
      </a-tab-pane>

      <!-- 账号管理 -->
      <a-tab-pane key="accounts" title="账号管理">
        <div class="tab-header">
          <a-select v-model="accountFilter" placeholder="选择软件" style="width: 200px" allow-clear>
            <a-option v-for="sw in softwareList" :key="sw.id" :value="sw.id">
              {{ sw.name }}
            </a-option>
          </a-select>
          <a-button type="primary" @click="showAccountModal()">
            <icon-plus theme="outline" size="16" />
            添加账号
          </a-button>
        </div>
        <div class="data-list">
          <div v-for="item in filteredAccounts" :key="item.id" class="data-item card">
            <div class="item-main">
              <icon-phone theme="outline" size="20" />
              <div class="item-info">
                <div class="item-name">{{ item.phone }}</div>
                <div class="item-desc">{{ item.nickname }} | {{ item.status_text }}</div>
              </div>
            </div>
            <div class="item-actions">
              <a-tag :color="getAccountStatusColor(item.status)">
                {{ item.status_text }}
              </a-tag>
              <a-button
                v-if="item.status === 1"
                type="text"
                size="small"
                status="warning"
                @click="forceReleaseAccount(item.id)"
              >
                强制释放
              </a-button>
              <a-button type="text" size="small" @click="showAccountModal(item)">编辑</a-button>
              <a-popconfirm content="确定删除?" @ok="deleteAccount(item.id)">
                <a-button type="text" size="small" status="danger">删除</a-button>
              </a-popconfirm>
            </div>
          </div>
        </div>
      </a-tab-pane>

      <!-- 用户管理 -->
      <a-tab-pane key="users" title="用户管理">
        <div class="tab-header">
          <a-button type="primary" @click="showUserModal()">
            <icon-plus theme="outline" size="16" />
            添加用户
          </a-button>
        </div>
        <div class="data-list">
          <div v-for="item in userList" :key="item.id" class="data-item card">
            <div class="item-main">
              <a-avatar :style="{ backgroundColor: '#3370ff' }">
                {{ item.name?.charAt(0) }}
              </a-avatar>
              <div class="item-info">
                <div class="item-name">{{ item.name }}</div>
                <div class="item-desc">{{ item.department }} | {{ item.phone }}</div>
              </div>
            </div>
            <div class="item-actions">
              <a-tag :color="item.role === 1 ? 'blue' : 'gray'">
                {{ item.role === 1 ? '管理员' : '普通用户' }}
              </a-tag>
              <a-button type="text" size="small" @click="showUserModal(item)">编辑</a-button>
              <a-popconfirm content="确定删除?" @ok="deleteUser(item.id)">
                <a-button type="text" size="small" status="danger">删除</a-button>
              </a-popconfirm>
            </div>
          </div>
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
import { IconPlus, IconPhone } from '@icon-park/vue-next'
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

const getAccountStatusColor = (status) => {
  const colors = ['green', 'orange', 'gray']
  return colors[status] || 'gray'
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
  padding-bottom: 20px;
}

.tab-header {
  display: flex;
  justify-content: space-between;
  margin-bottom: 16px;
}

.data-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.data-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.item-main {
  display: flex;
  align-items: center;
  gap: 12px;
}

.item-icon {
  font-size: 24px;
}

.item-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.item-name {
  font-size: 14px;
  font-weight: 500;
}

.item-desc {
  font-size: 12px;
  color: #86909c;
}

.item-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
