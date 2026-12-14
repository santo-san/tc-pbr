# ELIPS Monthly PR / PO: Proses, Status, dan Aturan Validasi

Dokumen ini menjabarkan alur Monthly PR (Purchase Request) dan PO (Purchase Order) untuk menu **PR Approval, PO Approval, PR Inquiry, dan PO Inquiry**. PR Creation dijelaskan di [pr-creation-rules.md](../../15_PR_Creation/uiss/pr-creation-rules.md).

Mock-up: `monthly.html`. Logika ada di [`monthly-workflow.js`](../../../../../monthly-workflow.js), jadi perilaku mock-up dan dokumen ini selalu sama.

---

## 1. Menu dan template

Keempat menu memakai template yang sama dengan **PR Inquiry**:
- **Kriteria pencarian:** Number, Prod. Month From/To, Status, tombol Search dan Clear.
- **Status Legend.**
- **Tabel:** Search, Kolom (show/hide), sort, dan paging.
- **Modal detail:** muncul saat nomor PR/PO (hyperlink) diklik. Isinya:
  - detail route: Route, Route Percentage, Qty 20/40/Total, Price 20/40/Total
  - total: Sharing Percentage, Total QTY, dan Total Price
  - Riwayat Approval
- **Tombol download** di sebelah nomor PR/PO: detail route dalam format CSV.

| Menu | Isi | Aksi |
|---|---|---|
| PR Approval | PR yang level login user masih Pending (default filter "Perlu approval saya") | Approve / Reject (bisa beberapa PR sekaligus) |
| PO Approval | PO berstatus Pending (default filter) | General Affair: Approve / Reject manual. IELP Admin: jalankan Auto Approve |
| PR Inquiry | Semua PR (default Prod. Month From = bulan berjalan) | Lihat detail, download |
| PO Inquiry | Semua PO (default Prod. Month From = bulan berjalan) | Lihat detail, download |

Kolom PR: Production Month, PR Number, Status SH/DpH/DH, Current PIC, PR date, Trucking Code/Name, Order Sharing (Percentage, Qty, Total Price), Released By SH/DpH/DH (user + tanggal).

Kolom PO: Production Month, PO Number, PR Number, PO Status, Auto Approve At (dengan sisa waktu), Approved By, PO date, Trucking Code/Name, Order Sharing.

**Production Month** ditulis `MM/YYYY-n`. Angka `n` adalah urutan pembuatan PR untuk production month yang sama; contohnya `10/2026-2` berarti PR kedua yang dibuat untuk Oktober 2026.

---

## 2. Aktor dan hak akses

| Aktor | Data yang dilihat | Aksi |
|---|---|---|
| IELP Admin | Semua PR / PO | Jalankan Auto Approve PO secara manual (PR lama di mock-up dibuat oleh IELP Admin) |
| Staff VPLD / SH VPLD (pembuat PR) | Semua PR / PO | PR Creation, lihat [pr-creation-rules.md](../../15_PR_Creation/uiss/pr-creation-rules.md). PR yang dibuat SH: level SH Skip |
| SH VPLD | Semua PR / PO | Approve / Reject PR di level SH |
| DpH VPLD | Semua PR / PO | Approve / Reject PR di level DpH (level SH yang masih Pending menjadi Skip) |
| DH VPLD | Semua PR / PO | Approve / Reject PR di level DH (level SH dan DpH yang masih Pending menjadi Skip); approve DH membuat PO |
| General Affair Department | Semua PR / PO | Approve / Reject PO manual sebelum batas waktu |
| Supplier (trucking) | Hanya PR / PO milik sendiri | Hanya lihat |
| System (job terjadwal) | Semua PO | Auto Approve PO pada Day + 1 |

**Current PIC** selalu user yang men-generate PR.

---

## 3. Alur proses

```mermaid
flowchart TD
  A["PR Creation<br/>(generate & submit PR)"] --> B{"Approval VPLD<br/>SH / DpH / DH"}
  B -- "SH approve" --> C["Waiting DpH"]
  B -- "DpH approve langsung<br/>(SH Skip)" --> D["Waiting DH"]
  C -- "DpH approve" --> D
  B -- "DH approve langsung<br/>(SH, DpH Skip)" --> P
  C -- "DH approve langsung<br/>(DpH Skip)" --> P
  D -- "DH approve" --> P["PR Approved<br/>PO dibuat otomatis"]
  B -- "Reject + Reason" --> R["PR Rejected"]
  C -- "Reject + Reason" --> R
  D -- "Reject + Reason" --> R
  P --> Q{"General Affair<br/>sebelum Day + 1?"}
  Q -- "Approve" --> PA["PO Approved"]
  Q -- "Tidak ada aksi" --> AA["PO Auto Approved<br/>(by SYSTEM, Day + 1)"]
  Q -- "Reject + Reason" --> PRJ["PO Rejected"]
  PRJ --> RET["PR Returned<br/>kembali seperti saat dibuat"]
  RET -. "submit ulang" .-> A
```

---

## 4. State transition

### 4.1 Status approval per level (SH, DpH, DH)

```mermaid
stateDiagram-v2
  state "Pending" as P
  state "Approved" as A
  state "Rejected" as R
  state "Skip" as S
  state "- (belum ada)" as N
  [*] --> P : PR di-submit
  P --> A : Approve oleh approver level ini
  P --> R : Reject + Reason
  P --> S : level lebih tinggi approve / reject lebih dulu
  P --> N : level lebih rendah Reject
  A --> N : PO Rejected (PR dikembalikan)
  S --> N : PO Rejected (PR dikembalikan)
```

### 4.2 Status PR (keseluruhan)

```mermaid
stateDiagram-v2
  state "Waiting SH" as WSH
  state "Waiting DpH" as WDPH
  state "Waiting DH" as WDH
  state "Approved" as AP
  state "Rejected" as RJ
  state "Returned (perlu submit ulang)" as RT
  [*] --> WSH : PR di-submit
  WSH --> WDPH : SH Approve
  WSH --> WDH : DpH Approve (SH Skip)
  WSH --> AP : DH Approve (SH, DpH Skip)
  WDPH --> WDH : DpH Approve
  WDPH --> AP : DH Approve (DpH Skip)
  WDH --> AP : DH Approve
  WSH --> RJ : Reject
  WDPH --> RJ : Reject
  WDH --> RJ : Reject
  AP --> RT : PO Rejected oleh General Affair
  RT --> WSH : submit ulang (PR Creation)
```

### 4.3 Status PO

```mermaid
stateDiagram-v2
  state "Pending" as P
  state "Approved" as A
  state "Auto Approved" as AA
  state "Rejected" as R
  [*] --> P : PR Approved
  P --> A : General Affair Approve (sebelum batas waktu)
  P --> R : General Affair Reject + Reason (sebelum batas waktu)
  P --> AA : Job auto approve (Day + 1)
  R --> [*] : PR kembali ke PR Creation
```

**Batas waktu PO** = waktu PO dibuat (PR Approved) + 1 hari (Day + 1, parameter System Master).

---

## 5. Aturan validasi

| ID | Aturan | Pesan |
|---|---|---|
| MV-01 | Prod. Month From ≤ Prod. Month To | Prod. Month From tidak boleh lebih besar dari Prod. Month To |
| MV-02 | Approve / Reject minimal 1 dokumen dipilih; checkbox hanya aktif untuk dokumen yang boleh diproses user | Pilih minimal satu PR / PO |
| MV-10 | Hanya approver VPLD (SH, DpH, DH) yang dapat approve / reject PR | Hanya approver VPLD ... |
| MV-11 | Approver boleh memproses PR selama level-nya masih Pending, walaupun level di bawahnya belum approve | Level X untuk PR ... sudah Approved / Skip |
| MV-12 | Saat level lebih tinggi approve / reject, semua level di bawahnya yang masih Pending menjadi **Skip** (dicatat di riwayat) | - |
| MV-13 | PR yang sudah Approved, Rejected, atau Returned tidak bisa diproses lagi | PR ... sudah Approved / Rejected; PR ... dikembalikan ke PR Creation |
| MV-14 | Reject PR wajib Reason minimal 10 karakter; level di atasnya menjadi "-" | Reason wajib diisi / Reason minimal 10 karakter |
| MV-15 | Approve DH membuat PO otomatis dengan status Pending dan batas waktu Day + 1 | - |
| MV-20 | Approve / reject PO manual hanya oleh General Affair Department | Approve / reject PO manual hanya oleh General Affair Department |
| MV-21 | PO hanya bisa diproses saat Pending dan sebelum batas waktu | PO ... sudah X / Batas waktu PO ... sudah lewat |
| MV-22 | Reject PO wajib Reason minimal 10 karakter | Reason wajib diisi / Reason minimal 10 karakter |
| MV-23 | PO Rejected mengembalikan PR ke kondisi saat dibuat: status Returned, semua level approval dikosongkan ("-"), dan PR perlu di-submit ulang dari PR Creation | - |
| MV-24 | Job terjadwal mengubah setiap PO Pending yang melewati batas waktu menjadi Auto Approved (Approved By = SYSTEM) | - |
| MV-30 | Supplier hanya melihat PR / PO milik sendiri (daftar, detail, download) | Anda tidak memiliki akses ke dokumen ini |
| MV-31 | Setiap approve / reject / skip / auto approve / pengembalian PR dicatat di Riwayat Approval: waktu, user, role, aksi, status sebelum/sesudah, reason | - |
| MV-40 | *(Revisi PR Creation 26-Nov-26)* **PR bundle:** semua PR dari satu Submit PR (operational month dan PR Sequence sama, satu PR per trucking company) di-approve / di-reject **sekaligus**, tidak bisa sebagian. Centang satu PR = seluruh bundle tercentang; Approve / Reject dari detail juga berlaku untuk seluruh bundle (`approveBundle` / `rejectBundle`) | <n> PR dipilih (<b> bundle; approval per bundle, semua PR dalam bundle di-approve / di-reject sekaligus) |
| MV-41 | Bila satu PR dalam bundle tidak bisa diproses (MV-10 / MV-11 / MV-13), seluruh bundle tidak diproses | Bundle MM/YYYY-n (x PR): <alasan> |
| MV-42 | Reject di level mana pun mengembalikan seluruh PR bundle ke PR Creation; submit berikutnya memakai PR Sequence baru (OP-15 PR Creation). PO tetap per trucking company; PO Rejected (MV-23) hanya mengembalikan PR-nya sendiri | - |
| MV-43 | Detail PR dari PR Creation (CR 14-Dec-26): per route Distance, Qty Delivery (Trip/Day; tidak di-set di Master Route Percentage = 1), Mileage Cost, Planned Cost = Distance × Qty Delivery × Mileage Cost (Σ = Delivery Cost); footer Delivery Cost × Working Days = Total PR Cost, Total QTY = Σ Qty Delivery × Working Days; info baris berisi trucking company dalam bundle | - |

---

## 6. Keputusan yang sudah dikonfirmasi

| Topik | Keputusan |
|---|---|
| Approve PO | Otomatis oleh sistem; manual oleh General Affair Department |
| Batas waktu auto approve | Day + 1 |
| Skip | Level lebih tinggi boleh approve langsung; level di bawahnya menjadi Skip |
| Current PIC | User yang men-generate PR |
| "-n" pada Production Month | PR Sequence per operational month; satu bundle (satu Submit PR) memakai sequence yang sama untuk semua trucking company (revisi 26-Nov-26) |
| Format PO Number | `PO` + PR Number |
| PO Rejected | PR kembali seperti saat dibuat dan perlu submit ulang |

## 7. Asumsi yang masih perlu dikonfirmasi

1. **Day + 1** dihitung 24 jam sejak PO dibuat. Belum dipastikan apakah maksudnya pukul 00:00 hari berikutnya.
2. **Nama parameter System Master** dan seberapa sering job auto approve berjalan. Mock-up menjalankan job setiap 15 detik dan saat IELP Admin menekan tombol.
3. **Reject oleh level lebih tinggi** saat level di bawahnya masih Pending: level di bawahnya juga dibuat Skip, sama seperti approve.
4. **PR yang di-reject oleh approver** (bukan karena PO) saya anggap direvisi dengan membuat PR baru, misalnya `10/2026-2`. Perlu konfirmasi apakah perlakuannya sama dengan PO Rejected (submit ulang dengan PR yang sama).
5. **Route Percentage** = Qty route ÷ Total Qty PR (dibulatkan). Sharing Percentage diambil dari master sharing per trucking.

## Database mapping (ELIPS schema, review 14-Nov-2026)

The UISS of this function were revised against `docs/db/ELIPS_Schema.sql` ([DB-R1]) and the conflicts were resolved by the decision of
14-Nov-2026 ([DB-R2]): **the existing application logic is kept**; where the existing table cannot hold it a DB change request (DCR) is raised
([../../review/12-db-change-requests.md](../../../../review/12-db-change-requests.md)). No sample data was available: value lists / status codes stay TBD.

- **UISS_Screen_PR_Inquiry** - tables: `ielp.CRITERIA_SCORE_APPROVAL`, `ielp.CRITERIA_SCORE_DETAIL_FINAL`, `ielp.CRITERIA_SCORE_DETAIL_ROUTE`, `ielp.CRITERIA_SCORE_HEADER`
  - G-MO-01 PR document: Existing logic kept: one PR per trucking company (PR_NO_DET) under the period PR (CRITERIA_SCORE_HEADER). (no DB change)
  - G-MO-02 Approval levels: Existing logic kept: approval levels SH / DpH / DH; stored as APPROVAL_CLASS values with APPROVAL_STS. **DCR-34**: Register APPROVAL_CLASS / APPROVAL_STS values - data, no column change
  - G-MO-03 Approval history: Existing logic kept: approval history with from / to status, role, reason (monthly-workflow.js log). **DCR-35**: CREATE ielp.TB_H_PR_PO_APPROVAL (DOC_TYPE, DOC_NO, ACTION, FROM_STATUS, TO_STATUS, ROLE, REASON, NOTE, CREATED_BY, CREATED_DT)
  - G-MO-04 Trucking code: Existing logic kept: 3-letter trucking code shown = MS_TRUCKING_COMPANY.COMPANY_CODE (joined by COMPANY_ID). (no DB change)
- **UISS_Screen_PR_Approval** - tables: `ielp.CRITERIA_SCORE_APPROVAL`, `ielp.CRITERIA_SCORE_DETAIL_FINAL`, `ielp.CRITERIA_SCORE_DETAIL_ROUTE`, `ielp.CRITERIA_SCORE_HEADER`
  - G-MO-01 PR document: Existing logic kept: one PR per trucking company (PR_NO_DET) under the period PR (CRITERIA_SCORE_HEADER). (no DB change)
  - G-MO-02 Approval levels: Existing logic kept: approval levels SH / DpH / DH; stored as APPROVAL_CLASS values with APPROVAL_STS. **DCR-34**: Register APPROVAL_CLASS / APPROVAL_STS values - data, no column change
  - G-MO-03 Approval history: Existing logic kept: approval history with from / to status, role, reason (monthly-workflow.js log). **DCR-35**: CREATE ielp.TB_H_PR_PO_APPROVAL (DOC_TYPE, DOC_NO, ACTION, FROM_STATUS, TO_STATUS, ROLE, REASON, NOTE, CREATED_BY, CREATED_DT)
  - G-MO-04 Trucking code: Existing logic kept: 3-letter trucking code shown = MS_TRUCKING_COMPANY.COMPANY_CODE (joined by COMPANY_ID). (no DB change)
- **UISS_Screen_PO_Approval** - tables: `ielp.CRITERIA_SCORE_DETAIL_FINAL`, `ielp.CRITERIA_SCORE_DETAIL_ROUTE`, `ielp.PO_APPROVAL`, `ielp.PO_APPROVAL_EST`, `ielp.PO_DETAIL`, `ielp.PO_HEADER`
  - G-MO-02 Approval levels: Existing logic kept: approval levels SH / DpH / DH; stored as APPROVAL_CLASS values with APPROVAL_STS. **DCR-34**: Register APPROVAL_CLASS / APPROVAL_STS values - data, no column change
  - G-MO-03 Approval history: Existing logic kept: approval history with from / to status, role, reason (monthly-workflow.js log). **DCR-35**: CREATE ielp.TB_H_PR_PO_APPROVAL (DOC_TYPE, DOC_NO, ACTION, FROM_STATUS, TO_STATUS, ROLE, REASON, NOTE, CREATED_BY, CREATED_DT)
  - G-MO-04 Trucking code: Existing logic kept: 3-letter trucking code shown = MS_TRUCKING_COMPANY.COMPANY_CODE (joined by COMPANY_ID). (no DB change)
  - G-PO-01 PO number source: Existing logic kept: PO number created by ELIPS when DH approves the PR (monthly-workflow.js createPO); stored in PO_DETAIL.PO_NUMBER. (no DB change)
- **UISS_Screen_PO_Inquiry** - tables: `ielp.CRITERIA_SCORE_DETAIL_FINAL`, `ielp.CRITERIA_SCORE_DETAIL_ROUTE`, `ielp.PO_APPROVAL`, `ielp.PO_APPROVAL_EST`, `ielp.PO_DETAIL`, `ielp.PO_HEADER`
  - G-MO-02 Approval levels: Existing logic kept: approval levels SH / DpH / DH; stored as APPROVAL_CLASS values with APPROVAL_STS. **DCR-34**: Register APPROVAL_CLASS / APPROVAL_STS values - data, no column change
  - G-MO-03 Approval history: Existing logic kept: approval history with from / to status, role, reason (monthly-workflow.js log). **DCR-35**: CREATE ielp.TB_H_PR_PO_APPROVAL (DOC_TYPE, DOC_NO, ACTION, FROM_STATUS, TO_STATUS, ROLE, REASON, NOTE, CREATED_BY, CREATED_DT)
  - G-MO-04 Trucking code: Existing logic kept: 3-letter trucking code shown = MS_TRUCKING_COMPANY.COMPANY_CODE (joined by COMPANY_ID). (no DB change)
  - G-PO-01 PO number source: Existing logic kept: PO number created by ELIPS when DH approves the PR (monthly-workflow.js createPO); stored in PO_DETAIL.PO_NUMBER. (no DB change)

Full lists: [../../review/07-gap-analysis.md](../../../../review/07-gap-analysis.md), [../../review/12-db-change-requests.md](../../../../review/12-db-change-requests.md), [../../review/10-tbd-list.md](../../../../review/10-tbd-list.md).
