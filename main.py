import csv
from typing import Dict, List

def fuzzify_pelayanan(x: float) -> Dict[str, float]:
    # Buruk
    if x <= 30: buruk = 1.0
    elif 30 < x <= 50: buruk = (50 - x) / 20.0
    else: buruk = 0.0
    
    # Sedang
    if x <= 30 or x >= 80: sedang = 0.0
    elif 30 < x <= 55: sedang = (x - 30) / 25.0
    elif 55 < x < 80: sedang = (80 - x) / 25.0
    else: sedang = 0.0
    
    # Baik
    if x <= 60: baik = 0.0
    elif 60 < x <= 80: baik = (x - 60) / 20.0
    else: baik = 1.0
    
    return {'Buruk': buruk, 'Sedang': sedang, 'Baik': baik}

def fuzzify_harga(y: float) -> Dict[str, float]:
    # Murah
    if y <= 25000: murah = 1.0
    elif 25000 < y <= 35000: murah = (35000 - y) / 10000.0
    else: murah = 0.0
    
    # Sedang
    if y <= 25000 or y >= 45000: sedang = 0.0
    elif 25000 < y <= 35000: sedang = (y - 25000) / 10000.0
    elif 35000 < y < 45000: sedang = (45000 - y) / 10000.0
    else: sedang = 0.0
    
    # Mahal
    if y <= 35000: mahal = 0.0
    elif 35000 < y <= 45000: mahal = (y - 35000) / 10000.0
    else: mahal = 1.0
    
    return {'Murah': murah, 'Sedang': sedang, 'Mahal': mahal}

def inference(f_pelayanan: Dict[str, float], f_harga: Dict[str, float]) -> Dict[str, float]:
    rules = [
        ('Rendah', min(f_pelayanan['Buruk'], f_harga['Murah'])),
        ('Rendah', min(f_pelayanan['Buruk'], f_harga['Sedang'])),
        ('Rendah', min(f_pelayanan['Buruk'], f_harga['Mahal'])),
        
        ('Sedang', min(f_pelayanan['Sedang'], f_harga['Murah'])),
        ('Sedang', min(f_pelayanan['Sedang'], f_harga['Sedang'])),
        ('Rendah', min(f_pelayanan['Sedang'], f_harga['Mahal'])),
        
        ('Tinggi', min(f_pelayanan['Baik'], f_harga['Murah'])),
        ('Tinggi', min(f_pelayanan['Baik'], f_harga['Sedang'])),
        ('Sedang', min(f_pelayanan['Baik'], f_harga['Mahal']))
    ]
    
    output_strength = {'Rendah': 0.0, 'Sedang': 0.0, 'Tinggi': 0.0}
    for label, score in rules:
        if score > output_strength[label]:
            output_strength[label] = score
            
    return output_strength

def mem_rendah(z: int) -> float:
    if z <= 25: return 1.0
    elif 25 < z <= 50: return (50 - z) / 25.0
    else: return 0.0

def mem_sedang(z: int) -> float:
    if z <= 25 or z >= 75: return 0.0
    elif 25 < z <= 50: return (z - 25) / 25.0
    elif 50 < z < 75: return (75 - z) / 25.0
    else: return 0.0

def mem_tinggi(z: int) -> float:
    if z <= 50: return 0.0
    elif 50 < z <= 75: return (z - 50) / 25.0
    else: return 1.0

def defuzzify(out_strength: Dict[str, float]) -> float:
    pembilang = 0.0
    penyebut = 0.0
    
    for z in range(0, 101):
        mu_rendah = min(out_strength['Rendah'], mem_rendah(z))
        mu_sedang = min(out_strength['Sedang'], mem_sedang(z))
        mu_tinggi = min(out_strength['Tinggi'], mem_tinggi(z))
        
        mu_max = max(mu_rendah, mu_sedang, mu_tinggi)
        
        pembilang += z * mu_max
        penyebut += mu_max
        
    return pembilang / penyebut if penyebut != 0 else 0.0

def load_data(filename: str) -> List[Dict]:
    data = []
    try:
        with open(filename, mode='r', encoding='utf-8-sig') as file:
            first_line = file.readline()
            file.seek(0)
            
            pemisah = ';' if ';' in first_line else ','
            
            reader = csv.reader(file, delimiter=pemisah)
            next(reader, None) 
            
            for row in reader:
                if not row:
                    continue
                    
                if len(row) < 3:
                    print(f"[WARNING] Baris di-skip karena kolom kurang: {row}")
                    continue
                    
                try:
                    data.append({
                        'id': int(row[0].strip()),
                        'pelayanan': float(row[1].strip()),
                        'harga': float(row[2].strip())
                    })
                except Exception as e:
                    print(f"Skipping baris invalid {row}: {e}")
                    
    except FileNotFoundError:
        print(f"[ERROR] File '{filename}' tidak ditemukan! Pastikan namanya benar-benar 'restoran.csv'")
    except Exception as e:
        print(f"[ERROR] Gagal membaca file: {e}")
        
    return data

def save_data(filename: str, top_data: List[Dict]):
    with open(filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(['ID Restoran', 'Pelayanan', 'Harga', 'Skor Kelayakan'])
        for resto in top_data:
            writer.writerow([resto['id'], resto['pelayanan'], resto['harga'], round(resto['skor'], 2)])

def main():
    data_restoran = load_data('restoran.csv')
    
    if not data_restoran:
        print("Data kosong atau gagal dibaca. Pastikan file restoran.csv berada di folder yang sama.")
        return

    for resto in data_restoran:
        fuz_pel = fuzzify_pelayanan(resto['pelayanan'])
        fuz_hrg = fuzzify_harga(resto['harga'])
        inf_res = inference(fuz_pel, fuz_hrg)
        resto['skor'] = defuzzify(inf_res)
        
    data_restoran.sort(key=lambda x: x['skor'], reverse=True)
    top_5 = data_restoran[:5]
    
    print("\n=== 5 RESTORAN TERBAIK ===")
    for resto in top_5:
        print(f"ID: {resto['id']:<3} | Pelayanan: {resto['pelayanan']:<5} | Harga: {resto['harga']:<7} | Skor: {resto['skor']:.2f}")
        
    save_data('peringkat.csv', top_5)
    print("\n[INFO] Data 5 restoran terbaik berhasil disimpan ke 'peringkat.csv'")

if __name__ == "__main__":
    main()