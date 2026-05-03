# Mock Data

Mock data digunakan sebagai data simulasi untuk kebutuhan pengembangan, pengujian, dan pembuatan prototype (POC/MVP). Data ini tidak merepresentasikan data asli dan hanya digunakan untuk memastikan alur aplikasi, API, dan tampilan UI berjalan dengan baik sebelum terhubung ke backend atau data production.

## Lokasi

Semua mock data disimpan di folder data/.

## Files

| File                    | Entity   | Keterangan                             |
| ----------------------- | -------- | -------------------------------------- |
| data/data-penduduk.json | Penduduk | Data statistik penduduk                |
| data/data-sentimen.json | Sentimen | Data statistik sentimen layanan publik |

## Implementasi

| File     | Path                      | Keterangan                     |
| -------- | ------------------------- | ------------------------------ |
| Mock API | src/mocks/api/penduduk.ts | Handler mock endpoint penduduk |
| Mock API | src/mocks/api/sentimen.ts | Handler mock endpoint sentimen |

## Aturan

- Jangan modifikasi file di data/ langsung — duplikat dulu jika perlu edit
- Data hanya dipakai di stage POC dan MVP
- Lihat .claude/rules/mock-data.md untuk konvensi lengkap
