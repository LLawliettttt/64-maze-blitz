# 64-Maze Blitz — Fastest Python Solver

Solver shortest-path tercepat untuk batch maze grid (bounty make.fun
"64-Maze Blitz: Fastest Python Solver Wins", $2, gratis).

## Cara jalan

Grader:

```sh
python3 main.py
```

Membaca satu-satunya file `*.in` di `/input` dan menulis jawaban ke
`/output/<id>.out` (id sama dengan nama file input tanpa `.in`).
Tidak membaca stdin, tidak menulis apa pun ke stdout.

Lokal:

```sh
MAZE_INPUT_DIR=./examples/input MAZE_OUTPUT_DIR=./examples/out python3 main.py
```

## Format

Input: baris 1 `T` (1..64). Per maze: baris `R C`, lalu `R` baris
masing-masing tepat `C` karakter (`.` terbuka, `#` dinding, `S` start,
`E` exit; tepat satu `S` dan satu `E`).

Output: `T` baris, satu per maze sesuai urutan input — jumlah langkah
4-arah tersedikit dari `S` ke `E`, atau `-1` kalau tidak terjangkau.
Tidak pernah 0 (S dan E selalu sel berbeda).

## Algoritma

Bidirectional BFS, level demi level, dari S dan E secara bergantian
(lockstep) di atas grid datar yang dipadding dinding satu sel:

- Grid datar (indeks integer, bukan tuple), border dinding sehingga
  tidak perlu cek batas dan langkah kiri dari kolom pertama tidak
  bisa wrap ke baris atas.
- Dua array jarak datar (`list[int]`), dua antrean berupa `list`
  dengan head index (lebih cepat dari `collections.deque` di sini).
- Empat tetangga di-unroll (tanpa loop/tuple offset) di hot loop.
- Satu sisi tidak pernah meng-enqueue sel yang sudah dicapai sisi
  lain: pertemuan dicatat sebagai kandidat jawaban, yang sekaligus
  memangkas pencarian.
- Berhenti begitu jumlah level yang selesai di kedua sisi mencapai
  kandidat terbaik yang ditemukan — terbukti tidak ada path lebih
  pendek yang belum ditemukan pada titik itu (setiap shortest path
  pasti tersentuh kedua bola BFS di sekitar tengahnya sebelum
  kondisi berhenti tercapai). Jadi jawaban yang dikembalikan adalah
  shortest path yang benar, bukan sekadar pertemuan pertama.
- Maze tanpa dinding sama sekali dijawab langsung dengan jarak
  Manhattan (dinding dihitung dengan `bytes.count`, kecepatan C).

Input dibaca sekali sebagai bytes lalu `split()` (kecepatan C).
Output deterministik: tanpa randomness, tanpa waktu, tanpa iterasi
dict/set — run yang sama selalu menulis byte yang identik.

## Trade-off

- Bidirectional dipilih atas BFS biasa karena di maze terbuka/koridor
  kedua bola bertemu di tengah (kira-kira separuh sel yang dijelajahi
  BFS biasa); di grid terbuka penuh tanpa dinding, fast path Manhattan
  membuat solver praktis instan.
- Dua array jarak dipertahankan (bukan satu array dengan tanda) supaya
  kedua bola BFS tetap independen — ini yang membuat kondisi berhenti
  `level_A + level_B >= best` terbukti benar; versi satu-array
  memotong bola lawan dan merusak bukti itu.
- Tidak dipakai A* / heap: overhead heap per node lebih mahal
  daripada BFS di maze ini, dan A* runtuh ke kecepatan BFS-plus-heap
  saat exit tidak terjangkau.
