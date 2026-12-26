# 校園地圖

各大樓的樓層平面圖資料，Android App、iOS App 與網站 [niu-life.app/map](https://niu-life.app/map) 共用，發布在 `https://api.niu-life.app/v1/campus-map/`。

- `index.json`：所有地圖的 `id`、名稱、檔名與 SHA-256。App 與網站用它只下載有變動的檔案。
- `<大樓>.json`：一棟大樓的樓層、空間與教室代碼（與校務系統一致）。`campus.json` 是全校總覽，來自 OpenStreetMap（見 [NOTICE.md](../NOTICE.md)）。
- `generators/`：產生各棟 JSON 的腳本，依各樓層的逃生圖手工量測。

## 更新

```sh
python3 campus-map/generators/gongxue.py     # 重新產生一棟
python3 campus-map/update_index.py           # 更新 index.json 的雜湊
python3 campus-map/generators/preview.py campus-map/gongxue.json /tmp/preview   # 預覽成 PNG
```

推到 `main` 後：

- **Android**（2.0.1 起）自動下載有變動的檔案，不用等新版 App；較舊的版本只有內建的地圖。
- **網站** 每三小時同步一次並重新部署。
- **iOS** 目前用內建的地圖，要跟著 App 更新。

App 只換上能完整解析的整套地圖，所以格式請維持相容：可以增加欄位，不要改名、移除欄位或新增 `areas`、`roads` 的 `kind`。
