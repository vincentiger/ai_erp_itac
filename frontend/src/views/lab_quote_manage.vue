<template>
  <div class="min-h-screen bg-slate-50 overflow-hidden">
    <div
      v-if="loading"
      class="fixed inset-0 z-[9999] flex items-start justify-center pt-24 bg-black/10"
    >
      <div class="rounded-2xl bg-white border border-slate-200 shadow-xl px-5 py-3 text-sm font-semibold text-slate-700">
        載入中…
      </div>
    </div>

    <main class="mx-auto w-[92vw] max-w-[1400px] pt-4 pb-6">
      <section class="bg-white border border-slate-200 overflow-hidden">
        <div class="px-4 py-3 flex items-center justify-between border-b border-slate-200 gap-3 flex-wrap">
          <div class="font-semibold text-slate-900 hidden sm:block">
            委託單報價維護
          </div>
          <div class="flex items-center gap-2 flex-wrap justify-end">
            <button
              v-if="isManager"
              class="tool-btn"
              type="button"
              :disabled="priceLoading"
              @click="togglePriceSettings"
            >
              {{ showPriceSettings ? '關閉價格設定' : '檢查項目價格設定' }}
            </button>
            <input v-db-limit
              v-model="searchLabNo"
              class="input-field"
              placeholder="委託編號"
              @keydown.enter="goFirstPageAndReload"
            />
            <input v-db-limit
              v-model="searchCustomer"
              class="input-field"
              placeholder="客戶名稱"
              @keydown.enter="goFirstPageAndReload"
            />
            <input v-db-limit
              v-model="searchPartNo"
              class="input-field"
              placeholder="Part No."
              @keydown.enter="goFirstPageAndReload"
            />
            <input v-db-limit
              v-model="searchDrawingNo"
              class="input-field"
              placeholder="圖號"
              @keydown.enter="goFirstPageAndReload"
            />
            <input v-db-limit
              v-model="searchSampleSpec"
              class="input-field"
              placeholder="尺寸 / 規格"
              @keydown.enter="goFirstPageAndReload"
            />
            <input v-db-limit
              v-model="searchDate"
              type="date"
              class="input-field"
              @keydown.enter="goFirstPageAndReload"
            />
            <button
              class="tool-btn"
              type="button"
              :disabled="loading"
              @click="goFirstPageAndReload"
            >
              搜尋
            </button>
          </div>
        </div>

        <section v-if="showPriceSettings && isManager" class="px-4 py-4 border-b border-slate-200 bg-slate-50">
          <div class="flex items-center justify-between gap-3 mb-3">
            <div class="font-semibold text-slate-900">檢查項目預設單價</div>
            <select v-model="priceCurrency" class="input-field" @change="loadPriceSettings">
              <option v-for="item in currencyOptions" :key="item" :value="item">{{ item }}</option>
            </select>
          </div>
          <div class="text-xs text-slate-500 mb-3">每個項目固定計價一次，不依樣品數量倍增；委託單內仍可修改帶出的單價與總價。</div>
          <div class="table-scroll price-scroll">
            <table class="grid-table w-full text-sm">
              <thead class="sticky top-0 z-10 bg-slate-100 text-slate-600">
                <tr><th class="th">分類</th><th class="th">檢查項目</th><th class="th">預設單價</th><th class="th">操作</th></tr>
              </thead>
              <tbody>
                <tr v-for="row in priceRows" :key="row.item_id" class="tr">
                  <td class="td">{{ row.category_label }}</td>
                  <td class="td">{{ row.item_name }}</td>
                  <td class="td"><input v-model.number="row.unit_price" type="number" min="0" step="0.01" class="price-input" /></td>
                  <td class="td"><button class="tool-btn" type="button" :disabled="row.saving" @click="savePrice(row)">{{ row.saving ? '儲存中…' : '儲存' }}</button></td>
                </tr>
                <tr v-if="!priceLoading && priceRows.length === 0"><td class="px-3 py-6 text-center text-slate-500" colspan="4">沒有可設定的檢查項目</td></tr>
              </tbody>
            </table>
          </div>
        </section>

        <div class="table-scroll">
          <table class="grid-table w-full text-sm">
            <thead class="sticky top-0 z-10 bg-slate-50 text-slate-600">
              <tr>
                <th class="th">委託編號</th>
                <th class="th">填表日期</th>
                <th class="th">客戶名稱</th>
                <th class="th">品名</th>
                <th class="th">規格</th>
                <th class="th">幣別</th>
                <th class="th">金額</th>
                <th class="th">建立時間</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="r in rows" :key="r.form_id" class="tr hover:bg-slate-100">
                <td class="td">
                  <a
                    href="javascript:void(0)"
                    class="refno-link"
                    @click="openForm(r)"
                  >
                    {{ r.lab_no }}
                  </a>
                </td>
                <td class="td">{{ r.filled_date }}</td>
                <td class="td">{{ r.customer_name }}</td>
                <td class="td">{{ r.sample_desc }}</td>
                <td class="td">{{ r.sample_spec }}</td>
                <td class="td">{{ quoteCurrency(r) }}</td>
                <td class="td">{{ quoteAmount(r) }}</td>
                <td class="td">{{ r.created_at }}</td>
              </tr>
              <tr v-if="!loading && rows.length === 0">
                <td class="px-3 py-8 text-center text-slate-500" colspan="8">
                  無資料
                </td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="px-4 py-3 flex items-center justify-between border-t border-slate-200">
          <div class="text-xs text-slate-500">
            第 {{ page }} 頁 / 每頁 {{ pageSize }} 筆
          </div>
          <div class="flex items-center gap-2">
            <button
              class="h-9 px-3 bg-white disabled:opacity-40"
              :disabled="page <= 1 || loading"
              @click="goPrev"
              type="button"
            >
              上一頁
            </button>
            <button
              class="h-9 px-3 bg-white disabled:opacity-40"
              :disabled="!hasNext || loading"
              @click="goNext"
              type="button"
            >
              下一頁
            </button>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { apiFetch } from '@/utils/apiFetch'
import { ElMessage } from 'element-plus'

const router = useRouter()

const rows = ref([])
const total = ref(0)
const loading = ref(false)
const page = ref(1)
const pageSize = ref(20)
const searchLabNo = ref('')
const searchCustomer = ref('')
const searchPartNo = ref('')
const searchDrawingNo = ref('')
const searchSampleSpec = ref('')
const searchDate = ref('')
const showPriceSettings = ref(false)
const priceLoading = ref(false)
const priceCurrency = ref('TWD')
const priceRows = ref([])
const currencyOptions = ['TWD', 'USD', 'CNY', 'EUR', 'JPY']
const currentUser = computed(() => {
  try { return JSON.parse(localStorage.getItem('user') || sessionStorage.getItem('user') || '{}') } catch { return {} }
})
const isManager = computed(() => {
  const user = currentUser.value || {}
  const text = [user?.role, user?.title, user?.authority_name, user?.authorityName, user?.dep].map(v => String(v || '')).join(' ')
  return Number(user?.authority) === 12 || text.includes('主管') || Number(user?.dep_manager) === 1
})

const hasNext = computed(() => {
  if (total.value > 0) return page.value * pageSize.value < total.value
  return rows.value.length === pageSize.value
})

function quoteCurrency(row) {
  return String(row?.values?.quote_currency || '').trim()
}

function quoteAmount(row) {
  const raw = row?.values?.quote_amount
  if (raw === null || raw === undefined || raw === '') return ''
  const num = Number(raw)
  if (!Number.isFinite(num)) return String(raw)
  return num.toLocaleString('zh-TW', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
}

async function loadPriceSettings() {
  if (!isManager.value) return
  priceLoading.value = true
  try {
    const [configResp, priceResp] = await Promise.all([
      apiFetch('/ai/api/lab/test-config'),
      apiFetch(`/ai/api/lab/quote/prices?currency=${encodeURIComponent(priceCurrency.value)}`),
    ])
    const config = await configResp.json()
    const prices = await priceResp.json()
    if (!configResp.ok || config?.ok === false) throw new Error(config?.msg || '檢查項目載入失敗')
    if (!priceResp.ok || prices?.ok === false) throw new Error(prices?.msg || '價格載入失敗')
    const priceMap = new Map((prices.rows || []).map(row => [String(row.item_id), Number(row.unit_price || 0)]))
    priceRows.value = (config.categories || []).flatMap(category => (category.items || []).map(item => ({
      item_id: item.item_id,
      item_name: item.name,
      category_label: category.label,
      unit_price: priceMap.has(String(item.item_id)) ? priceMap.get(String(item.item_id)) : null,
      saving: false,
    })))
  } catch (e) {
    console.error('[lab_quote_manage] price settings error:', e)
    priceRows.value = []
  } finally {
    priceLoading.value = false
  }
}

async function savePrice(row) {
  if (!isManager.value) return
  if (row.unit_price === null || row.unit_price === undefined || row.unit_price === '' || Number(row.unit_price) < 0) {
    ElMessage.warning('請輸入有效單價')
    return
  }
  row.saving = true
  try {
    const resp = await apiFetch('/ai/api/lab/quote/prices', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ item_id: row.item_id, item_name: row.item_name, currency: priceCurrency.value, unit_price: Number(row.unit_price || 0), active: true }),
    })
    const json = await resp.json().catch(() => ({}))
    if (!resp.ok || json?.ok === false) throw new Error(json?.msg || '價格儲存失敗')
  } catch (e) {
    console.error('[lab_quote_manage] price save error:', e)
  } finally {
    row.saving = false
  }
}

async function togglePriceSettings() {
  showPriceSettings.value = !showPriceSettings.value
  if (showPriceSettings.value) await loadPriceSettings()
}

async function reload() {
  loading.value = true
  try {
    const qs = new URLSearchParams({
      limit: '200',
      include_unreleased: '1',
    })
    if (searchLabNo.value) qs.set('lab_no', searchLabNo.value)
    if (searchCustomer.value) qs.set('customer', searchCustomer.value)
    if (searchPartNo.value) qs.set('part_no', searchPartNo.value)
    if (searchDrawingNo.value) qs.set('drawing_no', searchDrawingNo.value)
    if (searchSampleSpec.value) qs.set('sample_spec', searchSampleSpec.value)
    if (searchDate.value) qs.set('filled_date', searchDate.value)

    const resp = await apiFetch(`/ai/api/lab/instances/search?${qs.toString()}`, {
      method: 'GET',
    })
    const ct = resp.headers.get('content-type') || ''
    if (!ct.includes('application/json')) {
      const text = await resp.text()
      throw new Error(`API did not return JSON: ${text.slice(0, 120)}`)
    }

    const payload = await resp.json()
    if (!resp.ok || payload?.ok === false) {
      throw new Error(payload?.msg || `HTTP ${resp.status}`)
    }

    const list = Array.isArray(payload.rows) ? payload.rows : []
    const start = (page.value - 1) * pageSize.value
    rows.value = list.slice(start, start + pageSize.value)
    total.value = Number(payload.count || list.length || 0)
  } catch (e) {
    console.error('[lab_quote_manage] reload error:', e)
    rows.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

function goFirstPageAndReload() {
  page.value = 1
  reload()
}

function goPrev() {
  if (page.value <= 1 || loading.value) return
  page.value -= 1
  reload()
}

function goNext() {
  if (!hasNext.value || loading.value) return
  page.value += 1
  reload()
}

function openForm(row) {
  const formId = String(row?.form_id || '').trim()
  if (!formId) return
  router.push({
    name: 'lab',
    query: { form_id: formId, from: 'lab_quote_manage' },
  })
}

onMounted(() => {
  reload()
})
</script>

<style scoped>
.table-scroll{
  height: calc(100vh - 220px);
  overflow: auto;
}

.price-scroll{ max-height: 360px; height: auto; }
.price-input{ width: 150px; height: 36px; padding: 0 10px; border: 1px solid rgba(15,23,42,.14); border-radius: 8px; }

.grid-table{
  border-collapse: separate;
  border-spacing: 0;
  table-layout: fixed;
}

.th, .td{
  padding: 12px;
  border-right: 1px solid #e2e8f0;
  border-bottom: 1px solid #e2e8f0;
  vertical-align: middle;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.grid-table tr > *:last-child{
  border-right: none;
}

.input-field{
  width: min(220px, 36vw);
  height: 40px;
  padding: 0 12px;
  font-size: 12pt;
  border-radius: 12px;
  border: 1px solid rgba(15, 23, 42, 0.14);
  background: #fff;
  outline: none;
}

.input-field:focus{
  border-color: #5F1CB9;
  box-shadow: 0 0 0 3px rgba(95, 28, 185, 0.12);
}

.tool-btn{
  height: 40px;
  padding: 0 14px;
  border-radius: 10px;
  background: transparent;
  color: #0f172a;
  border: 1px solid rgba(15, 23, 42, 0.12);
  font-size: 12px;
  font-weight: 600;
}

.tool-btn:hover:not(:disabled){
  background: #91C51B;
  border-color: #91C51B;
  color: #fff;
}

.refno-link{
  color: #000 !important;
  font-weight: 700 !important;
  text-decoration: none;
}

.refno-link:hover{
  text-decoration: underline;
  text-decoration-color: #91C51B;
  text-underline-offset: 3px;
}
</style>
