import requests
import re
from sentence_transformers import SentenceTransformer, util
import time

# =================== Konfigurasi ===================

USE_SEMANTIC_FAITHFULNESS = False  # True jika ingin memakai semantic similarity untuk faithfulness

model = SentenceTransformer("all-mpnet-base-v2")  # Bisa diganti dengan model lain dari HuggingFace

# =================== Data Uji ===================

test_data = [
    # Kategori: Mudah (4 pertanyaan)
    {
        "question": "Apa kepanjangan dari UWDP?",
        "ground_truth": "Universitas Widya Dharma Pontianak"
    },
    {
        "question": "Berapa biaya pendaftaran offline S1 di Universitas Widya Dharma Pontianak?",
        "ground_truth": "Biaya pendaftaran offline untuk program S1 adalah sebesar Rp 300.000."
    },
    {
        "question": "Apakah ada kontak WhatsApp untuk Penerimaan Mahasiswa Baru S1?",
        "ground_truth": "Ya, untuk PMB S1 dapat dihubungi melalui WhatsApp di nomor 0821 5220 7202."
    },
    {
        "question": "Kapan jam buka perpustakaan pada hari Sabtu?",
        "ground_truth": "Jam buka perpustakaan pada hari Sabtu adalah 08.00 wib 17.00 wib."
    },

    # Kategori: Sedang (4 pertanyaan)
    {
        "question": "Bagaimana cara menghitung Indeks Prestasi (IP) di UWDP?",
        "ground_truth": "Indeks Prestasi (IP) adalah alat pengukur kualitas prestasi untuk satu semester atau secara keseluruhan (kumulatif). IP dihitung dengan formula: $IP=\Sigma Ki\Sigma(Ki\cdot Ni)$ 27 Di mana: 1. $Ki=$ Besarnya SKS untuk mata kuliah ke-i 2. $Ni=$ Nilai mata kuliah ke-i"
    },
    {
        "question": "Apa saja syarat pendaftaran S2 di UWDP?",
        "ground_truth": "Syarat pendaftaran program S2 di UWDP adalah: 1. Ijazah S1 atau D4 dari program studi yang terakreditasi (minimal akreditasi B). 2. Transkrip nilai dengan Indeks Prestasi Kumulatif (IPK) minimal 2.75. 3. Jika lulusan luar negeri, ijazah dan transkrip harus sudah disetarakan oleh DIKTI (Direktorat Jenderal Pendidikan Tinggi). 4. e-KTP. 5. Sertifikat TOEFL/IELTS yang valid, atau dapat mengikuti tes TOEFL yang diadakan oleh UWDP."
    },
    {
        "question": "Bagaimana hubungan antara Indeks Prestasi (IP) dengan beban studi maksimal yang dapat diambil mahasiswa per semester di UWDP?",
        "ground_truth": "Indeks Prestasi (IP) setiap semester dipakai sebagai dasar untuk menetapkan beban studi yang akan diambil pada semester berikutnya. Perincian jumlah SKS maksimal yang bisa diambil berdasarkan IP semester terakhir adalah: 1. IP 3,00-4,00: 24 SKS 2. IP 2,502,99: 21 SKS 3. IP 2,002,49: 18 SKS 4. IP 1,501,99: 15 SKS 5. IP 0,001,49: 12 SKS Beban studi semester sendiri adalah jumlah kredit yang harus diselesaikan mahasiswa dalam satu semester. Jika mahasiswa mengambil jumlah SKS lebih besar dari ketentuan yang ditetapkan oleh Permenristekdikti No. 44 Tahun 2015 yang membatasi maksimal 20 SKS per semester, maka kelebihan SKS tersebut akan dinyatakan batal."
    },
    {
        "question": "Siapa yang menunjuk Dosen Pembimbing Akademik (PA) di Universitas Widya Dharma Pontianak?",
        "ground_truth": "Dosen Pembimbing Akademik (PA) ditunjuk secara bebas dari dosen tetap Universitas Widya Dharma Pontianak."
    },

    # Kategori: Sulit (2 pertanyaan)
    {
        "question": "Bagaimana alur pendaftaran mahasiswa baru di Universitas Widya Dharma Pontianak?",
        "ground_truth": "Alur pendaftaran mahasiswa baru di Universitas Widya Dharma Pontianak dimulai dengan calon mahasiswa ke Bagian Informasi untuk mendapatkan informasi tentang pendaftaran. Kemudian, calon mahasiswa ke Bagian Keuangan untuk membayar biaya admin pendaftaran. Selanjutnya, calon mahasiswa mengikuti Ujian Masuk. Setelah itu, calon mahasiswa menyerahkan bukti pembayaran ke Bagian Admin, mengisi data pribadi, Bagian Admin mencetak lembar data calon mahasiswa dan mengeluarkan map pendaftaran sesuai dengan Nomor Daftar di program studi tersebut. Calon mahasiswa melengkapi data kelulusan (Surat Keterangan Lulus atau SKHU Sementara atau Ijazah bagi lulusan tahun lalu) dan memasukkan dalam map Widya Dharma. Calon mahasiswa mengembalikan map tersebut ke PPMB, dan mendapatkan Kartu Peserta Ujian Saringan Masuk dan lembar pengumuman. Setelah itu, melihat pengumuman hasil Ujian Masuk dan mengambil slip pembayaran Daftar Ulang dengan membawa Kartu Peserta Ujian Masuk bagi yang lulus. Kemudian melakukan Pembayaran Daftar Ulang di loket keuangan WD, Pengembalian Bukti Pembayaran ke PPMB dan mengambil berkas Daftar Ulang, Mengembalikan berkas Daftar Ulang, dan Mengambil Kartu Mahasiswa Sementara. Terakhir, mengikuti Acara Penyambutan Mahasiswa Baru dan Masuk Kuliah."
    },
    {
        "question": "Apa saja berkas dokumen wajib yang harus disiapkan untuk pengajuan Ujian Skripsi di Fakultas Teknologi Informasi (Prodi Sistem Informasi, Informatika, dan Bisnis Digital)?",
        "ground_truth": "Berkas yang harus dilengkapi adalah Surat pernyataan tidak plagiat (tanda tangan di atas materai Rp. 10.000,-), Skripsi dikumpulkan bersama jurnal sebanyak 5 rangkap (untuk softcopy ke majelis penguji jika diperlukan dikirimkan via email), Lembar usulan Penguji, Blanko Permohonan Ujian Skripsi / Komprehensif, Pas foto Hitam Putih / berwarna terbaru 4x6 sebanyak 1 lembar, Fotocopy kartu tanda Mahasiswa sebanyak 1 lembar, Bukti Pembayaran uang ujian skripsi sebesar Rp 975.000,-, Lembar konsultasi jurnal, Kartu penulisan Skripsi, Surat Keputusan Skripsi, Rekap Nilai Akademik yang terakhir versi 2 kolom, Surat pernyataan tentang penyelesaian skripsi tepat pada waktunya, Surat pernyataan tentang siap menyelesaikan perbaikan skripsi setelah ujian skripsi selesai, Surat pernyataan kelengkapan dari nilai mata kuliah yang telah ditempuh adalah BENAR, Fotocopy KHS (Kartu Hasil Studi) per semester."
    }
    # ... Tambahkan pertanyaan lainnya seperti yang sudah Anda susun
]

# =================== Fungsi Tokenisasi ===================

def tokenize(text):
    """Tokenisasi menggunakan regex (menghindari split biasa)"""
    return set(re.findall(r'\b\w+\b', text.lower()))

# =================== Evaluator Overlap ===================

def context_precision(answer, ground_truth):
    ans_tokens = tokenize(answer)
    gt_tokens = tokenize(ground_truth)
    if not ans_tokens:
        return 0.0
    return len(ans_tokens & gt_tokens) / len(ans_tokens)

def context_recall(answer, ground_truth):
    ans_tokens = tokenize(answer)
    gt_tokens = tokenize(ground_truth)
    if not gt_tokens:
        return 0.0
    return len(ans_tokens & gt_tokens) / len(gt_tokens)

def answer_relevancy(answer, ground_truth):
    ans_tokens = tokenize(answer)
    gt_tokens = tokenize(ground_truth)
    common = ans_tokens & gt_tokens
    if not ans_tokens or not gt_tokens:
        return 0.0
    precision = len(common) / len(ans_tokens)
    recall = len(common) / len(gt_tokens)
    if precision + recall == 0:
        return 0.0
    return 2 * (precision * recall) / (precision + recall)

# =================== Faithfulness ===================

def faithfulness(answer, ground_truth):
    if not USE_SEMANTIC_FAITHFULNESS:
        return context_precision(answer, ground_truth)
    else:
        emb_answer = model.encode(answer, convert_to_tensor=True)
        emb_gt = model.encode(ground_truth, convert_to_tensor=True)
        score = util.cos_sim(emb_answer, emb_gt).item()
        return score  # antara 0.0 sampai 1.0

# =================== Semantic Relevancy ===================

def semantic_similarity(answer, ground_truth):
    if not answer.strip() or not ground_truth.strip():
        return 0.0
    emb_answer = model.encode(answer, convert_to_tensor=True)
    emb_gt = model.encode(ground_truth, convert_to_tensor=True)
    return util.cos_sim(emb_answer, emb_gt).item()

# =================== Ambil Jawaban dari Chatbot ===================

def get_chatbot_answer(question):
    url = "http://localhost:8000/chat"  # Ganti sesuai endpoint Anda
    try:
        response = requests.post(url, json={"question": question}, timeout=30)
        response.raise_for_status()
        return response.json().get("answer", "")
    except requests.exceptions.RequestException as e:
        print(f"❌ Gagal mengambil jawaban chatbot untuk: {question}")
        print(f"   Error: {e}")
        return ""

# =================== Uji Kecepatan Respon Chatbot ===================

def test_chatbot_response_time(sample_questions=None):
    """
    Uji kecepatan respon chatbot untuk beberapa pertanyaan.
    """
    if sample_questions is None:
        sample_questions = [row["question"] for row in test_data]
    times = []
    print("\n⏱️ UJI KECEPATAN RESPON CHATBOT")
    for idx, q in enumerate(sample_questions):
        start = time.time()
        _ = get_chatbot_answer(q)
        elapsed = time.time() - start
        times.append(elapsed)
        print(f"  Q{idx+1}: {elapsed:.2f} detik")
    if times:
        print(f"\n📈 Rata-rata waktu respon: {sum(times)/len(times):.2f} detik")
        print(f"📉 Waktu respon tercepat : {min(times):.2f} detik")
        print(f"📈 Waktu respon terlambat: {max(times):.2f} detik")
    else:
        print("Tidak ada data waktu respon.")

# =================== Evaluasi Semua ===================

def evaluate_ragas_like_metrics():
    cp_scores, cr_scores, faith_scores, relev_scores, semrel_scores = [], [], [], [], []

    for idx, row in enumerate(test_data):
        question = row["question"]
        ground_truth = row["ground_truth"]
        answer = get_chatbot_answer(question)

        cp = context_precision(answer, ground_truth)
        cr = context_recall(answer, ground_truth)
        faith = faithfulness(answer, ground_truth)
        relev = answer_relevancy(answer, ground_truth)
        semrel = semantic_similarity(answer, ground_truth)

        cp_scores.append(cp)
        cr_scores.append(cr)
        faith_scores.append(faith)
        relev_scores.append(relev)
        semrel_scores.append(semrel)

        print(f"\n📌 Q{idx+1}: {question}")
        print(f"🔹 Jawaban Chatbot: {answer}")
        print(f"✅ Ground Truth   : {ground_truth}")
        print(f"   - Context Precision : {cp:.2f}")
        print(f"   - Context Recall    : {cr:.2f}")
        print(f"   - Faithfulness      : {faith:.2f}")
        print(f"   - Token Overlap Relevancy : {relev:.2f}")
        print(f"   - Semantic Similarity     : {semrel:.2f}")

    # Ringkasan skor rata-rata
    def mean(scores): return sum(scores) / len(scores) if scores else 0.0

    print("\n📊 RINGKASAN HASIL EVALUASI:")
    print(f"📌 Rata-rata Context Precision     : {mean(cp_scores):.2f}")
    print(f"📌 Rata-rata Context Recall        : {mean(cr_scores):.2f}")
    print(f"📌 Rata-rata Faithfulness          : {mean(faith_scores):.2f}")
    print(f"📌 Rata-rata Answer Relevancy (F1) : {mean(relev_scores):.2f}")
    print(f"📌 Rata-rata Semantic Similarity   : {mean(semrel_scores):.2f}")

# =================== Main ===================

if __name__ == "__main__":
    evaluate_ragas_like_metrics()
    test_chatbot_response_time()
