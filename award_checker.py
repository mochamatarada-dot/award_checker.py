<!DOCTYPE html>
<html lang="th">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>ShopPrice Tracker - เช็คราคา Shopee & Lazada</title>
  <script src="https://cdn.tailwindcss.com"></script>
  <script src="https://cdn.jsdelivr.net/npm/tesseract.js@5/dist/tesseract.min.js"></script>
  <link href="https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700&display=swap" rel="stylesheet" />

  <style>
    /* === STYLES === */
    body {
      font-family: 'Prompt', sans-serif;
      background-color: #e5e7eb;
      -webkit-tap-highlight-color: transparent;
    }
    .mobile-shell {
      max-width: 430px;
      min-height: 100dvh;
      margin: 0 auto;
      background-color: #f3f4f6;
      box-shadow: 0 0 30px rgba(0, 0, 0, 0.08);
    }
    .badge-shopee { background-color: #ee4d2d; color: #ffffff; }
    .badge-lazada { background-color: #0f146d; color: #ffffff; }
    .badge-other  { background-color: #4b5563; color: #ffffff; }
    .tab-active   { border-bottom: 3px solid #2563eb; color: #2563eb; font-weight: 600; }
    .tab-inactive { color: #6b7280; }
  </style>
</head>
<body>
  <div class="mobile-shell pb-24">

    <!-- === HEADER === -->
    <header class="bg-white shadow-sm sticky top-0 z-20">
      <div class="px-4 py-3 flex items-center justify-between">
        <div>
          <h1 class="text-base font-bold text-gray-800">🛒 ShopPrice Tracker</h1>
          <p class="text-[11px] text-gray-500">เช็คราคาต่อหน่วย Shopee & Lazada</p>
        </div>
        <div class="flex items-center gap-1.5">
          <button type="button" onclick="loadData()" class="px-2.5 py-1.5 text-gray-700 hover:text-blue-600 rounded-lg bg-gray-100 text-xs font-medium" title="รีเฟรชข้อมูล">
            🔄 รีเฟรช
          </button>
          <button type="button" onclick="openSettings()" class="px-2.5 py-1.5 text-gray-700 hover:text-blue-600 rounded-lg bg-gray-100 text-xs font-medium" title="ตั้งค่า URL">
            ⚙️
          </button>
        </div>
      </div>

      <!-- Navigation Tabs -->
      <div class="flex border-t border-gray-100 bg-white">
        <button id="tab-btn-check" type="button" onclick="switchTab('check')" class="flex-1 py-2.5 text-xs sm:text-sm text-center tab-active">
          🔍 เช็คราคาสินค้า
        </button>
        <button id="tab-btn-add" type="button" onclick="switchTab('add')" class="flex-1 py-2.5 text-xs sm:text-sm text-center tab-inactive">
          📸 สแกน OCR / บันทึก
        </button>
      </div>
    </header>

    <main class="px-3.5 pt-3.5">

      <!-- Status Banner -->
      <div id="status-banner" class="hidden mb-3 px-3.5 py-2.5 rounded-xl text-xs font-medium"></div>

      <!-- ========================================== -->
      <!-- TAB 1: PRICE CHECKER                       -->
      <!-- ========================================== -->
      <section id="tab-check" class="space-y-3">
        <div class="bg-white p-3.5 rounded-2xl shadow-sm space-y-2.5">
          <div>
            <label class="block text-xs font-medium text-gray-500 mb-1">ค้นหาสินค้าที่เคยซื้อ</label>
            <input id="search-input" type="text" oninput="renderList()"
              placeholder="พิมพ์ชื่อสินค้าหรือชื่อร้าน เช่น ทิชชู่เปียก..."
              class="w-full px-3 py-2 border border-gray-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
          </div>

          <div class="grid grid-cols-2 gap-2">
            <div>
              <label class="block text-[11px] font-medium text-gray-500 mb-1">เทียบราคาต่อหน่วย (฿)</label>
              <input id="compare-price" type="number" step="0.01" oninput="renderList()"
                placeholder="เช่น 29.50"
                class="w-full px-2.5 py-2 border border-gray-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-blue-500" />
            </div>
            <div>
              <label class="block text-[11px] font-medium text-gray-500 mb-1">เรียงลำดับตาม</label>
              <select id="sort-select" onchange="renderList()"
                class="w-full px-2.5 py-2 border border-gray-200 rounded-xl text-xs bg-white focus:outline-none focus:ring-2 focus:ring-blue-500">
                <option value="item_asc" selected>เรียงตามรายการสินค้า (ก-ฮ)</option>
                <option value="price_asc">ราคาต่อหน่วย ถูกสุดก่อน</option>
                <option value="date_desc">วันที่ซื้อ ล่าสุดก่อน</option>
              </select>
            </div>
          </div>
        </div>

        <!-- Summary Stats -->
        <div id="summary-box" class="hidden grid-cols-2 gap-2.5">
          <div class="bg-emerald-50 border border-emerald-200 p-3 rounded-2xl">
            <p class="text-[11px] text-emerald-700 font-medium">🏆 ถูกสุดที่เคยซื้อ</p>
            <p id="stat-best-price" class="text-lg font-bold text-emerald-800 mt-0.5">-</p>
            <p id="stat-best-meta" class="text-[10px] text-emerald-600 mt-0.5 truncate">-</p>
          </div>
          <div class="bg-blue-50 border border-blue-200 p-3 rounded-2xl">
            <p class="text-[11px] text-blue-700 font-medium">🕒 ซื้อล่าสุด</p>
            <p id="stat-latest-price" class="text-lg font-bold text-blue-800 mt-0.5">-</p>
            <p id="stat-latest-meta" class="text-[10px] text-blue-600 mt-0.5 truncate">-</p>
          </div>
        </div>

        <!-- Compare Verdict Banner -->
        <div id="compare-verdict" class="hidden p-3 rounded-2xl text-xs font-semibold text-center"></div>

        <!-- Shops Comparison Bar for Current Search -->
        <div id="shops-compare-box" class="hidden bg-white p-3 rounded-2xl shadow-sm border border-gray-100 space-y-1.5">
          <p class="text-xs font-semibold text-gray-700">🏪 เปรียบเทียบราคาต่ำสุดแยกตามร้านค้า</p>
          <div id="shops-compare-list" class="flex flex-wrap gap-1.5"></div>
        </div>

        <!-- Item List -->
        <div id="loading-indicator" class="hidden text-center py-8 text-gray-400 text-xs">
          กำลังโหลดข้อมูลจาก Google Sheets...
        </div>
        <div id="items-container" class="space-y-2.5"></div>
      </section>

      <!-- ========================================== -->
      <!-- TAB 2: MULTI-OCR & BATCH ADD FORM          -->
      <!-- ========================================== -->
      <section id="tab-add" class="hidden space-y-3">

        <!-- OCR Upload Card -->
        <div class="bg-white p-3.5 rounded-2xl shadow-sm space-y-2.5">
          <div class="flex items-center justify-between">
            <h2 class="text-xs font-bold text-gray-800">📸 สแกนออเดอร์ (Tesseract OCR)</h2>
            <span class="text-[10px] bg-green-100 text-green-700 px-2 py-0.5 rounded-full">ฟรี · ไทย+อังกฤษ</span>
          </div>

          <label for="ocr-file-input" id="ocr-pick-label"
            class="flex flex-col items-center justify-center w-full h-24 border-2 border-dashed border-blue-300 rounded-xl bg-blue-50/60 active:bg-blue-100 hover:bg-blue-50 transition cursor-pointer px-2 text-center">
            <span class="text-xs font-bold text-blue-700">แตะที่นี่เพื่อเลือกรูปแคปหน้าจอออเดอร์</span>
            <span class="text-[11px] text-gray-500 mt-0.5">เลือกได้ทีละ 1 หรือหลายรูปพร้อมกัน</span>
          </label>
          <input id="ocr-file-input" type="file" accept="image/*" multiple class="sr-only" />

          <!-- Progress -->
          <div id="ocr-progress-box" class="hidden bg-blue-50 border border-blue-200 p-2.5 rounded-xl space-y-1.5">
            <div class="flex items-center justify-between text-xs text-blue-800 font-medium">
              <span id="ocr-status-text">กำลังเตรียมภาพ...</span>
              <div class="flex items-center gap-2">
                <span id="ocr-percent-text">0%</span>
                <button type="button" onclick="cancelOCR()" class="text-[11px] text-rose-600 underline">ยกเลิก</button>
              </div>
            </div>
            <div class="w-full bg-blue-200 rounded-full h-2">
              <div id="ocr-progress-bar" class="bg-blue-600 h-2 rounded-full transition-all duration-200" style="width: 0%"></div>
            </div>
            <p class="text-[10px] text-blue-600">* โหลดชุดภาษาไทยครั้งแรกอาจใช้เวลาสักครู่ ครั้งถัดไปจะไวขึ้น</p>
          </div>

          <!-- Raw OCR Text Result -->
          <div id="ocr-raw-box" class="hidden space-y-1">
            <div class="flex items-center justify-between">
              <label class="text-[11px] font-medium text-gray-500">ข้อความดิบจาก OCR</label>
              <div class="flex items-center gap-2">
                <button type="button" onclick="reparseRawText()" class="text-[11px] text-blue-600 font-medium">แยกเป็นรายการใหม่</button>
                <button type="button" onclick="document.getElementById('ocr-raw-box').classList.add('hidden')" class="text-[11px] text-gray-400">ซ่อน</button>
              </div>
            </div>
            <textarea id="ocr-raw-text" rows="4"
              class="w-full p-2 text-xs bg-gray-50 border border-gray-200 rounded-xl text-gray-700 font-mono"></textarea>
          </div>
        </div>

        <!-- Common Header Fields for Batch -->
        <div class="bg-white p-3.5 rounded-2xl shadow-sm space-y-3">
          <div class="flex items-center justify-between">
            <h2 class="text-xs font-bold text-gray-800">📝 รายการสินค้าที่จะบันทึก (<span id="draft-count">1</span> รายการ)</h2>
            <button type="button" onclick="addDraftCard()" class="text-xs font-semibold text-blue-600 bg-blue-50 px-2.5 py-1 rounded-lg hover:bg-blue-100">
              + เพิ่มรายการเอง
            </button>
          </div>

          <div class="grid grid-cols-2 gap-2.5 pb-2 border-b border-gray-100">
            <div>
              <label class="block text-[11px] font-medium text-gray-600 mb-1">วันที่ซื้อ (ใช้ร่วมกัน) *</label>
              <input id="batch-date" type="date" required
                class="w-full px-2.5 py-1.5 border border-gray-200 rounded-xl text-xs" />
            </div>
            <div>
              <label class="block text-[11px] font-medium text-gray-600 mb-1">ร้านค้าหลัก (ทุกใบ)</label>
              <input id="batch-shopname" type="text" list="shopname-list"
                oninput="applyDefaultShopToEmptyCards(this.value)"
                placeholder="เว้นว่างได้ถ้าคนละร้าน"
                class="w-full px-2.5 py-1.5 border border-gray-200 rounded-xl text-xs" />
            </div>
          </div>

          <!-- Dynamic Item Cards Container -->
          <div id="draft-items-container" class="space-y-3"></div>

          <datalist id="shortname-list"></datalist>
          <datalist id="shopname-list"></datalist>

          <button id="submit-batch-btn" type="button" onclick="submitBatch()"
            class="w-full py-3 bg-blue-600 hover:bg-blue-700 text-white font-semibold rounded-xl text-sm shadow-sm transition">
            💾 บันทึกทั้งหมดลง Google Sheets
          </button>
        </div>
      </section>
    </main>
  </div>

  <!-- === EDIT ITEM MODAL === -->
  <div id="edit-modal" class="hidden fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-3.5 overflow-y-auto">
    <div class="bg-white rounded-2xl max-w-sm w-full p-4 space-y-2.5 my-auto">
      <div class="flex items-center justify-between">
        <h3 class="text-sm font-bold text-gray-800">✏️ แก้ไขรายการสินค้า</h3>
        <button type="button" onclick="closeEditModal()" class="text-xs text-gray-400 hover:text-gray-600">ปิด</button>
      </div>

      <input id="edit-id" type="hidden" />

      <div class="grid grid-cols-2 gap-2">
        <div>
          <label class="block text-[11px] font-medium text-gray-600 mb-0.5">วันที่ซื้อ *</label>
          <input id="edit-date" type="date" class="w-full px-2.5 py-1.5 border border-gray-200 rounded-xl text-xs" />
        </div>
        <div>
          <label class="block text-[11px] font-medium text-gray-600 mb-0.5">แพลตฟอร์ม *</label>
          <select id="edit-platform" class="w-full px-2 py-1.5 border border-gray-200 rounded-xl text-xs bg-white">
            <option value="Shopee">Shopee</option>
            <option value="Lazada">Lazada</option>
            <option value="อื่นๆ">อื่นๆ</option>
          </select>
        </div>
      </div>

      <div>
        <label class="block text-[11px] font-medium text-gray-600 mb-0.5">ชื่อเรียกสั้น / หมวดหมู่มาตรฐาน *</label>
        <input id="edit-shortname" type="text" list="shortname-list"
          class="w-full px-2.5 py-1.5 border border-gray-200 rounded-xl text-sm" />
      </div>

      <div>
        <label class="block text-[11px] font-medium text-gray-600 mb-0.5">ชื่อร้านค้า</label>
        <input id="edit-shopname" type="text" list="shopname-list"
          class="w-full px-2.5 py-1.5 border border-gray-200 rounded-xl text-xs" />
      </div>

      <div>
        <label class="block text-[11px] font-medium text-gray-600 mb-0.5">ชื่อสินค้าเต็ม</label>
        <input id="edit-productname" type="text"
          class="w-full px-2.5 py-1.5 border border-gray-200 rounded-xl text-xs" />
      </div>

      <div class="grid grid-cols-3 gap-1.5">
        <div>
          <label class="block text-[10px] font-medium text-gray-600 mb-0.5">ยอดจ่าย (฿) *</label>
          <input id="edit-totalpaid" type="number" step="0.01" oninput="updateEditUnitPricePreview()"
            class="w-full px-2 py-1.5 border border-gray-200 rounded-xl text-sm font-bold text-blue-700" />
        </div>
        <div>
          <label class="block text-[10px] font-medium text-gray-600 mb-0.5">จำนวน *</label>
          <input id="edit-qty" type="number" step="0.01" oninput="updateEditUnitPricePreview()"
            class="w-full px-2 py-1.5 border border-gray-200 rounded-xl text-sm" />
        </div>
        <div>
          <label class="block text-[10px] font-medium text-gray-600 mb-0.5">หน่วย</label>
          <input id="edit-unit" type="text" oninput="updateEditUnitPricePreview()"
            class="w-full px-2 py-1.5 border border-gray-200 rounded-xl text-sm" />
        </div>
      </div>

      <div class="flex items-center justify-between bg-blue-50 px-2.5 py-1.5 rounded-xl border border-blue-100">
        <span class="text-[11px] text-blue-800">ราคาต่อหน่วยใหม่:</span>
        <span id="edit-up-preview" class="text-xs font-bold text-blue-700">฿0.00 / ชิ้น</span>
      </div>

      <div>
        <label class="block text-[11px] font-medium text-gray-600 mb-0.5">หมายเหตุ</label>
        <input id="edit-note" type="text"
          class="w-full px-2.5 py-1.5 border border-gray-200 rounded-xl text-xs" />
      </div>

      <div class="flex justify-end gap-2 pt-1">
        <button type="button" onclick="closeEditModal()" class="px-3.5 py-2 text-xs text-gray-600 bg-gray-100 rounded-xl">ยกเลิก</button>
        <button id="save-edit-btn" type="button" onclick="saveEditItem()" class="px-4 py-2 text-xs text-white bg-blue-600 rounded-xl font-semibold">💾 บันทึกการแก้ไข</button>
      </div>
    </div>
  </div>

  <!-- === SETTINGS MODAL === -->
  <div id="settings-modal" class="hidden fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
    <div class="bg-white rounded-2xl max-w-sm w-full p-4 space-y-3">
      <h3 class="text-sm font-bold text-gray-800">⚙️ ตั้งค่า Google Apps Script URL</h3>
      <p class="text-[11px] text-gray-500">วาง Web App URL ที่ได้จากการ Deploy Google Apps Script</p>
      <input id="settings-url-input" type="url" placeholder="https://script.google.com/macros/s/.../exec"
        class="w-full px-3 py-2 border border-gray-300 rounded-xl text-xs" />
      <div class="flex justify-end gap-2">
        <button type="button" onclick="closeSettings()" class="px-3.5 py-1.5 text-xs text-gray-600 bg-gray-100 rounded-xl">ยกเลิก</button>
        <button type="button" onclick="saveSettings()" class="px-3.5 py-1.5 text-xs text-white bg-blue-600 rounded-xl font-medium">บันทึก</button>
      </div>
    </div>
  </div>

  <script>
    // === CONFIG ===
    const CONFIG = {
      SCRIPT_URL: 'https://script.google.com/macros/s/AKfycbw7pki7Zsuudo_VUAzIeNVfRpKgVaGSLRxB8y9wHa4jIW8lcSn3LZw-GxI6IVp9yDxd3Q/exec',
      STORAGE_KEY_URL: 'shop_tracker_script_url',
      OCR_MAX_WIDTH: 1200
    };

    // === STATE ===
    let allItems = [];
    let draftItems = [];
    let activeOcrWorker = null;
    let isOcrCancelled = false;

    // === INIT ===
    window.addEventListener('DOMContentLoaded', () => {
      document.getElementById('batch-date').valueAsDate = new Date();
      resetDrafts();

      const fileInput = document.getElementById('ocr-file-input');
      fileInput.addEventListener('change', (e) => {
        const selectedFiles = Array.from(e.target.files || []);
        e.target.value = '';
        if (selectedFiles.length > 0) {
          runBatchOCR(selectedFiles);
        }
      });

      const url = getScriptUrl();
      if (!url) {
        showBanner('กรุณากดปุ่ม ⚙️ มุมขวาบน เพื่อวาง Google Apps Script URL ก่อนเริ่มใช้งาน', 'warn');
      } else {
        loadData();
      }
    });

    // === LOGIC: SETTINGS & NAVIGATION ===
    function getScriptUrl() {
      return localStorage.getItem(CONFIG.STORAGE_KEY_URL) || CONFIG.SCRIPT_URL;
    }

    function openSettings() {
      document.getElementById('settings-url-input').value = getScriptUrl();
      document.getElementById('settings-modal').classList.remove('hidden');
    }

    function closeSettings() {
      document.getElementById('settings-modal').classList.add('hidden');
    }

    function saveSettings() {
      const val = document.getElementById('settings-url-input').value.trim();
      localStorage.setItem(CONFIG.STORAGE_KEY_URL, val);
      closeSettings();
      showBanner('บันทึก URL เรียบร้อย กำลังโหลดข้อมูล...', 'success');
      loadData();
    }

    function switchTab(tab) {
      const isCheck = tab === 'check';
      document.getElementById('tab-check').classList.toggle('hidden', !isCheck);
      document.getElementById('tab-add').classList.toggle('hidden', isCheck);
      document.getElementById('tab-btn-check').className = `flex-1 py-2.5 text-xs sm:text-sm text-center ${isCheck ? 'tab-active' : 'tab-inactive'}`;
      document.getElementById('tab-btn-add').className = `flex-1 py-2.5 text-xs sm:text-sm text-center ${!isCheck ? 'tab-active' : 'tab-inactive'}`;
    }

    function showBanner(msg, type = 'info') {
      const el = document.getElementById('status-banner');
      el.textContent = msg;
      el.className = 'mb-3 px-3.5 py-2.5 rounded-xl text-xs font-medium ' + (
        type === 'error' ? 'bg-red-100 text-red-700' :
        type === 'warn'  ? 'bg-amber-100 text-amber-800' :
        type === 'success' ? 'bg-emerald-100 text-emerald-800' : 'bg-blue-100 text-blue-800'
      );
      el.classList.remove('hidden');
      if (type === 'success') setTimeout(() => el.classList.add('hidden'), 4500);
    }

    // === LOGIC: DATA FETCH & RENDER (TAB 1) ===
    async function loadData() {
      const url = getScriptUrl();
      if (!url) return;

      document.getElementById('loading-indicator').classList.remove('hidden');
      try {
        const res = await fetch(url);
        const json = await res.json();
        if (json.status === 'success') {
          allItems = json.data || [];
          updateSuggestions();
          renderList();
        } else {
          showBanner('โหลดข้อมูลไม่สำเร็จ: ' + json.message, 'error');
        }
      } catch (err) {
        showBanner('เชื่อมต่อ Google Sheets ไม่ได้ กรุณาตรวจสอบ URL', 'error');
      } finally {
        document.getElementById('loading-indicator').classList.add('hidden');
      }
    }

    function updateSuggestions() {
      const uniqueShortNames = [...new Set(allItems.map(i => i.ShortName).filter(Boolean))];
      document.getElementById('shortname-list').innerHTML = uniqueShortNames
        .map(n => `<option value="${escapeHtml(n)}">`).join('');

      const uniqueShopNames = [...new Set(allItems.map(i => i.ShopName).filter(Boolean))];
      document.getElementById('shopname-list').innerHTML = uniqueShopNames
        .map(s => `<option value="${escapeHtml(s)}">`).join('');
    }

    function getShopsForShortName(shortName) {
      const key = (shortName || '').trim().toLowerCase();
      if (!key) return [];
      const matched = allItems.filter(i => (i.ShortName || '').trim().toLowerCase() === key && i.ShopName);
      const shopMap = {};
      matched.forEach(item => {
        const shop = item.ShopName.trim();
        const price = Number(item.UnitPrice) || 0;
        if (!shopMap[shop] || price < shopMap[shop].bestPrice) {
          shopMap[shop] = { shop, bestPrice: price, unit: item.Unit || 'ชิ้น' };
        }
      });
      return Object.values(shopMap).sort((a, b) => a.bestPrice - b.bestPrice);
    }

    function getItemSortKey(item) {
      return `${(item.ShortName || item.ProductName || '').trim()} ${(item.ProductName || '').trim()}`.trim();
    }

    function renderList() {
      const query = document.getElementById('search-input').value.trim().toLowerCase();
      const sortMode = document.getElementById('sort-select').value;
      const compareVal = parseFloat(document.getElementById('compare-price').value);

      let filtered = allItems.filter(item => {
        if (!query) return true;
        const hay = `${item.ShortName} ${item.ProductName} ${item.ShopName} ${item.Platform} ${item.Note}`.toLowerCase();
        return hay.includes(query);
      });

      const container = document.getElementById('items-container');
      const summaryBox = document.getElementById('summary-box');
      const verdictBox = document.getElementById('compare-verdict');
      const shopsBox = document.getElementById('shops-compare-box');
      const shopsList = document.getElementById('shops-compare-list');

      if (filtered.length === 0) {
        summaryBox.classList.add('hidden');
        verdictBox.classList.add('hidden');
        shopsBox.classList.add('hidden');
        container.innerHTML = `<div class="text-center py-10 text-gray-400 text-xs">ไม่พบรายการสินค้า${query ? 'สำหรับ "' + escapeHtml(query) + '"' : ''}</div>`;
        return;
      }

      const bestItem = filtered.reduce((min, cur) => Number(cur.UnitPrice) < Number(min.UnitPrice) ? cur : min, filtered[0]);
      const latestItem = [...filtered].sort((a, b) => new Date(b.Date) - new Date(a.Date))[0];

      summaryBox.classList.remove('hidden');
      document.getElementById('stat-best-price').textContent = `฿${formatNum(bestItem.UnitPrice)} / ${bestItem.Unit || 'ชิ้น'}`;
      document.getElementById('stat-best-meta').textContent = `${bestItem.Platform}${bestItem.ShopName ? ' · ' + bestItem.ShopName : ''} · ${formatDate(bestItem.Date)}`;
      document.getElementById('stat-latest-price').textContent = `฿${formatNum(latestItem.UnitPrice)} / ${latestItem.Unit || 'ชิ้น'}`;
      document.getElementById('stat-latest-meta').textContent = `${latestItem.Platform}${latestItem.ShopName ? ' · ' + latestItem.ShopName : ''} · ${formatDate(latestItem.Date)}`;

      const shopSummary = {};
      filtered.forEach(it => {
        const sName = (it.ShopName || '').trim() || `(ไม่ระบุร้าน · ${it.Platform})`;
        const up = Number(it.UnitPrice) || 0;
        if (!shopSummary[sName] || up < shopSummary[sName].minPrice) {
          shopSummary[sName] = { name: sName, minPrice: up, unit: it.Unit || 'ชิ้น', count: 0 };
        }
        shopSummary[sName].count++;
      });
      const sortedShops = Object.values(shopSummary).sort((a, b) => a.minPrice - b.minPrice);
      if (sortedShops.length > 0 && query) {
        shopsBox.classList.remove('hidden');
        shopsList.innerHTML = sortedShops.map((s, i) => `
          <span class="text-[11px] px-2.5 py-1 rounded-full border ${i === 0 ? 'bg-emerald-50 border-emerald-300 text-emerald-800 font-semibold' : 'bg-gray-50 border-gray-200 text-gray-700'}">
            ${i === 0 ? '🏆 ' : ''}${escapeHtml(s.name)}: ฿${formatNum(s.minPrice)}/${escapeHtml(s.unit)}
          </span>
        `).join('');
      } else {
        shopsBox.classList.add('hidden');
      }

      if (!isNaN(compareVal) && compareVal > 0) {
        const bestPrice = Number(bestItem.UnitPrice);
        const diff = compareVal - bestPrice;
        const pct = bestPrice > 0 ? ((diff / bestPrice) * 100).toFixed(1) : 0;
        verdictBox.classList.remove('hidden');
        if (diff <= 0) {
          verdictBox.className = 'p-3 rounded-2xl text-xs font-semibold text-center bg-emerald-100 text-emerald-800 border border-emerald-300';
          verdictBox.textContent = `✅ คุ้มมาก! ถูกกว่าสถิติต่ำสุด ${Math.abs(pct)}% (ประหยัด ฿${formatNum(Math.abs(diff))}/หน่วย)`;
        } else {
          verdictBox.className = 'p-3 rounded-2xl text-xs font-semibold text-center bg-rose-100 text-rose-800 border border-rose-300';
          verdictBox.textContent = `⚠️ แพงกว่าสถิติต่ำสุด +${pct}% (+฿${formatNum(diff)}/หน่วย)`;
        }
      } else {
        verdictBox.classList.add('hidden');
      }

      if (sortMode === 'price_asc') {
        filtered.sort((a, b) => Number(a.UnitPrice) - Number(b.UnitPrice));
      } else if (sortMode === 'date_desc') {
        filtered.sort((a, b) => new Date(b.Date) - new Date(a.Date));
      } else {
        filtered.sort((a, b) => getItemSortKey(a).localeCompare(getItemSortKey(b), 'th'));
      }

      container.innerHTML = filtered.map(item => {
        const badgeClass = item.Platform === 'Shopee' ? 'badge-shopee' : item.Platform === 'Lazada' ? 'badge-lazada' : 'badge-other';
        const isBest = item.ID === bestItem.ID && filtered.length > 1;
        return `
          <div class="bg-white p-3 rounded-2xl shadow-sm border ${isBest ? 'border-emerald-300' : 'border-gray-100'}">
            <div class="flex items-start justify-between gap-2">
              <div class="min-w-0">
                <div class="flex items-center gap-1.5 flex-wrap">
                  <span class="text-[10px] font-semibold px-2 py-0.5 rounded-full ${badgeClass}">${escapeHtml(item.Platform)}</span>
                  ${isBest ? '<span class="text-[10px] font-semibold px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-700">🏆 ถูกสุด</span>' : ''}
                  ${item.ShopName ? `<span class="text-[10px] font-medium px-2 py-0.5 rounded-full bg-gray-100 text-gray-700">🏪 ${escapeHtml(item.ShopName)}</span>` : ''}
                  <span class="text-[11px] text-gray-400">${formatDate(item.Date)}</span>
                </div>
                <h3 class="text-sm font-bold text-gray-800 mt-1 truncate">${escapeHtml(item.ShortName || item.ProductName)}</h3>
                ${item.ProductName && item.ProductName !== item.ShortName ? `<p class="text-xs text-gray-500 line-clamp-2 mt-0.5">${escapeHtml(item.ProductName)}</p>` : ''}
                <p class="text-[11px] text-gray-400 mt-1">
                  จ่ายรวม ฿${formatNum(item.TotalPaid)} (${item.Qty} ${escapeHtml(item.Unit || 'ชิ้น')})
                </p>
                ${item.Note ? `<p class="text-[11px] text-amber-600 mt-0.5">📝 ${escapeHtml(item.Note)}</p>` : ''}
              </div>
              <div class="text-right shrink-0">
                <p class="text-sm font-bold text-blue-700">฿${formatNum(item.UnitPrice)}</p>
                <p class="text-[10px] text-gray-400">ต่อ ${escapeHtml(item.Unit || 'ชิ้น')}</p>
                <div class="mt-1.5 flex items-center justify-end gap-2">
                  <button type="button" onclick="openEditModal('${escapeHtml(item.ID)}')" class="text-[11px] text-blue-600 hover:underline font-medium">แก้ไข</button>
                  <button type="button" onclick="deleteItem('${escapeHtml(item.ID)}')" class="text-[11px] text-gray-300 hover:text-red-500">ลบ</button>
                </div>
              </div>
            </div>
          </div>
        `;
      }).join('');
    }

    // === LOGIC: EDIT EXISTING ITEM ===
    function openEditModal(id) {
      const target = allItems.find(it => String(it.ID) === String(id));
      if (!target) {
        showBanner('ไม่พบข้อมูลรายการที่ต้องการแก้ไข', 'error');
        return;
      }

      document.getElementById('edit-id').value = target.ID;
      let formattedDate = '';
      if (target.Date) {
        const dt = new Date(target.Date);
        if (!isNaN(dt)) {
          formattedDate = dt.toISOString().slice(0, 10);
        } else if (/^\d{4}-\d{2}-\d{2}/.test(String(target.Date))) {
          formattedDate = String(target.Date).slice(0, 10);
        }
      }
      document.getElementById('edit-date').value = formattedDate;
      document.getElementById('edit-platform').value = target.Platform || 'Shopee';
      document.getElementById('edit-shortname').value = target.ShortName || '';
      document.getElementById('edit-shopname').value = target.ShopName || '';
      document.getElementById('edit-productname').value = target.ProductName || '';
      document.getElementById('edit-totalpaid').value = target.TotalPaid !== undefined ? target.TotalPaid : '';
      document.getElementById('edit-qty').value = target.Qty !== undefined ? target.Qty : 1;
      document.getElementById('edit-unit').value = target.Unit || 'ชิ้น';
      document.getElementById('edit-note').value = target.Note || '';

      updateEditUnitPricePreview();
      document.getElementById('edit-modal').classList.remove('hidden');
    }

    function closeEditModal() {
      document.getElementById('edit-modal').classList.add('hidden');
    }

    function updateEditUnitPricePreview() {
      const total = parseFloat(document.getElementById('edit-totalpaid').value) || 0;
      const qty = parseFloat(document.getElementById('edit-qty').value) || 1;
      const unit = (document.getElementById('edit-unit').value || 'ชิ้น').trim() || 'ชิ้น';
      const up = qty > 0 ? total / qty : 0;
      document.getElementById('edit-up-preview').textContent = `฿${formatNum(up)} / ${unit}`;
    }

    async function saveEditItem() {
      const url = getScriptUrl();
      if (!url) {
        openSettings();
        return;
      }

      const id = document.getElementById('edit-id').value;
      const shortName = document.getElementById('edit-shortname').value.trim();
      const productName = document.getElementById('edit-productname').value.trim();
      const totalPaid = parseFloat(document.getElementById('edit-totalpaid').value);
      const qty = parseFloat(document.getElementById('edit-qty').value) || 1;

      if (!shortName && !productName) {
        showBanner('กรุณากรอกชื่อเรียกสั้นหรือชื่อสินค้า', 'warn');
        return;
      }
      if (isNaN(totalPaid) || totalPaid < 0) {
        showBanner('กรุณากรอกยอดจ่าย (฿) ให้ถูกต้อง', 'warn');
        return;
      }

      const btn = document.getElementById('save-edit-btn');
      btn.disabled = true;
      btn.textContent = '⏳ กำลังบันทึก...';

      const payload = {
        action: 'edit',
        ID: id,
        Date: document.getElementById('edit-date').value,
        Platform: document.getElementById('edit-platform').value,
        ShortName: shortName || productName,
        ProductName: productName,
        ShopName: document.getElementById('edit-shopname').value.trim(),
        TotalPaid: totalPaid,
        Qty: qty > 0 ? qty : 1,
        Unit: document.getElementById('edit-unit').value.trim() || 'ชิ้น',
        Note: document.getElementById('edit-note').value.trim()
      };

      try {
        const res = await fetch(url, {
          method: 'POST',
          headers: { 'Content-Type': 'text/plain;charset=utf-8' },
          body: JSON.stringify(payload)
        });
        const textRes = await res.text();
        const json = JSON.parse(textRes);
        if (json.status === 'success') {
          closeEditModal();
          showBanner('บันทึกการแก้ไขเรียบร้อยแล้ว!', 'success');
          await loadData();
        } else {
          showBanner('แก้ไขไม่สำเร็จ: ' + (json.message || 'ตรวจสอบ Apps Script'), 'error');
        }
      } catch (err) {
        showBanner('ส่งการแก้ไขไม่สำเร็จ: ' + err.message, 'error');
      } finally {
        btn.disabled = false;
        btn.textContent = '💾 บันทึกการแก้ไข';
      }
    }

    // === LOGIC: DRAFT CARDS MANAGEMENT ===
    function resetDrafts() {
      const defaultShop = document.getElementById('batch-shopname') ? document.getElementById('batch-shopname').value.trim() : '';
      draftItems = [createEmptyDraft({ ShopName: defaultShop })];
      renderDraftCards();
    }

    function createEmptyDraft(overrides = {}) {
      return {
        Platform: overrides.Platform || 'Shopee',
        ShopName: overrides.ShopName || '',
        ShortName: overrides.ShortName || '',
        ProductName: overrides.ProductName || '',
        TotalPaid: overrides.TotalPaid !== undefined && overrides.TotalPaid !== null ? String(overrides.TotalPaid) : '',
        Qty: overrides.Qty !== undefined && overrides.Qty !== null ? String(overrides.Qty) : '1',
        Unit: overrides.Unit || 'ชิ้น',
        Note: overrides.Note || ''
      };
    }

    function addDraftCard(overrides = {}) {
      const defaultShop = document.getElementById('batch-shopname').value.trim();
      draftItems.push(createEmptyDraft({ ShopName: defaultShop, ...overrides }));
      renderDraftCards();
    }

    function applyDefaultShopToEmptyCards(val) {
      draftItems.forEach((it, idx) => {
        if (!it._shopEdited) {
          it.ShopName = val;
          const inputEl = document.getElementById(`draft-shop-${idx}`);
          if (inputEl && document.activeElement !== inputEl) {
            inputEl.value = val;
          }
        }
      });
    }

    function selectSuggestedShop(index, shopName) {
      draftItems[index].ShopName = shopName;
      draftItems[index]._shopEdited = true;
      const inputEl = document.getElementById(`draft-shop-${index}`);
      if (inputEl) inputEl.value = shopName;
    }

    function removeDraftCard(index) {
      if (draftItems.length <= 1) {
        draftItems[0] = createEmptyDraft();
      } else {
        draftItems.splice(index, 1);
      }
      renderDraftCards();
    }

    function refreshUnitPricePreview(index) {
      const it = draftItems[index];
      if (!it) return;
      const total = parseFloat(it.TotalPaid) || 0;
      const qty = parseFloat(it.Qty) || 1;
      const unit = (it.Unit || 'ชิ้น').trim() || 'ชิ้น';
      const up = qty > 0 ? total / qty : 0;
      const previewEl = document.getElementById(`draft-up-${index}`);
      if (previewEl) {
        previewEl.textContent = `฿${formatNum(up)} / ${unit}`;
      }
    }

    function updateDraftField(index, field, value) {
      if (!draftItems[index]) return;
      draftItems[index][field] = value;
      if (field === 'ShopName') {
        draftItems[index]._shopEdited = true;
      }
      if (field === 'ShortName') {
        updateRelatedShopsHint(index, value);
      }
      if (field === 'TotalPaid' || field === 'Qty' || field === 'Unit') {
        refreshUnitPricePreview(index);
      }
    }

    function updateRelatedShopsHint(index, shortName) {
      const hintEl = document.getElementById(`draft-shop-hints-${index}`);
      if (!hintEl) return;
      const relatedShops = getShopsForShortName(shortName);
      if (relatedShops.length === 0) {
        hintEl.innerHTML = '';
        hintEl.classList.add('hidden');
        return;
      }
      hintEl.classList.remove('hidden');
      hintEl.innerHTML = `<span class="text-[10px] text-gray-500">ร้านที่เคยซื้อ: </span>` +
        relatedShops.map(s => `
          <button type="button" onclick="selectSuggestedShop(${index}, '${escapeHtml(s.shop)}')"
            class="text-[10px] bg-blue-50 hover:bg-blue-100 text-blue-700 border border-blue-200 px-2 py-0.5 rounded-full">
            🏪 ${escapeHtml(s.shop)} (฿${formatNum(s.bestPrice)})
          </button>
        `).join(' ');
    }

    function renderDraftCards() {
      document.getElementById('draft-count').textContent = draftItems.length;
      const container = document.getElementById('draft-items-container');

      container.innerHTML = draftItems.map((item, idx) => {
        const total = parseFloat(item.TotalPaid) || 0;
        const qty = parseFloat(item.Qty) || 1;
        const up = qty > 0 ? total / qty : 0;
        const relatedShops = getShopsForShortName(item.ShortName);

        return `
          <div class="p-3 rounded-2xl border border-gray-200 bg-gray-50/70 space-y-2">
            <div class="flex items-center justify-between">
              <span class="text-[11px] font-bold text-blue-700 bg-blue-100 px-2 py-0.5 rounded-full">รายการที่ #${idx + 1}</span>
              <div class="flex items-center gap-1.5">
                <select id="draft-platform-${idx}" onchange="updateDraftField(${idx}, 'Platform', this.value)"
                  class="px-2 py-1 border border-gray-200 rounded-lg text-xs bg-white font-medium">
                  <option value="Shopee" ${item.Platform === 'Shopee' ? 'selected' : ''}>Shopee</option>
                  <option value="Lazada" ${item.Platform === 'Lazada' ? 'selected' : ''}>Lazada</option>
                  <option value="อื่นๆ" ${item.Platform === 'อื่นๆ' ? 'selected' : ''}>อื่นๆ</option>
                </select>
                <button type="button" onclick="removeDraftCard(${idx})" class="text-xs text-rose-500 hover:text-rose-700 px-1 py-0.5">
                  🗑️ ลบ
                </button>
              </div>
            </div>

            <div>
              <label class="block text-[11px] font-medium text-gray-600 mb-0.5">ชื่อเรียกสั้น / หมวดหมู่มาตรฐาน *</label>
              <input id="draft-shortname-${idx}" type="text" list="shortname-list" value="${escapeHtml(item.ShortName)}"
                oninput="updateDraftField(${idx}, 'ShortName', this.value)"
                placeholder="เช่น ทิชชู่เปียก, อาหารแมว, แชมพู"
                class="w-full px-2.5 py-1.5 bg-white border border-gray-200 rounded-xl text-sm" />
            </div>

            <div>
              <label class="block text-[11px] font-medium text-gray-600 mb-0.5">ชื่อร้านค้า (แยกแต่ละรายการได้)</label>
              <input id="draft-shop-${idx}" type="text" list="shopname-list" value="${escapeHtml(item.ShopName)}"
                oninput="updateDraftField(${idx}, 'ShopName', this.value)"
                placeholder="ระบุชื่อร้านค้า เพื่อเทียบราคาหลายร้าน"
                class="w-full px-2.5 py-1.5 bg-white border border-gray-200 rounded-xl text-xs" />
              <div id="draft-shop-hints-${idx}" class="${relatedShops.length > 0 ? 'flex flex-wrap items-center gap-1 mt-1' : 'hidden flex-wrap items-center gap-1 mt-1'}">
                ${relatedShops.length > 0 ? `<span class="text-[10px] text-gray-500">ร้านที่เคยซื้อ: </span>` + relatedShops.map(s => `
                  <button type="button" onclick="selectSuggestedShop(${index}, '${escapeHtml(s.shop)}')"
                    class="text-[10px] bg-blue-50 hover:bg-blue-100 text-blue-700 border border-blue-200 px-2 py-0.5 rounded-full">
                    🏪 ${escapeHtml(s.shop)} (฿${formatNum(s.bestPrice)})
                  </button>
                `).join(' ') : ''}
              </div>
            </div>

            <div>
              <label class="block text-[11px] font-medium text-gray-600 mb-0.5">ชื่อสินค้าเต็ม (จากร้านค้า)</label>
              <input id="draft-product-${idx}" type="text" value="${escapeHtml(item.ProductName)}"
                oninput="updateDraftField(${idx}, 'ProductName', this.value)"
                placeholder="ชื่อสินค้าเต็ม..."
                class="w-full px-2.5 py-1.5 bg-white border border-gray-200 rounded-xl text-xs" />
            </div>

            <div class="grid grid-cols-3 gap-1.5">
              <div>
                <label class="block text-[10px] font-medium text-gray-600 mb-0.5">ยอดจ่าย (฿) *</label>
                <input id="draft-total-${idx}" type="number" step="0.01" value="${escapeHtml(item.TotalPaid)}"
                  oninput="updateDraftField(${idx}, 'TotalPaid', this.value)"
                  placeholder="0.00"
                  class="w-full px-2 py-1.5 bg-white border border-gray-200 rounded-xl text-sm font-bold text-blue-700" />
              </div>
              <div>
                <label class="block text-[10px] font-medium text-gray-600 mb-0.5">จำนวน *</label>
                <input id="draft-qty-${idx}" type="number" step="0.01" value="${escapeHtml(item.Qty)}"
                  oninput="updateDraftField(${idx}, 'Qty', this.value)"
                  class="w-full px-2 py-1.5 bg-white border border-gray-200 rounded-xl text-sm" />
              </div>
              <div>
                <label class="block text-[10px] font-medium text-gray-600 mb-0.5">หน่วย</label>
                <input id="draft-unit-${idx}" type="text" value="${escapeHtml(item.Unit)}"
                  oninput="updateDraftField(${idx}, 'Unit', this.value)"
                  placeholder="ชิ้น/แพ็ค"
                  class="w-full px-2 py-1.5 bg-white border border-gray-200 rounded-xl text-sm" />
              </div>
            </div>

            <div class="flex items-center justify-between bg-white px-2.5 py-1.5 rounded-xl border border-blue-100">
              <span class="text-[11px] text-gray-500">ราคาต่อหน่วย:</span>
              <span id="draft-up-${idx}" class="text-xs font-bold text-blue-700">฿${formatNum(up)} / ${escapeHtml(item.Unit || 'ชิ้น')}</span>
            </div>

            <div>
              <input id="draft-note-${idx}" type="text" value="${escapeHtml(item.Note)}"
                oninput="updateDraftField(${idx}, 'Note', this.value)"
                placeholder="หมายเหตุ (เช่น ส่วนลด/แฟลชเซลล์)"
                class="w-full px-2.5 py-1.5 bg-white border border-gray-200 rounded-xl text-xs" />
            </div>
          </div>
        `;
      }).join('');
    }

    function readDraftFromDOM(index) {
      const it = draftItems[index];
      if (!it) return null;
      const pEl = document.getElementById(`draft-platform-${index}`);
      const snEl = document.getElementById(`draft-shortname-${index}`);
      const shEl = document.getElementById(`draft-shop-${index}`);
      const prEl = document.getElementById(`draft-product-${index}`);
      const toEl = document.getElementById(`draft-total-${index}`);
      const qEl = document.getElementById(`draft-qty-${index}`);
      const uEl = document.getElementById(`draft-unit-${index}`);
      const nEl = document.getElementById(`draft-note-${index}`);

      return {
        Platform: pEl ? pEl.value : it.Platform,
        ShortName: snEl ? snEl.value : it.ShortName,
        ShopName: shEl ? shEl.value : it.ShopName,
        ProductName: prEl ? prEl.value : it.ProductName,
        TotalPaid: toEl ? toEl.value : it.TotalPaid,
        Qty: qEl ? qEl.value : it.Qty,
        Unit: uEl ? uEl.value : it.Unit,
        Note: nEl ? nEl.value : it.Note
      };
    }

    // === LOGIC: IMAGE PREPROCESS & TESSERACT.JS v5 OCR (tha+eng) ===
    function preprocessImageForOCR(file) {
      return new Promise((resolve) => {
        const img = new Image();
        const objectUrl = URL.createObjectURL(file);
        img.onload = () => {
          URL.revokeObjectURL(objectUrl);
          let w = img.width || 800;
          let h = img.height || 800;
          if (w > CONFIG.OCR_MAX_WIDTH) {
            h = Math.round((h * CONFIG.OCR_MAX_WIDTH) / w);
            w = CONFIG.OCR_MAX_WIDTH;
          }
          const canvas = document.createElement('canvas');
          canvas.width = w;
          canvas.height = h;
          const ctx = canvas.getContext('2d');
          ctx.fillStyle = '#ffffff';
          ctx.fillRect(0, 0, w, h);
          ctx.drawImage(img, 0, 0, w, h);

          canvas.toBlob((blob) => resolve(blob || file), 'image/jpeg', 0.85);
        };
        img.onerror = () => {
          URL.revokeObjectURL(objectUrl);
          resolve(file);
        };
        img.src = objectUrl;
      });
    }

    async function cancelOCR() {
      isOcrCancelled = true;
      if (activeOcrWorker) {
        try { await activeOcrWorker.terminate(); } catch (_) {}
        activeOcrWorker = null;
      }
      document.getElementById('ocr-progress-box').classList.add('hidden');
      showBanner('ยกเลิกการสแกน OCR แล้ว', 'warn');
    }

    function reparseRawText() {
      const raw = document.getElementById('ocr-raw-text').value || '';
      const defaultShop = document.getElementById('batch-shopname').value.trim();
      const extracted = parseMultiItemsFromOCR(raw, defaultShop);
      draftItems = extracted.length > 0 ? extracted : [createEmptyDraft({ ShopName: defaultShop, ProductName: raw.replace(/\s+/g, ' ').trim().slice(0, 100) })];
      renderDraftCards();
      showBanner(`อัปเดตรายการเป็น ${draftItems.length} การ์ดแล้ว`, 'success');
    }

    async function runBatchOCR(files) {
      if (!files || files.length === 0) return;

      if (typeof Tesseract === 'undefined') {
        showBanner('ไม่พบไลบรารี Tesseract OCR กรุณาเปิดใน Chrome/Safari แล้วรีเฟรชหน้าเว็บ', 'error');
        return;
      }

      isOcrCancelled = false;
      const progressBox = document.getElementById('ocr-progress-box');
      const statusText = document.getElementById('ocr-status-text');
      const percentText = document.getElementById('ocr-percent-text');
      const progressBar = document.getElementById('ocr-progress-bar');
      const rawBox = document.getElementById('ocr-raw-box');
      const rawTextEl = document.getElementById('ocr-raw-text');

      progressBox.classList.remove('hidden');
      rawBox.classList.add('hidden');
      percentText.textContent = '5%';
      progressBar.style.width = '5%';
      statusText.textContent = 'กำลังเตรียมชุดภาษา tha+eng...';

      let allRawTexts = [];
      let extractedItems = [];
      const defaultShop = document.getElementById('batch-shopname').value.trim();

      try {
        activeOcrWorker = await Tesseract.createWorker('tha+eng', 1, {
          logger: m => {
            if (isOcrCancelled) return;
            if (typeof m.progress === 'number') {
              const pct = Math.max(5, Math.round(m.progress * 100));
              percentText.textContent = pct + '%';
              progressBar.style.width = pct + '%';
            }
          }
        });

        for (let i = 0; i < files.length; i++) {
          if (isOcrCancelled) return;
          statusText.textContent = `กำลังสแกนรูปที่ ${i + 1} จาก ${files.length}...`;
          const optimizedBlob = await preprocessImageForOCR(files[i]);
          if (isOcrCancelled) return;

          const { data: { text } } = await activeOcrWorker.recognize(optimizedBlob);
          if (isOcrCancelled) return;

          const cleanText = (text || '').trim();
          allRawTexts.push(`--- รูปที่ ${i + 1} ---\n${cleanText}`);
          const itemsFromImage = parseMultiItemsFromOCR(cleanText, defaultShop);
          extractedItems.push(...itemsFromImage);
        }

        await activeOcrWorker.terminate();
        activeOcrWorker = null;

        rawTextEl.value = allRawTexts.join('\n\n');
        rawBox.classList.remove('hidden');

        if (extractedItems.length === 0) {
          const fallbackName = allRawTexts.join(' ').replace(/\s+/g, ' ').trim().slice(0, 100);
          extractedItems.push(createEmptyDraft({
            ShopName: defaultShop,
            ProductName: fallbackName
          }));
        }

        const firstDom = readDraftFromDOM(0) || draftItems[0];
        const isFirstEmpty = draftItems.length === 1 && !firstDom.ProductName && !firstDom.ShortName && !firstDom.TotalPaid;
        if (isFirstEmpty) {
          draftItems = extractedItems;
        } else {
          draftItems.push(...extractedItems);
        }
        renderDraftCards();
        showBanner(`สแกนเสร็จแล้ว (${extractedItems.length} รายการ) ตรวจสอบข้อมูลและกดบันทึกได้เลย`, 'success');
      } catch (err) {
        if (!isOcrCancelled) {
          showBanner('สแกน OCR ไม่สำเร็จ: ' + (err && err.message ? err.message : 'ไม่ทราบสาเหตุ'), 'error');
        }
      } finally {
        if (activeOcrWorker) {
          try { await activeOcrWorker.terminate(); } catch (_) {}
          activeOcrWorker = null;
        }
        progressBox.classList.add('hidden');
      }
    }

    function parsePriceNum(raw) {
      if (!raw) return null;
      const cleaned = String(raw).replace(/,/g, '').trim();
      const val = parseFloat(cleaned);
      if (isNaN(val) || val <= 0 || val >= 1000000) return null;
      return val;
    }

    function parseMultiItemsFromOCR(text, defaultShop = '') {
      const cleanStr = text || '';
      const lower = cleanStr.toLowerCase();

      let platform = 'Shopee';
      if (
        lower.includes('lazada') ||
        lower.includes('ลาซาด้า') ||
        lower.includes('order summary') ||
        lower.includes('subtotal') ||
        lower.includes('return/refund') ||
        /\btotal\b/i.test(cleanStr)
      ) {
        platform = 'Lazada';
      }

      const rawLines = cleanStr.split('\n').map(l => l.trim()).filter(Boolean);
      const junkLinePattern = /(^\d{1,2}:\d{2}|ให้คะแนน|คืนเงิน|คืนสินค้า|ซื้ออีกครั้ง|สำเร็จ|ที่ต้องได้รับ|ที่ต้องจัดส่ง|ที่ต้องชำระ|โค้ดส่วนลด|Coins|Shopee|Lazada|แชทเลย|ดูร้านค้า|รายละเอียดคำสั่งซื้อ|ช่องทางการชำระเงิน|หมายเลขคำสั่งซื้อ|เวลาที่สั่งซื้อ|เวลาที่ชำระเงิน|ยอดรวมสินค้า|ค่าจัดส่ง|ส่วนลดค่าจัดส่ง|Order Summary|Subtotal|Shipping Fee|Item Discount|Lazada Discount|Shipping Fee Voucher|Return\/Refund|Contact Lazada|Chat with Seller|Add to Cart|Buy again|30 Days Free Returns)/i;

      let shopeeTotal = null;
      let shopeeQty = null;
      const shopeeMatch = cleanStr.match(/สินค้ารวม\s*(\d+)\s*รายการ\s*[:.]?\s*[฿B8]?\s*([\d,]+\.?\d*)/i);
      if (shopeeMatch) {
        if (shopeeMatch[1]) shopeeQty = Number(shopeeMatch[1]);
        if (shopeeMatch[2]) shopeeTotal = parsePriceNum(shopeeMatch[2]);
      }

      let lazadaTotal = null;
      for (let i = 0; i < rawLines.length; i++) {
        const l = rawLines[i];
        if (/^total\b/i.test(l) && !/subtotal/i.test(l)) {
          const sameLinePrice = l.match(/(?:[฿B8]\s*)?([\d,]+\.?\d*)\s*$/);
          if (sameLinePrice && !/^total$/i.test(l.trim())) {
            lazadaTotal = parsePriceNum(sameLinePrice[1]);
          } else if (i + 1 < rawLines.length) {
            const nextLinePrice = rawLines[i + 1].match(/^[฿B8]?\s*([\d,]+\.?\d*)/);
            if (nextLinePrice) lazadaTotal = parsePriceNum(nextLinePrice[1]);
          }
          if (lazadaTotal !== null) break;
        }
      }

      let detectedQty = shopeeQty || null;
      const qtyMatch = cleanStr.match(/(?:qty\s*[:.]?\s*|(?:^|\s)[x×]\s*)(\d+)/i);
      if (qtyMatch && Number(qtyMatch[1]) > 0) {
        detectedQty = Number(qtyMatch[1]);
      }

      let detectedShop = defaultShop;
      for (let i = 0; i < Math.min(rawLines.length, 10); i++) {
        const l = rawLines[i];
        const shopHeaderMatch = l.match(/^(?:Mall|ร้านแนะนำ|LazMall|ร้านค้า)\s*[:|｜-]?\s*(.+)/i);
        if (shopHeaderMatch && shopHeaderMatch[1].trim().length >= 2) {
          detectedShop = shopHeaderMatch[1].trim();
          break;
        }
      }

      const productLines = [];
      for (const line of rawLines) {
        if (/สินค้ารวม\s*\d+\s*รายการ/i.test(line) || /^total\b/i.test(line)) break;
        const cleaned = line
          .replace(/(?:ให้คะแนน|คืนเงิน\/คืนสินค้า|ซื้ออีกครั้ง|สำเร็จ)/gi, '')
          .replace(/qty\s*[:.]?\s*\d+/gi, '')
          .replace(/(?:^|\s)[x×]\s*\d+(?:\s|$)/gi, '')
          .trim();

        if (
          cleaned.length >= 4 &&
          !junkLinePattern.test(cleaned) &&
          !/^[฿B\d\s.,=+-]+$/.test(cleaned)
        ) {
          productLines.push(cleaned);
        }
      }

      const bestProductName = productLines.length > 0
        ? productLines.reduce((a, b) => b.length > a.length ? b : a, productLines[0])
        : '';

      let finalTotal = '';
      if (platform === 'Lazada' && lazadaTotal !== null) {
        finalTotal = String(lazadaTotal);
      } else if (platform === 'Shopee' && shopeeTotal !== null) {
        finalTotal = String(shopeeTotal);
      } else if (lazadaTotal !== null) {
        finalTotal = String(lazadaTotal);
      } else if (shopeeTotal !== null) {
        finalTotal = String(shopeeTotal);
      }

      return [
        createEmptyDraft({
          Platform: platform,
          ShopName: detectedShop,
          ProductName: bestProductName,
          TotalPaid: finalTotal,
          Qty: detectedQty || 1
        })
      ];
    }

    // === LOGIC: BATCH SUBMIT & DELETE ===
    async function submitBatch() {
      const url = getScriptUrl();
      if (!url) {
        openSettings();
        showBanner('กรุณากรอก Google Apps Script URL ก่อนบันทึก', 'warn');
        return;
      }

      const dateVal = document.getElementById('batch-date').value || new Date().toISOString().slice(0, 10);
      const fallbackShop = (document.getElementById('batch-shopname').value || '').trim();
      const currentItems = draftItems.map((_, idx) => readDraftFromDOM(idx)).filter(Boolean);

      if (currentItems.length === 0) {
        showBanner('ไม่มีรายการสินค้าให้บันทึก', 'warn');
        return;
      }

      for (let i = 0; i < currentItems.length; i++) {
        const it = currentItems[i];
        const sName = (it.ShortName || '').trim();
        const pName = (it.ProductName || '').trim();
        const rawPaid = String(it.TotalPaid || '').replace(/,/g, '').trim();
        const paidNum = parseFloat(rawPaid);

        if (!sName && !pName) {
          showBanner(`กรุณากรอกชื่อเรียกสั้นหรือชื่อสินค้าในรายการที่ #${i + 1}`, 'warn');
          return;
        }
        if (rawPaid === '' || isNaN(paidNum) || paidNum <= 0) {
          showBanner(`กรุณากรอกยอดจ่าย (฿) มากกว่า 0 ในรายการที่ #${i + 1}`, 'warn');
          return;
        }
      }

      const btn = document.getElementById('submit-batch-btn');
      btn.disabled = true;

      let successCount = 0;
      let lastError = '';
      try {
        for (let i = 0; i < currentItems.length; i++) {
          btn.textContent = `⏳ กำลังบันทึก (${i + 1}/${currentItems.length})...`;
          const it = currentItems[i];
          const paidNum = parseFloat(String(it.TotalPaid).replace(/,/g, '').trim()) || 0;
          const qtyNum = parseFloat(String(it.Qty || '1').replace(/,/g, '').trim()) || 1;

          const payload = {
            action: 'add',
            Date: dateVal,
            Platform: it.Platform || 'Shopee',
            ShortName: (it.ShortName || '').trim() || (it.ProductName || '').trim(),
            ProductName: (it.ProductName || '').trim(),
            ShopName: ((it.ShopName || '').trim() || fallbackShop),
            TotalPaid: paidNum,
            Qty: qtyNum > 0 ? qtyNum : 1,
            Unit: ((it.Unit || '').trim() || 'ชิ้น'),
            Note: (it.Note || '').trim()
          };

          const res = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'text/plain;charset=utf-8' },
            body: JSON.stringify(payload)
          });

          if (!res.ok) {
            throw new Error(`HTTP ${res.status}`);
          }

          const textRes = await res.text();
          let json;
          try {
            json = JSON.parse(textRes);
          } catch (_) {
            throw new Error('ไม่ได้รับ JSON จาก Apps Script (ตรวจสอบการ Deploy เป็น Anyone)');
          }

          if (json.status === 'success') {
            successCount++;
          } else {
            lastError = json.message || 'Apps Script แจ้งข้อผิดพลาด';
          }
        }

        if (successCount > 0) {
          showBanner(`บันทึกสำเร็จ ${successCount} รายการลง Google Sheets เรียบร้อย!`, 'success');
          document.getElementById('batch-shopname').value = '';
          document.getElementById('ocr-raw-box').classList.add('hidden');
          resetDrafts();
          await loadData();
          switchTab('check');
        } else {
          showBanner('บันทึกลง Google Sheets ไม่สำเร็จ: ' + (lastError || 'ตรวจสอบสิทธิ์ Web App เป็น Anyone'), 'error');
        }
      } catch (err) {
        showBanner('ส่งข้อมูลไป Google Sheets ไม่สำเร็จ: ' + (err && err.message ? err.message : 'ไม่ทราบสาเหตุ'), 'error');
      } finally {
        btn.disabled = false;
        btn.textContent = '💾 บันทึกทั้งหมดลง Google Sheets';
      }
    }

    async function deleteItem(id) {
      if (!confirm('ต้องการลบรายการนี้ใช่หรือไม่?')) return;
      const url = getScriptUrl();
      try {
        const res = await fetch(url, {
          method: 'POST',
          headers: { 'Content-Type': 'text/plain;charset=utf-8' },
          body: JSON.stringify({ action: 'delete', id: id })
        });
        const json = await res.json();
        if (json.status === 'success') {
          showBanner('ลบรายการเรียบร้อย', 'success');
          loadData();
        }
      } catch (err) {
        showBanner('ลบไม่สำเร็จ: ' + err.message, 'error');
      }
    }

    // === HELPERS ===
    function formatNum(n) {
      return Number(n || 0).toLocaleString('th-TH', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }

    function formatDate(d) {
      if (!d) return '-';
      const dt = new Date(d);
      if (isNaN(dt)) return d;
      return dt.toLocaleDateString('th-TH', { day: '2-digit', month: 'short', year: '2-digit' });
    }

    function escapeHtml(str) {
      return String(str || '').replace(/[&<>"']/g, m => ({
        '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'
      }[m]));
    }
  </script>
</body>
</html>
