# Reco4Student — Gợi ý đồ cũ thông minh

Hệ thống gợi ý sản phẩm đồ cũ (second-hand) cho sinh viên sử dụng **Hybrid Search** ($vectorSearch + $text) và **Collaborative Filtering**, chạy hoàn toàn trên MongoDB Atlas.
Video trực quan: https://drive.google.com/file/d/1JsvQ4J1WPB9mmgAONVCNFB10Ou_8JBm6/view?usp=drive_link

## Cấu trúc thư mục

```
crawl/
├── backend/          # FastAPI server — recommendation & search API
├── crawler/           # Web scraping & data pipeline
│   ├── src/           # (future) core crawler modules
│   ├── scripts/       # production scripts
│   ├── experiments/   # exploration & debug scripts
│   ├── data/          # crawled JSON data files
│   └── html/          # debug HTML snapshots
├── frontend/          # Next.js UI
└── docs/              # documentation & assets
```

## Quick start

### 1. Backend

```bash
cd backend
python -m uvicorn main:app --host 0.0.0.0 --port 8006 --log-level warning
```

### 2. Frontend

```bash
cd frontend
npm run dev
```

### 3. API endpoints

| Endpoint | Mô tả |
|----------|-------|
| `GET /hybrid-search?query=...` | Hybrid search (vector + text) |
| `GET /recommend/{user_id}` | Gợi ý cá nhân hoá (collaborative filtering) |
| `GET /home-feed?user_id=...` | Home feed (recent, trending, nearby, recommended) |
| `POST /chat` | Chat với AI agent |
| `POST /feedback` | Ghi nhận feedback (like/skip/dislike) |

## Yêu cầu

- Python 3.10+
- Node.js 18+
- MongoDB Atlas cluster với Atlas Search index
