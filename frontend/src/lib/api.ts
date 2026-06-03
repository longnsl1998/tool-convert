import axios from "axios";

const api = axios.create({
  baseURL: "/api",
  timeout: 120_000, // 2 phút cho file lớn
});

export interface ConvertResult {
  markdown: string;
  filename: string;
  original_name: string;
}

/**
 * Upload file và convert sang Markdown.
 * Trả về kết quả hoặc throw lỗi.
 */
export async function convertFile(file: File): Promise<ConvertResult> {
  const formData = new FormData();
  formData.append("file", file);

  const { data } = await api.post<ConvertResult>("/convert", formData, {
    headers: { "Content-Type": "multipart/form-data" },
    onUploadProgress: (progressEvent) => {
      // Có thể dùng callback để hiển thị progress
      const percent = progressEvent.total
        ? Math.round((progressEvent.loaded * 100) / progressEvent.total)
        : 0;
      console.log(`Upload progress: ${percent}%`);
    },
  });

  return data;
}
