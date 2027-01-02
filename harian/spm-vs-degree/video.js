const SKRIP=[
['*SPM* vs _Degree_|umur 30, siapa kaya?','Dua kawan, sama-sama habis SPM. | Sorang terus kerja. Sorang masuk universiti. | [curious] Umur 30, siapa lagi kaya?','krim'],
['Kita bagi *adil*','Kita bagi adil. | Dua-dua simpan 15% gaji, setiap bulan.','hijau'],
['Umur *18*','Umur 18. | Yang kerja, gaji dalam RM1,800. | Empat tahun, dia dah kumpul RM13,000. | [chuckles] Yang belajar? Hutang PTPTN, RM26,000.','pink'],
['Umur *22*','Umur 22, baru yang degree masuk kerja. | [curious] Gaji pertama? Dalam RM2,400 je. | Kawan dia yang SPM, dah RM2,200. | Beza RM200^ je, bang.','oren'],
['Umur *25*','Umur 25. | Yang SPM, simpanan dah RM25,000. | Yang degree, masih negatif RM13,000.','ungu'],
['Umur *25 - 30*','Tapi lepas tu, gaji degree mula lari. | RM3,800. | Yang SPM, RM2,500.','krim'],
['Umur *30*','Okay, umur 30. Siapa menang? | Yang degree, RM21,000. | Yang SPM, RM47,000! | SPM menang.','hijau'],
['Tapi *tunggu...*','Tapi tunggu. | Sekarang, gaji degree RM4,700. | Yang SPM, RM2,800.','gelap'],
['Umur *38*','Kalau terus macam ni, umur 38, baru yang degree potong. | [sighs] Dua puluh tahun, baru nampak untung. | Itu pun, kalau dapat kerja ikut bidang.','oren'],
['Kau pilih *MANA?*','Jadi, kalau boleh ulang umur 18, | kau terus kerja, atau sambung belajar? | Komen, gaji pertama kau berapa!','ungu']];
const nyah=s=>s.replace(/\[[^\]]*\]\s*/g,'').trim();
const sebutB=s=>s.replace(/,(?=\d{3})/g,'').replace(/RM(\d+)(\^?)/g,(_,n,r)=>kata(n)+(r?' ringgit':'')).replace(/(\d+)%/g,(_,n)=>kata(n)+' peratus').replace(/\d+/g,n=>kata(n));
if(typeof window!='undefined')window.NOTA='Kiraan contoh: simpan 15% gaji. Setiap orang berbeza.';
