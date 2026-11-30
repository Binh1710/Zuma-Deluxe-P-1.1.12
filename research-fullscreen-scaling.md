# Nghiên cứu: Đưa ZD+ ra khỏi khung 640×480 (fullscreen theo tỷ lệ màn hình)

> Mục tiêu người dùng: game không còn cứng ở 640×480. Tùy màn hình người chơi mà
> phóng to, **giữ nguyên tỷ lệ 4:3**, lấp đầy màn hình nhất có thể (fullscreen).
> Ví dụ màn 16:9 (1920×1080) thì game hiện ở 1440×1080, hai bên có viền đen.

---

## 0. Kết luận ngắn (TL;DR)

- **Không thể** chỉ "đổi độ phân giải" của game. Toàn bộ ZD+ được vẽ trong hệ tọa độ
  640×480 cố định (framework SexyApp của PopCap). Đổi số 640×480 trong exe sẽ làm mọi
  thứ (menu, bi, điểm) dồn vào góc trên-trái, không phải phóng to.
- **Cách đúng và dễ nhất**: giữ game render ở 640×480 bên trong, rồi **phóng ảnh cuối
  cùng ra fullscreen giữ tỷ lệ 4:3**. Đây đúng là điều bạn mô tả.
- **Cách làm**: thả một file `ddraw.dll` "wrapper" vào thư mục game. Game tự gọi
  `LoadLibraryA("ddraw.dll")` nên sẽ nạp file này thay cho ddraw hệ thống. Wrapper
  chặn lệnh `SetDisplayMode(640,480)` và tự phóng khung hình ra độ phân giải màn hình
  thật, có tùy chọn "giữ tỷ lệ" → viền đen hai bên (pillarbox).
- **Khuyến nghị**: dùng **dgVoodoo2** với chế độ *Scaling = "Stretched, keep aspect
  ratio"*, Output = theo desktop. Trên màn 1080p của bạn ⇒ game hiện **1440×1080**,
  viền đen 240px mỗi bên, không méo.
- Bạn **đã có sẵn** một wrapper Wine (`ddraw.dll.off` + `libwine.dll` + `wined3d.dll`
  = "Super Cool Mode") nhưng bản Wine standalone này **không** có tùy chọn phóng theo
  tỷ lệ một cách chắc chắn trên Windows, nên không lý tưởng cho đúng nhu cầu này.

---

## 1. Hiện trạng: vì sao game khóa 640×480

ZD+ (`ZDPlus.exe` / `ZDPlusO.exe`) dựng trên **SexyApp Framework** của PopCap
(bản build gốc Zuma Deluxe, "Build Date: Thu Dec 04 2003"). Bằng chứng từ chuỗi trong
exe và log crash:

- Chuỗi đặc trưng của lớp `DDInterface` trong SexyApp: `"SetDisplayMode FullScreen"`,
  `"SetCooperativeLevel FullScreen"`, `"CreateSurface FullScreen Primary"`,
  `"Redraw FullScreen Blt"`, `"Redraw FullScreen Flip"`, `"Redraw Windowed"`…
- API đồ họa: **DirectDraw7** (`DirectDrawCreate`, `DirectDrawCreateEx`,
  `QueryInterface IID_IDirectDraw`) + đường **Direct3D7 HAL** tùy chọn
  (`CreateDevice IID_IDirect3DHALDevice`, `QueryInterface IID_IDirect3D7`).
- Có cả chế độ cửa sổ lẫn fullscreen (`DefaultWindowed`, `InvisWindow`,
  `Redraw Windowed`).

**Cài đặt hiện tại** (registry `HKLM\SOFTWARE\WOW6432Node\PopCap\Zuma+`):

| Khóa | Giá trị | Ý nghĩa |
|---|---|---|
| `ScreenMode` | 1 | fullscreen |
| `Is3D` | 1 | bật tăng tốc 3D (dùng đường Direct3D7 HAL) |
| `CustomCursors` | 0 | dùng con trỏ hệ thống (không dùng surface con trỏ riêng của DDraw) |
| `WaitForVSync` | 0 | tắt vsync |

> `CustomCursors = 0` là **thuận lợi**: rủi ro "mất con trỏ" khi dùng wrapper (lỗi
> hay gặp với game DDraw) giảm hẳn vì game không tự vẽ con trỏ bằng DirectDraw.

Khi fullscreen, SexyApp gọi `IDirectDraw7::SetDisplayMode(640, 480, bpp)` → **đổi thật
độ phân giải màn hình xuống 640×480**, rồi màn hình/GPU kéo giãn lên tấm nền. Mặc định
đa số máy kéo giãn lấp đầy 16:9 ⇒ **hình bị méo** (hoặc chuyển mode xấu/chậm). Đó là lý
do bạn muốn giải pháp tốt hơn.

## 2. Vì sao KHÔNG sửa độ phân giải gốc trong exe

Trong SexyApp, `mWidth = 640`, `mHeight = 480` là hằng số nền tảng. **Mọi** màn hình,
widget, tọa độ bi, vị trí đường đi, HUD… đều viết bằng pixel trong hệ 640×480. Nếu chỉ
đổi hai số này:

- Vùng vẽ to ra nhưng nội dung vẫn nằm ở tọa độ cũ ⇒ dồn góc trên-trái, phần còn lại
  đen.
- Muốn "render nét" ở độ phân giải cao thật sự thì phải nhân tỷ lệ **toàn bộ** lệnh vẽ,
  tải lại mọi sprite ở độ phân giải cao hơn, sửa layout mọi màn — tức viết lại game.
  Không khả thi bằng vá nhị phân.

➡️ Vì vậy chiến lược đúng là **render 640×480, phóng ảnh cuối ra fullscreen**.

## 3. Cơ chế khiến giải pháp wrapper chạy được

Trong exe tại `0x47675b`:

```
push 0x505510        ; "ddraw.dll"
call edi             ; edi = LoadLibraryA  → nạp ddraw.dll
mov  [0x57ef0c], eax ; lưu HMODULE để GetProcAddress("DirectDrawCreate"/"...Ex")
```

Game **nạp ddraw.dll theo tên** lúc chạy. Theo thứ tự tìm DLL của Windows, thư mục
chứa exe được tìm **trước** `System32` (ddraw.dll không phải KnownDLL). ⇒ **Chỉ cần đặt
một `ddraw.dll` wrapper cạnh `ZDPlus.exe`**, game sẽ dùng nó thay cho ddraw hệ thống,
không cần vá exe.

## 4. Các lựa chọn cụ thể

### ⭐ Phương án A — dgVoodoo2 (khuyến nghị)

Wrapper dịch DirectDraw + Direct3D1–7 (và 8/9) sang **Direct3D11**. Có đúng tùy chọn
bạn cần.

Thiết lập trên bản copy:
1. Tải dgVoodoo2 (trang chính thức `dege.freeweb.hu`). Giải nén.
2. Chép **`MS\x86\ddraw.dll`** (và nên kèm `D3DImm.dll`, `DDraw` set x86) + file
   `dgVoodooCpl.exe` vào thư mục game.
3. Chạy `dgVoodooCpl.exe`, tab **DirectX**:
   - *Videocard*: dgVoodoo Virtual 3D Accelerated Card
   - **Scaling mode: `Stretched, keep aspect ratio`** ← mấu chốt (giữ 4:3, viền đen)
   - *Resolution*: `Unforced` (hoặc `max`, theo desktop) → tự hợp mọi màn người chơi
   - *Filtering/Resampling*: `Lanczos` cho mượt, hoặc `Point/Nearest` nếu thích pixel sắc
4. Giữ `Is3D = 1` (đường D3D7 chạy rất hợp với dgVoodoo).

Trên màn 1080p của bạn ⇒ game **1440×1080** (×2.25), viền đen 240px mỗi bên, **không
méo**. Tự động đúng với màn 4:3 (lấp đầy) lẫn 16:9/16:10/ultrawide.

Ưu: kiểm soát tỷ lệ rõ ràng, nền D3D11 hiện đại, nét. Nhược: thêm vài file, cần cấu
hình một lần; một số game có lỗi con trỏ ở chế độ keep-aspect (ta có `CustomCursors=0`
nên rủi ro thấp — **cần test**).

> **✅ Đã kiểm chứng thực tế (2026-11-22)** — dgVoodoo2 v2.87.6, bản copy `ZD+ v1.1 - restest`, màn 1920×1080:
> - Chép `MS\x86\DDraw.dll` → `ddraw.dll` và `D3DImm.dll` vào thư mục game; đặt `dgVoodoo.conf`
>   với `ScalingMode = stretched_ar`, `FullScreenMode = true`, `KeepWindowAspectRatio = true`,
>   `dgVoodooWatermark = false` (không cần chạy `dgVoodooCpl.exe` — sửa thẳng file conf là đủ).
> - Kết quả đo từ ảnh chụp: nội dung game **1440×1080** (×2.25), **viền đen 240px đều hai bên**,
>   tỷ lệ **1.333 = 4:3 chuẩn**, **không méo**, lấp đầy chiều cao.
> - **Desktop giữ nguyên 1920×1080** (không đổi chế độ màn hình → không nháy/đen màn hình như
>   fullscreen độc quyền kiểu cũ; dgVoodoo dùng flip-model D3D11).
> - Cửa sổ game toàn màn (0,0 → 1920×1080), nội dung được scale căn giữa bên trong.
>
> ⇒ **Đạt đúng mục tiêu**. Đây là giải pháp nên áp dụng cho bản game thật (chỉ thêm 3 file,
> không sửa `.exe`). Tự động đúng với mọi màn hình: màn 4:3 lấp đầy, 16:9/16:10/ultrawide có
> viền đen giữ 4:3.

### Phương án B — DDrawCompat / dxwrapper

Cũng là `ddraw.dll` thả vào. Nhẹ, bám sát DirectDraw cổ. dxwrapper (gói có kèm
DDrawCompat) cho chỉnh độ phân giải/scaling qua file `.ini`. Dự phòng tốt nếu dgVoodoo2
có trục trặc, nhưng tùy chọn "giữ tỷ lệ" không rõ ràng bằng dgVoodoo2.

### Phương án C — Wine wrapper có sẵn ("Super Cool Mode")

Bạn đã có `ddraw.dll.off` (Wine 8 "DirectDraw4") + `libwine.dll` + `wined3d.dll`
(Wine D3D). Đổi tên `ddraw.dll.off` → `ddraw.dll` là bật. Nó dịch DDraw/D3D → OpenGL.
Nhưng bản **Wine standalone cho Windows không có GUI chỉnh "fullscreen scaling giữ tỷ
lệ"** một cách chắc chắn — thường vẫn đổi mode thật hoặc kéo giãn. ⇒ **Không lý tưởng
cho đúng nhu cầu phóng-giữ-tỷ-lệ này.** (Vẫn hữu ích cho mục đích tương thích khác.)

> **✅ Đã kiểm chứng thực tế (2026-11-22)** trên bản copy, màn 1920×1080:
> bật wrapper Wine rồi chạy `ZDPlus.exe`, kết quả đo được:
> - Desktop **giữ nguyên 1920×1080** (không đổi mode).
> - Cửa sổ game = **640×480, nằm ở góc trên-trái (0,0)** — KHÔNG phóng to, KHÔNG căn
>   giữa, KHÔNG fullscreen. Ảnh chụp cho thấy màn "Zuma Deluxe+ – Click here to play"
>   bé xíu ở góc.
> - Tự **thu nhỏ (minimize)** khi mất focus (đặc tính app SexyApp fullscreen).
> ⇒ Wrapper Wine **không đạt mục tiêu**. Phải dùng dgVoodoo2 (Phương án A) cho
> fullscreen giữ tỷ lệ. (Bản gốc không bị đụng; chỉ test trên copy.)

### Phương án D — Không wrapper: ép GPU + cửa sổ viền-ẩn

- Để game chạy fullscreen 640×480 như cũ, nhưng vào **NVIDIA/AMD Control Panel** đặt
  *Scaling = Aspect ratio* (do GPU xử lý, không để màn hình kéo giãn). Nhanh, nhưng là
  cài đặt toàn hệ thống và chất lượng kém hơn wrapper.
- Hoặc chạy game ở **cửa sổ 1440×1080 không viền** đặt giữa màn. Cần ZD+ hỗ trợ đặt
  kích thước cửa sổ (SexyApp có chế độ cửa sổ) + công cụ borderless. Kém gọn hơn A.

## 5. Rủi ro & cần kiểm thử trên bản copy

1. **Con trỏ chuột**: lỗi hay gặp của wrapper ở chế độ keep-aspect. Ta có
   `CustomCursors=0` nên khả năng ổn — vẫn phải test click bi có đúng vị trí không.
2. **3D vs software**: thử cả `Is3D=1` và `Is3D=0`. dgVoodoo hợp đường D3D7 (Is3D=1).
3. **Flip fullscreen độc quyền**: SexyApp dùng `Flip()` cần fullscreen exclusive;
   wrapper xử lý được, nhưng cần xác nhận không đen màn/giật.
4. **Alt-Tab / hai màn hình**: bạn có 2 màn 1080p; kiểm tra game mở đúng màn chính và
   alt-tab không treo.
5. **Chạy quyền Admin**: theo ghi chú dự án, game hay chạy elevated. Đóng hẳn game
   trước khi thay DLL; test bằng cách bấm chạy tay.

## 6. Bước tiếp theo đề xuất (trên bản copy)

Đã tạo sẵn bản copy an toàn:
`C:\Users\Acer\Desktop\Tệp\ZD+ v1.1 - restest\` (đã loại `.git`).

Thứ tự thử:
1. **dgVoodoo2** (Phương án A) — thả `ddraw.dll` + cấu hình "keep aspect ratio",
   Output theo desktop. Chạy, xem có ra 1440×1080 pillarbox và click bi đúng không.
2. Nếu lỗi → thử **DDrawCompat/dxwrapper** (B).
3. Ghi lại cấu hình chạy được, rồi áp dụng cho thư mục game thật.

## 7. (Nâng cao) Nếu muốn game render NÉT ở độ phân giải cao thật

Phải thay đổi nền tảng SexyApp để nội suy tọa độ vẽ theo hệ số (ví dụ vẽ ở 1440×1080
nội bộ) **và** thay toàn bộ sprite/nền bằng bản độ phân giải cao hơn. Đây là khối lượng
rất lớn (gần như viết lại phần đồ họa), rủi ro cao, và không cần thiết cho mục tiêu
"fullscreen giữ tỷ lệ". Nên để sau, nếu có.

---

*Các con số/khuyến nghị dựa trên: phân tích chuỗi & import của `ZDPlus.exe`, registry
`PopCap\Zuma+`, màn hình hiện tại 1920×1080, và tài liệu/cộng đồng về dgVoodoo2 &
DDrawCompat.*
