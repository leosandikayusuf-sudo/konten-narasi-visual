# Format spec.json

Semua koordinat dalam ruang 720 lebar (otomatis diskalakan bila `size` lain). Waktu dalam detik, atau referensi VO: `"L3"` awal baris 3, `"L3e"` akhir, `"L3+0.4"`, `"END-1"`.

```json
{
 "size":[720,1280], "duration":29.1,
 "theme":{"bg","title_font","body_font","title1","accent","badge","grain","vignette"},
 "layout":{"title_top":150,"title1":66,"title2":56,"sub_bottom":190,"sub_size":30},
 "hud":["BARIS1","BARIS2 (besar)","BARIS3 (kecil)"], "badge":"PART 1",
 "title":["BARIS PUTIH","BARIS AKSEN"], "title_in":[0.2,0.6], "title_dim":1.4,
 "texts":[{"text","x","y","size","color","t0","t1"}],
 "subs":[{"line":0}] atau [{"t0","t1","text"}],
 "drift":{"amp":2,"speed":0.3},
 "shakes":[{"t0","t1","amp","fade"}],
 "fx":{"stars":{"n","x":[a,b],"y":[a,b]},"fog":{"n","y","h"},"leaves":{"n"},"rain":{"n"}},
 "shots":[{"line":0,"cam":[[cx,cy,zoom],[cx,cy,zoom]],"ease":"sine","transition":"move|dip|cut","tr":0.35}],
 "tracks":[{"sel":"#id","prop":"opacity|x|y|rot|sx|sy|skx|sky|w|attr:NAMA","pivot":[px,py],"keys":[[t,nilai,"io|lin|in|out|sine|step"]]}],
 "loops":[{"sel","prop","type":"sin|noise|square|blink","amp","period","duty","dur","t0","t1","pivot"}],
 "poll":{"t0","title","cta","cta_t0","options":[{"label","pct","color"}]},
 "audio":{"bed":{"type":"night|room|street|none","gain":0.5},"duck":0.5,"sfx":[{"t","type","dur","gain"}]}
}
```

- `cam`: `[pusat x, pusat y, zoom]` di ruang dunia; dua titik = awal dan akhir shot.
- `transition` pada shot = transisi MASUK ke shot itu. `move` (default) menyapu kamera; `dip` lewat hitam; `cut` potong keras.
- Shot dengan `line: i` mulai di awal baris VO i dan berakhir di awal shot berikutnya.
- `tracks`: ease berlaku pada segmen yang dimulai di key itu. `step` menahan nilai sampai key berikutnya (untuk kedip). Beberapa track pada elemen yang sama digabung; `pivot` terakhir dipakai.
- `loops` ditambahkan ke nilai track. `blink` pada `sy` mengalikan skala (amp -0.9 = hampir menutup). `square` bernilai `amp` selama `duty` bagian periode.
- Tipe SFX: ring creak click pop heartbeat sting(freq) hit whoosh riser notify hush.
- `sel` boleh berisi beberapa selektor CSS dipisah koma. Elemen HTML bawaan yang bisa ditarget: `#dark` (lapisan gelap, opacity), `#t1`, `#t2`, `#hud`, `#badge`.
