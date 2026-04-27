# 🎓 WidyChat - Chatbot Kampus Universitas Widya Dharma Pontianak
ngrok start --all --config ngrok.yml

uvicorn app:app --host 0.0.0.0 --port 8000

docker system prune -af
docker history widychatbot-backend
docker build -t widychat-backend .
docker save -o widychat-backend.tar widychat-backend:latest
docker run --env-file .env -p 8000:8000 widychat-backend

docker build -t bene2010/widychat-backend:latest .
docker push bene2010/widychat-backend:latest


docker image ls
docker history widychatbot-backenddocker run --env-file .env -p 8000:8000 widychat-backend

streamlit run cek_similarity_ui.py
pip install langsmith==0.3.9



📖 Manual Book WidyChatbot
1. Deskripsi Singkat
WidyChatbot adalah chatbot kampus Universitas Widya Dharma Pontianak yang dapat menjawab pertanyaan seputar kampus, serta menyediakan dashboard admin untuk mengelola file PDF sumber pengetahuan chatbot.
________________________________________
2. Struktur Folder
•	backend/: Kode backend FastAPI, pengelolaan PDF, embedding, autentikasi admin, dan API chatbot.
•	frontend/: Kode frontend React, UI chatbot dan dashboard admin.
________________________________________
3. Instalasi & Setup
3.1. Backend
a. Persiapan Environment
1.	Buat file .env di folder backend dengan variabel berikut:
OPENAI_API_KEY=...
CHROMA_API_KEY=...
CHROMA_TENANT=...
CHROMA_COLLECTION_NAME=...
SUPABASE_URL=...
SUPABASE_SERVICE_KEY=...
SUPABASE_BUCKET=pdfs
SECRET_KEY=...
ADMIN_USERNAME=admin
ADMIN_PASSWORD_HASH=... # hash bcrypt
2.	Install dependencies:
cd backend
pip install -r requirements.txt
b. Menjalankan Backend
•	Jalankan server FastAPI:
uvicorn app:app --host 0.0.0.0 --port 8000
•	Atau gunakan Docker:
docker build -t widychat-backend .
docker run --env-file .env -p 8000:8000 widychat-backend
c. Fitur Backend
•	Chatbot API: /chat (POST)
•	Admin login: /admin/login (POST)
•	Upload PDF: /admin/upload (POST)
•	List PDF: /admin/list (GET)
•	List Embedded PDF: /admin/list-embedded (GET)
•	Embedding ulang: /admin/embed (POST)
•	Hapus PDF & vektor: /admin/delete-file-and-vector/{filename} (DELETE)
•	Feedback: /feedback (POST)
•	Laporan feedback: /admin/reports (GET/DELETE)
________________________________________
3.2. Frontend
a. Persiapan Environment
1.	Buat file .env di folder frontend:
REACT_APP_API_URL=http://localhost:8000
2.	Install dependencies:
cd frontend
npm install
b. Menjalankan Frontend
•	Jalankan React app:
npm start
c. Fitur Frontend
•	Chatbot UI: Tanya jawab seputar kampus.
•	Admin Dashboard: Upload, hapus, dan embedding PDF.
•	Laporan Feedback: Melihat dan menghapus laporan feedback dari user.
________________________________________
4. Cara Penggunaan
4.1. Sebagai User
1.	Buka aplikasi frontend (default: http://localhost:3000).
2.	Mulai bertanya di chatbot.
3.	Kirim feedback (like/dislike/laporan) pada jawaban bot.
4.2. Sebagai Admin
1.	Login di /admin dengan username & password admin.
2.	Upload file PDF sumber pengetahuan.
3.	Klik "Embedding" untuk memproses PDF ke database vektor.
4.	Hapus PDF atau vektor jika diperlukan.
5.	Lihat laporan feedback di /admin/reports.
________________________________________
5. Alur Data
1.	User bertanya → frontend mengirim ke /chat → backend melakukan retrieval & LLM → jawaban dikirim ke frontend.
2.	Admin upload PDF → file disimpan di Supabase Storage → metadata di database → embedding ke Chroma Cloud.
3.	Feedback user → dikirim ke /feedback → disimpan di Supabase.
________________________________________
6. Troubleshooting
•	Tidak bisa login admin: Pastikan hash password di .env benar.
•	Chatbot tidak menjawab: Cek koneksi ke OpenAI dan Chroma Cloud.
•	PDF tidak ter-embedding: Pastikan format dan ukuran PDF sesuai aturan.
•	Frontend tidak terhubung ke backend: Pastikan REACT_APP_API_URL di .env frontend sesuai alamat backend.
________________________________________
7. File Penting
•	Backend:
o	app.py: FastAPI utama
o	chat_engine.py: Logika chatbot
o	pdf_manager.py: Manajemen PDF
o	embedding_task.py: Embedding ulang
o	auth.py: Autentikasi admin
o	vector_utils.py: Hapus vektor
o	utils/: Utility PDF, splitter, postprocess
•	Frontend:
o	src/App.jsx: Routing utama
o	src/components/Chatbot.jsx: UI chatbot
o	src/components/AdminDashboard.jsx: Dashboard admin
o	src/components/AdminLogin.jsx: Login admin
o	src/components/AdminReport.jsx: Laporan feedback
o	src/api.js: API utilitas
________________________________________
8. FAQ
Q: Bagaimana menambah sumber pengetahuan chatbot?
A: Upload file PDF di dashboard admin, lalu klik "Embedding".
Q: Bagaimana menghapus data PDF dan vektor?
A: Gunakan tombol "Hapus" di dashboard admin.
Q: Bagaimana melihat feedback user?
A: Masuk ke halaman laporan feedback di dashboard admin.


