// [tajuk, sari kata/suara, lukisan, warna]. | = bahagian baru. [x] = arahan emosi suara (tak dipapar). ^ = sebut "ringgit".
const SKRIP=[
['Gaji *RM3,000*|_Bujang_ vs _Kahwin_','Gaji sama, RM3,000^. | Sorang bujang. Sorang dah kahwin, anak satu. | [curious] Hujung bulan, siapa yang masih boleh bernafas?','krim'],
['Gaji *masuk akaun*|berapa?','Tolak KWSP, PERKESO semua, | dua-dua dapat lebih kurang RM2,650. | Okay, jom kira.','hijau'],
['*Sewa*|sebulan','Sewa. | Si bujang sewa bilik je, RM600. | [chuckles] Yang kahwin? Takkan nak duduk bilik, kan. | Sewa rumah, RM900. | Itu pun kena cari jauh sikit.','pink'],
['*Makan*|sebulan','Makan. | Bujang makan luar, RM650. | Yang kahwin masak kat rumah. | Tiga mulut, RM800.','oren'],
['*Transport*|sebulan','Transport. | Bujang naik motor, RM300. | Yang kahwin kena ada kereta, RM400. | Itu pun kereta yang dah habis bayar, tau.','ungu'],
['*Bil* dan|lain-lain','Bil pula. | Bujang, telefon dengan duit mak ayah, RM360. | Yang kahwin, bil rumah je dah RM250. | [sighs] Duit mak ayah? Bulan ni, minta maaf dulu.','krim'],
['*Susu* dan *lampin*','Lepas tu, susu dengan lampin. | RM350. | Bujang? Kosong.','pink'],
['*Baki* hujung bulan','Jumlah akhir. | Bujang, baki RM740. | Yang kahwin, negatif RM50^! | Gaji belum masuk, duit dah habis.','hijau'],
['Tapi *tunggu...*','Tapi tunggu. | Kalau isteri pun kerja, gaji masuk dua.','gelap'],
['Isteri *kerja?*','Cuma, taska dalam RM700 sebulan. | Pagi hantar, petang ambil. | [sad] Anak dah pandai jalan pun, dapat tahu dari cikgu taska.','oren'],
['Kau team *MANA?*','Orang bujang kata, nasib baik aku belum kahwin. | Orang kahwin kata, anak tu rezeki. | Kau team mana? Komen bawah!','ungu']];
const nyah=s=>s.replace(/\[[^\]]*\]\s*/g,'').trim();
const sebutB=s=>s.replace(/,(?=\d{3})/g,'').replace(/RM(\d+)(\^?)/g,(_,n,r)=>kata(n)+(r?' ringgit':''));
