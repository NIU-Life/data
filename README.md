# NIU-Life 共用資料

NIU-Life 的 [Android](https://github.com/windlessme/niu-app-android) 與 [iOS](https://github.com/qian403/NIU-app) 版、以及網站 [niu-life.app](https://niu-life.app) 共用的公開資料，發布在 **https://api.niu-life.app**。

這裡只放公開資料，不放帳號、個人資料或任何金鑰。

## 內容與網址

| 資料 | 原始檔 | 發布網址 |
|---|---|---|
| 學年度行事曆 | [`calendar/`](calendar/README.md) | `/v1/calendar/index.json`、`/v1/calendar/years/<學年度>.json` |
| 選課試排課程資料 | [`courses/`](courses/README.md) | `/v1/courses/index.json`、`/v1/courses/terms/<學年期>.json` |
| App 公告 | [`announcements/`](announcements/README.md) | `/v1/announcements.json` |
| 校園地圖 | [`campus-map/`](campus-map/README.md) | `/v1/campus-map/index.json`、`/v1/campus-map/<大樓>.json` |
| 學校系統狀態 | [`school-monitor/`](school-monitor/README.md) | `/v1/status/school.json` |

`v1` 是格式版本。格式有不相容的改動時會另開 `v2`，`v1` 繼續提供給舊版 App。

## 發布流程

推到 `main` 之後，[`Publish`](.github/workflows/pages.yml) 會先驗證，全部通過才發布：

```sh
python3 scripts/validate.py             # 公告、選課、校園地圖
python3 calendar/scripts/validate.py    # 行事曆
(cd calendar && python3 -m unittest discover -s tests)
python3 scripts/build_site.py           # 本機預覽：輸出到 _site/
```

驗證失敗就不會發布，App 會繼續使用上一份資料。GitHub Pages 有快取，推上去後通常幾分鐘內生效。

## 其他自動化

- [`Push announcements`](.github/workflows/push.yml)：公告標記 `"push": true` 時推播給 Android App（FCM 主題），也可以手動發送。需要 repo secret `FCM_SERVICE_ACCOUNT`。
- [`School monitor`](.github/workflows/school-monitor.yml)：每兩小時檢查一次 App 依賴的學校系統，有變化就開 issue，並更新系統狀態。

## 授權

[AGPL-3.0](LICENSE)。來源與著作權見 [NOTICE.md](NOTICE.md)。
