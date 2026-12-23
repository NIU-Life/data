# App 公告

`announcements.json` 發布在 `https://api.niu-life.app/v1/announcements.json`，是 App 首頁公告卡片、彈出視窗與「設定 → 公告」的來源。App 開啟首頁時讀取，同一小時內不重複讀取；「設定 → 公告」下拉可立即重讀。讀到的內容會快取，離線也能看。

```json
{
  "schemaVersion": 1,
  "revision": 2,
  "announcements": [
    {
      "id": "2026-10-maintenance",
      "title": "校務系統今晚維護",
      "body": "學校公告 10/8 22:00–24:00 系統維護，期間無法查詢成績與請假。",
      "level": "warning",
      "popup": true,
      "start": "2026-10-07",
      "end": "2026-10-08",
      "url": "https://www.niu.edu.tw/",
      "linkLabel": "學校公告",
      "maxVersion": "1.0.11"
    }
  ]
}
```

| 欄位 | 必填 | 說明 |
|---|---|---|
| `id` | ✓ | 每則唯一、不要重複使用。使用者關掉卡片、看過彈窗都用它記住。 |
| `title` | ✓ | 100 字以內。 |
| `body` | ✓ | 2000 字以內，卡片只顯示前兩行，點開看全文。 |
| `level` | | `info`（預設，藍色）或 `warning`（橘色、標「重要」）。 |
| `popup` | | `true` 時第一次看到會跳出視窗，每台裝置只跳一次。 |
| `start`／`end` | | `YYYY-MM-DD`，台北時間，包含當天。不填就是不限。 |
| `url`／`linkLabel` | | 只接受 HTTPS；按鈕文字預設「開啟連結」。 |
| `minVersion`／`maxVersion` | | 只給這個版本範圍的 App 看，例如 `maxVersion: "1.0.11"` 可提醒舊版更新。 |

規則：

1. 每次修改都把 `revision` 加一，`schemaVersion` 維持 `1`。App 不接受較舊的 revision，同一個 revision 也不能有不同內容。
2. 過期的公告可以直接刪掉，或留著讓 `end` 自動隱藏。整份格式有任何錯誤時，App 會繼續顯示上一份有效的內容。
3. App 內建的公告永遠是空清單（內建的公告在舊版 App 上會一直留著），發公告不用改程式。`Publish` workflow 會先用 `scripts/validate.py` 檢查格式，有錯就不會發布，App 會繼續顯示上一份。
4. GitHub Pages 有快取，推上去後通常幾分鐘內生效。

### 推播

公告加上 `"push": true` 推到 `main` 後，`.github/workflows/push.yml` 會把**新加上推播**且今天在 `start`–`end` 期間內的公告推給訂閱「公告」主題的 Android 手機（iOS 版目前沒有接推播）（標題＋內文第一段，最多 180 字）。點通知預設打開「公告」，可用 `"pushLink": "niulife://calendar"` 這類 App 連結改去別頁。同一則只推一次；之後修改內容不會重推。`minVersion`／`maxVersion` 不影響推播，所有版本都會收到。

臨時通知可以到 GitHub Actions →「Push announcements」→ Run workflow 手動填標題、內容與連結。需要 repo secret `FCM_SERVICE_ACCOUNT`（只有 Firebase Cloud Messaging API Admin 角色的服務帳戶 JSON）。本機試跑：`python3 announcements/scripts/send_push.py --before HEAD~1 --dry-run`。
