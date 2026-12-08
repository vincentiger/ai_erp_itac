# 委託檢查項目報價規格

## 需求

- 只有 manager 可以設定檢查項目預設單價、修改委託單報價與匯出報價單。
- 每個檢查項目在同一委託單內固定計價一次，不乘樣品數量。
- 委託單選取項目後，自動帶入目前預設單價。
- manager 可以修改該筆委託單帶入的單價及總價；修改只影響該筆委託單。
- 報價單輸出為 Word，保存當時的報價明細快照。

## 決策

價格主檔以 `lab_test_item.id` 為穩定鍵，並依幣別保存單價。委託單 values 保存 `quote_items`，每筆包含 item_id、item_name、currency、unit_price、subtotal；`quote_amount` 仍保留為可人工覆寫的總價。

## 權限

後端以既有 `_is_manager()` 判斷 `staff.dep_manager=1` 或主管 authority。非 manager 不可讀寫價格設定、不可修改報價欄位、不可匯出報價單。

## 報價單

由後端產生標準 Word 文件，包含客戶、委託編號、日期、報價明細、幣別與總價。尚無客戶指定模板，因此不修改既有檢驗表模板。
