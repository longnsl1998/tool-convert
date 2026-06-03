# DOC-to-Markdown Converter Project

## Mô tả dự án
Xây dựng một web application cho phép người dùng upload file **.doc, .docx, .pdf** và convert sang **Markdown**. 
Hỗ trợ:
- Preview Markdown trực tiếp trên giao diện (real-time)
- Download file Markdown
- Hiển thị lỗi rõ ràng nếu file không hỗ trợ hoặc quá lớn

## Tech Stack
**Frontend:**
- ReactJS + Vite
- TypeScript
- TailwindCSS (hoặc shadcn/ui + Tailwind)
- React Markdown + remark-gfm + rehype-highlight (để preview đẹp)
- Axios hoặc TanStack Query

**Backend:**
- Python + FastAPI
- markdownify
- Uvicorn + Python-multipart
- CORS middleware

## Project Structure
tool-converter/
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── routers/
│   │   │   └── convert.py
│   │   ├── services/
│   │   │   └── converter.py
│   │   └── schemas.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── lib/
│   │   └── App.tsx
│   ├── vite.config.ts
│   └── package.json
├── CLAUDE.md
└── README.md



## Yêu cầu chức năng

### Backend
- Endpoint `POST /convert` nhận file upload (multipart/form-data)
- Hỗ trợ các loại file: `.doc`, `.docx`, `.pdf`
- Giới hạn file size: 20MB
- Trả về JSON: `{ markdown: string, filename: string, original_name: string }`
- Nếu trong file doc, docx có chứa ảnh thì insert ảnh trong file markdown là định dạng base64
- Xử lý lỗi tốt (file không hợp lệ, convert thất bại...)

### Frontend
- Giao diện đẹp, hiện đại
- Drag & Drop zone
- Hiển thị tiến trình upload + convert
- Tab: Preview Markdown (live) | Raw Markdown
- Nút Download `.md`
- Copy to clipboard
- Lịch sử convert (tùy chọn, dùng localStorage)

## Thư viện quan trọng

**Backend:**
- `markdownify` (Microsoft)
- `fastapi`
- `uvicorn`
- `python-multipart`

**Frontend:**
- `@uiw/react-md-editor` hoặc `react-markdown`
- `lucide-react` (icons)
- `sonner` (toast)
- `axios`

## Quy tắc code
- Sử dụng TypeScript nghiêm ngặt ở frontend
- FastAPI theo style hiện đại (APIRouter, Pydantic v2)
- Clean code, comment rõ ràng
- Xử lý async khi cần