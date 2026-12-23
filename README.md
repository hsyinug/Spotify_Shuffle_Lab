# Shuffle Lab｜Spotify 隨機播放機率教室

這是一個繁體中文 Streamlit 互動式教學網站，協助展示「隨機播放是否真的隨機」的機率模型。

## 功能
- 逐步推導前兩首同歌手、前三首同歌手、前十首至少出現一次指定歌手，以及期望出現首數。
- 自訂歌手人數與各歌手歌曲數，公式與理論機率會同步更新。
- 以不放回抽樣進行大量模擬，對照理論機率。
- 顯示指定歌手歌曲數的超幾何分配。
- 說明教學模型與 Spotify 真實產品演算法的差異。

## 本機執行（Windows）
1. 安裝 Python 3.10 或更新版本。
2. 解壓縮專案，使用命令提示字元或 PowerShell 進入專案資料夾。
3. 執行：

```bash
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

4. 瀏覽器開啟終端機顯示的網址，通常是 `http://localhost:8501`。

## 部署到 Streamlit Community Cloud
1. 將 `app.py`、`requirements.txt`、`README.md` 放在 GitHub repository 的最外層（root）。
2. 登入 <https://share.streamlit.io/>，使用 GitHub 帳號授權。
3. 選擇 **Create app**，指定 repository、branch（通常是 `main`）及主程式路徑 `app.py`。
4. 按 **Deploy**。部署完成後會取得 `*.streamlit.app` 網址，可分享給老師與同學。
5. 日後更新 GitHub 程式碼並 commit，Cloud 通常會自動重新部署。

## 模型限制
本程式假設每首歌等機率被抽中，且播放後不放回。它是機率教學模型，不代表 Spotify 真實演算法，也不連接 Spotify 帳號或 API。
