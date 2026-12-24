# WebGIS bản đồ Đông Dương 1:100.000

Mở trang từ `index.html` ở thư mục gốc qua HTTP. Trang tĩnh chạy ở thư mục gốc hoặc dưới đường dẫn dự án, không cần biên dịch. Để xem tại máy, chạy từ gốc kho rồi mở [máy chủ cục bộ](http://localhost:8080/).

```sh
python3 -m http.server 8080 --bind 127.0.0.1
```

Để đưa lên GitHub Pages, chọn nhánh `main` và thư mục `/(root)`. Khi triển khai trên máy chủ tĩnh khác, chỉ cần `index.html` và thư mục `atlas/`. Các liên kết tới bài nghiên cứu và hồ sơ gốc trỏ về GitHub. Giữ nguyên README và bảng kiểm nguồn của bản nghiên cứu.

## Sử dụng

- Khung trái hiển thị 219 tờ ấn bản I và khung phải hiển thị 360 tờ ấn bản II. Nút mắt xích bật hoặc tắt đồng bộ. Nhấn vào nhãn thời kỳ để mở rộng một bản đồ. Màn hình nhỏ chuyển qua lại bằng hai nút thời kỳ.
- Chọn một tờ để xem ảnh nguyên lề, cách đặt, cách đo, điểm kiểm tra, nguồn vẽ và liên kết tới 9 điểm khống chế. Mỗi hồ sơ có đường dẫn riêng dạng `#to=<UUID>`. Khi có nhiều tờ tại một điểm, có thể chọn trong danh sách chồng lấn.
- Nhấn phím `/` để tìm theo tên, địa danh hoặc mã. Dấu tiếng Việt, khoảng trắng và gạch nối được bỏ qua. Danh mục cho phép sắp theo sai số.
- Chế độ **Sai số** cho phép chia theo mép hoặc ấn bản. Nơi nhiều tờ trùng nhau, tờ có sai số lớn hơn nằm trên. Mũi tên chỉ hướng dịch chuyển khi sai số trên 600 m và độ dài vectơ lớn hơn nửa sai số. Độ dài mũi tên không biểu diễn số mét.
- Thử **Khong (W)** để so với ô mục lục, **Hải Phòng** để tắt và bật hiệu chỉnh gốc, **Haut-Donnaï** để quan sát sông Đồng Nai. Lớp hồng chỉ gồm trích đoạn thủy hệ trong nghiên cứu ở Hải Phòng, Đồng Nai và vùng Kon Tum.
- GeoJSON và CSV xuất toàn bộ kết quả lọc, kể cả phần ngoài màn hình. CSV dùng UTF-8 có BOM. Các tọa độ xuất luôn theo kết quả đã hiệu chỉnh, kể cả khi đang xem gốc in. `error_m` rỗng khi không xác định. `check_point_error_m` chỉ là giá trị kiểm tra, có thể khác kết quả đo được chấp nhận.

## Dữ liệu và cách hiển thị

`tools/atlas/index_data.py` đọc `results/sheets.csv`, 579 hồ sơ Allmaps, bảng kiểu mép, kết quả kiểm tra, quyết định đặt và số đo chi tiết từ lần chạy ngày 23/12/2026. Tên và trạng thái lưu trữ theo bản phát hành. 23 tờ nháp tại Vietnam Map Archive vẫn có trong bộ nghiên cứu. Không suy đoán năm in cho từng tờ từ thời kỳ ấn bản.

- 533 tờ đặt tự động, 46 tờ có hỗ trợ. 17 ô mục lục sai gồm 16 trường hợp từ `results-numbers.json` và Muong Hun Xieng Hung (W) từ `fig_spread.py`. Ô sai chỉ phục vụ đối chiếu.
- Dùng độ lệch chưa làm tròn từ `work/placement/score/final-measure/measure.json` cho 472 tờ đo tự động. Chỉ dùng kết quả thủ công khi `check_points_settled=True` với 47 tờ khác. 37 tờ chưa thống nhất và 23 tờ thiếu điểm được giữ trống. Không gán số 0. Các ngưỡng tương ứng 414, 60, 12, 33 và 60 tờ.
- `geo.js` nội suy thin plate spline theo 9 cặp tọa độ ảnh và địa lý, lấy mẫu theo đường bao SvgSelector, rồi chiếu Web Mercator để vẽ. Chế độ gốc in đảo phép dịch đã công bố trong `final.py`, không thay đổi hình học xuất. Trình duyệt xấp xỉ ảnh bằng các mảnh affine cục bộ. Ảnh toàn cảnh dùng bản thu nhỏ, ảnh chi tiết lấy từ dịch vụ IIIF của Vietnam Map Archive. Không lưu bộ ảnh toàn độ phân giải trong kho. Khi mạng gián đoạn, ảnh thu nhỏ vẫn có thể xem sau khi tải trang.
- Ranh giới và địa hình nền được khái quát hóa. Số đo là kết quả của nghiên cứu so với OSM và Copernicus GLO-30, không phải phép kiểm định địa chính. Đây là bản thảo chưa phản biện.

## Tái tạo và kiểm tra

Từ thư mục gốc, cần Node.js, GDAL 3 có Python bindings và Sharp cho bước đóng gói ảnh. Dữ liệu đã sinh đi kèm. Kiểm thử Node không cần cài thêm thư viện.

```sh
node tools/atlas/check.cjs
python3 tools/atlas/index_data.py
# Có thể truyền thư mục chứa các tệp Natural Earth để dựng lại cả các lớp vector.
python3 tools/atlas/index_data.py /path/to/natural-earth
node tools/atlas/previews.cjs /path/to/iiif-thumbnails
```

Ảnh đầu vào là JPEG của `{target.source.id}/full/200,/0/default.jpg` đặt tên `{UUID}.jpg` theo thứ tự trong bảng. Ảnh nhỏ được lưu trong 10 tập WebP, mỗi ô 136 × 256 px, phục hồi tỷ lệ khi vẽ. Không tô lại, không thay đổi nội dung bản quét. Kiểm thử kiểm tra 5.211 cặp tọa độ ở hai trạng thái, vị trí tâm, nhóm đo và số lượng ảnh.

Các lớp nền dùng `basemap/ne_50m_admin_0_countries.zip` đi kèm kho và [sông](https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_rivers_lake_centerlines.zip), [hồ](https://naturalearth.s3.amazonaws.com/50m_physical/ne_50m_lakes.zip), [địa hình](https://naturalearth.s3.amazonaws.com/50m_raster/SR_50M.zip) của Natural Earth. Cắt vùng 91–120° Đ, 3–29° B. Lớp địa hình là SR_50M.tif chuyển sang EPSG:3857 bằng gdalwarp với kích thước 1305 × 1215, nội suy cubic, xuất ba kênh cùng giá trị bằng gdal_translate sang WebP chất lượng 86.

## Ghi công

- Lê Quang Tuệ, Vietnam Map Archive (2026). [Precise but not accurate](../paper/preprint.pdf), bộ dữ liệu và mã v1.0.0, [DOI 10.5281/zenodo.25566719](https://doi.org/10.5281/zenodo.25566719). Tọa độ, số liệu và tám hình nghiên cứu theo [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). WebGIS ghép dữ liệu, bổ sung giao diện và diễn giải tiếng Việt.
- IGN, qua Nakala, CC BY 4.0. Dịch vụ ảnh [Vietnam Map Archive](https://maparchive.vn/). Ảnh tổng quan đã giảm kích thước, nén và hiển thị theo đường bao.
- Natural Earth, phạm vi công cộng. [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL. `data/water.json` là lớp trích riêng đã đơn giản hóa từ `work/indochine-100k/river-check/water.gpkg`, giữ giấy phép ODbL.
- Mã WebGIS theo MIT của kho. Leaflet 1.9.4 theo BSD-2-Clause. Phông Inter và Lora từ Fontsource theo SIL OFL. Xem các giấy phép trong `vendor/`.
